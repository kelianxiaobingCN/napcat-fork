#!/usr/bin/env python3
"""Build the Windows x64 portable package for NapCat (NapCat.Shell.Windows.Node.zip).

The package is self-contained:
  * fork runtime from ./napcat (JS, static WebUI, node_modules, ...)
  * Windows x64 native modules, shell loader files and QQNT.dll from upstream vendor
  * Node.js 22 x64 (node.exe + license)
  * QQ 9.9.31-49738 native runtime (wrapper.node + its DLLs)

Usage (run from the repository root):
  python build/build_windows.py \
      --vendor-dir <dir with napcat-native, napcat-shell-loader, napcat-develop> \
      --qq-dir <extracted QQ 9.9.31-49738 dir> \
      --node-dir <node-v22.11.0-win-x64 dir> \
      --output dist/NapCat.Shell.Windows.Node.zip

Only Python's standard library is required; the packaging step also works on Linux/macOS.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
NAPCAT_SRC = REPO_ROOT / "napcat"
ASSET_NAME = "NapCat.Shell.Windows.Node"
QQ_VERSION = "9.9.31-49738"
QQ_BUILD_ID = "49738"
EXPECTED_NODE_MAJOR = "v22."

NATIVE_FILES = [
    "packet/MoeHoo.win32.x64.node",
    "ffmpeg/ffmpegAddon.win32.x64.node",
    "napi2native/napi2native.win32.x64.node",
    "napi2native/ffmpeg.dll",
    "dpapi/win32-x64/@primno+dpapi.node",
    "pty/win32.x64/conpty.node",
    "pty/win32.x64/conpty_console_list.node",
    "pty/win32.x64/pty.node",
    "pty/win32.x64/winpty-agent.exe",
    "pty/win32.x64/winpty.dll",
]

QQ_ROOT_FILES = [
    "avif_convert.dll",
    "broadcast_ipc.dll",
    "crypto.dll",
    "ssl.dll",
    "libglib-2.0-0.dll",
    "libgobject-2.0-0.dll",
    "libvips-42.dll",
    "ncnn.dll",
    "opencv.dll",
    "QBar.dll",
    "LightQuic.dll",
    "wrapper.node",
    "package.json",
]

QQ_WIN64_FILES = [
    "SSOShareInfoHelper64.dll",
    "parent-ipc-core-x64.dll",
]


class BuildError(Exception):
    pass


def require_file(path: Path, what: str = "") -> Path:
    if not path.is_file():
        raise BuildError(f"缺少文件: {path}" + (f" ({what})" if what else ""))
    return path


def resolve_vendor(vendor_dir: Path) -> Path:
    vendor_dir = vendor_dir.expanduser().resolve()
    if (vendor_dir / "napcat-native").is_dir():
        return vendor_dir
    if (vendor_dir / "packages" / "napcat-native").is_dir():
        return vendor_dir / "packages"
    raise BuildError(
        f"vendor 目录里找不到 napcat-native: {vendor_dir}\n"
        "请指向包含 napcat-native、napcat-shell-loader、napcat-develop 的目录"
        "（即上游仓库的 packages/ 目录）。"
    )


def find_qq_app(qq_dir: Path) -> tuple[Path, Path]:
    qq_dir = qq_dir.expanduser().resolve()
    if not qq_dir.is_dir():
        raise BuildError(f"QQ 目录不存在: {qq_dir}")
    candidates = [
        qq_dir,
        qq_dir / "resources" / "app",
        qq_dir / QQ_VERSION / "resources" / "app",
        qq_dir / "versions" / QQ_VERSION / "resources" / "app",
        qq_dir / "Files" / "versions" / QQ_VERSION / "resources" / "app",
    ]
    app = next((p for p in candidates if (p / "wrapper.node").is_file()), None)
    if app is None:
        hits = sorted(qq_dir.glob(f"**/versions/{QQ_VERSION}/resources/app/wrapper.node"))
        if hits:
            app = hits[0].parent
    if app is None:
        raise BuildError(
            f"在 {qq_dir} 中找不到 QQ {QQ_VERSION} 的 resources/app/wrapper.node。\n"
            f"请提供解压后的 QQ {QQ_VERSION} x64 目录（包含 versions/{QQ_VERSION}/resources/app）。"
        )
    config_candidates: list[Path] = []
    if len(app.parents) >= 3:
        config_candidates.append(app.parents[2] / "config.json")
    config_candidates += [
        qq_dir / "versions" / "config.json",
        qq_dir / "Files" / "versions" / "config.json",
    ]
    config_path = next((p for p in config_candidates if p.is_file()), None)
    if config_path is None:
        raise BuildError(f"找不到 QQ 的 versions/config.json（基于 {app} 查找）")
    return app, config_path


def validate_qq(app: Path, config_path: Path) -> None:
    try:
        cfg = json.loads(config_path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        raise BuildError(f"无法解析 {config_path}: {exc}") from exc
    cur = str(cfg.get("curVersion") or cfg.get("baseVersion") or "")
    if cur != QQ_VERSION:
        raise BuildError(
            f"QQ 版本不匹配: {config_path} 显示 {cur!r}，需要 {QQ_VERSION!r}。"
        )
    if str(cfg.get("buildId", "")) not in ("", QQ_BUILD_ID):
        raise BuildError(
            f"QQ buildId 不匹配: {cfg.get('buildId')!r}，需要 {QQ_BUILD_ID!r}。"
        )
    pkg_path = require_file(app / "package.json", "QQ app package.json")
    try:
        pkg = json.loads(pkg_path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        raise BuildError(f"无法解析 {pkg_path}: {exc}") from exc
    if str(pkg.get("version", "")) != QQ_VERSION:
        raise BuildError(
            f"QQ app package.json 版本为 {pkg.get('version')!r}，需要 {QQ_VERSION!r}"
        )
    for name in QQ_ROOT_FILES:
        require_file(app / name, f"QQ {QQ_VERSION}")
    for name in QQ_WIN64_FILES:
        require_file(app / "win64" / name, f"QQ {QQ_VERSION} win64")


def detect_napcat_version() -> str:
    try:
        text = (NAPCAT_SRC / "napcat.mjs").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "unknown"
    match = re.search(r'NapCatVersion\s*:\s*"([^"]+)"', text)
    return match.group(1) if match else "unknown"


def write_bytes(path: Path, text: str, encoding: str) -> None:
    data = text.replace("\r\n", "\n").replace("\n", "\r\n")
    path.write_bytes(data.encode(encoding))


def write_launchers(staging: Path, version: str, has_gui: bool = False) -> None:
    write_bytes(
        staging / "napcat.bat",
        "@echo off\n"
        "setlocal\n"
        'cd /d "%~dp0" || exit /b 1\n'
        'if not defined NAPCAT_WORKDIR set "NAPCAT_WORKDIR=%~dp0data"\n'
        # Restricted Windows sandboxes may reject child_process.fork (spawn EPERM);
        # single-process mode is officially supported by NapCat and avoids that.
        'if not defined NAPCAT_DISABLE_MULTI_PROCESS set "NAPCAT_DISABLE_MULTI_PROCESS=1"\n'
        '"%~dp0node.exe" "%~dp0index.js" %*\n'
        "exit /b %errorlevel%\n",
        "ascii",
    )
    write_bytes(
        staging / "启动NapCat.bat",
        "@echo off\n"
        "chcp 65001 >nul\n"
        'cd /d "%~dp0"\n'
        'if exist "%~dp0NC-GUI\\NapCatConsole.exe" start "" "%~dp0NC-GUI\\NapCatConsole.exe"\n'
        'call "%~dp0napcat.bat" %*\n'
        "exit /b %errorlevel%\n",
        "ascii",
    )
    gui_section = ""
    if has_gui:
        gui_section = (
            "- NC-GUI 独立桌面控制台（NC-GUI\\NapCatConsole.exe，内嵌 WebUI）\n"
            "  * 关闭控制台窗口会最小化到系统托盘，后端继续在后台运行；单击托盘图标可重新打开。\n"
            "  * 右键托盘图标选择“退出并停止后端”可同时退出控制台并停止 Node 后端。\n"
            "  * NC-GUI 需要 .NET 8 Desktop Runtime，内嵌页面需要 Microsoft Edge WebView2 Runtime。\n"
        )
    note = f"""NapCat {version} Windows x64 便携版（个人改版，非官方）
============================================================

快速开始
1. 将整个压缩包解压到一个目录（不要只解压部分文件）。
2. 双击“启动NapCat.bat”，会同时启动 NC-GUI 控制台和 Node 后端；也可只运行 napcat.bat。
3. 首次启动会显示二维码，同时保存到 data\\cache\\qrcode.png；用手机 QQ 扫码登录。
4. WebUI：http://127.0.0.1:6099/webui ，token 见启动日志或 data\\config\\webui.json。
5. 配置、日志、缓存、插件和数据都在 data 目录；备份或迁移时保留 data 即可。
   如需把数据放到别处，可在运行前设置环境变量 NAPCAT_WORKDIR。

本包内容
- NapCat {version} 运行时（napcat/，含 WebUI 静态资源与依赖）
- Windows x64 原生模块（napcat\\native，含 MoeHoo、FFmpeg、PTY、DPAPI、napi2native）
- Node.js 22 x64（node.exe，许可证见 LICENSE.node.txt）
- QQ {QQ_VERSION} 原生运行库（wrapper.node、QQNT.dll 等，无需另外安装桌面 QQ）
{gui_section}

说明
- Windows Node 独立包不需要桌面 QQ；请使用包内 node.exe，不要换成系统里的其它 Node。
- 默认单进程模式（napcat.bat 设置了 NAPCAT_DISABLE_MULTI_PROCESS=1），兼容受限环境；
  如需上游多进程 Worker 隔离，可先执行 set NAPCAT_DISABLE_MULTI_PROCESS=0 再运行 napcat.bat，
  或编辑 napcat.bat 删除 NAPCAT_DISABLE_MULTI_PROCESS 那一行。
- 本仓库为非官方个人改版，禁止商业用途；账号风险自负。
"""
    write_bytes(staging / "使用说明.txt", note, "utf-8-sig")


def copy_runtime(staging: Path) -> None:
    require_file(NAPCAT_SRC / "napcat.mjs", "NapCat 运行时")
    require_file(NAPCAT_SRC / "loadNapCat.js", "NapCat loader")
    dest = staging / "napcat"

    def ignore(src: str, names: list[str]) -> set[str]:
        rel = Path(src).relative_to(NAPCAT_SRC)
        if rel == Path("."):
            # Local runtime state and Linux-only native binaries never belong in the zip.
            return {
                n
                for n in names
                if n in {"config", "logs", "cache", "native", ".DS_Store"}
                or n.startswith(".tmp")
            }
        return {n for n in names if n in {".DS_Store"}}

    shutil.copytree(NAPCAT_SRC, dest, ignore=ignore, copy_function=shutil.copy2)


def copy_vendor(staging: Path, vendor: Path) -> None:
    native_dir = vendor / "napcat-native"
    loader_dir = vendor / "napcat-shell-loader"
    develop_dir = vendor / "napcat-develop"
    for rel in NATIVE_FILES:
        src = require_file(native_dir / rel, "Windows 原生模块")
        dst = staging / "napcat" / "native" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    if not loader_dir.is_dir():
        raise BuildError(f"缺少 shell-loader 目录: {loader_dir}")
    for item in sorted(loader_dir.iterdir()):
        if not item.is_file():
            continue
        dst = staging / "napcat" / item.name
        if not dst.exists():  # keep the fork's own loadNapCat.js / qqnt.json
            shutil.copy2(item, dst)

    shutil.copy2(require_file(develop_dir / "index.js", "Windows 启动入口"), staging / "index.js")
    shutil.copy2(require_file(develop_dir / "QQNT.dll", "QQNT 兼容层"), staging / "QQNT.dll")


def copy_node(staging: Path, node_dir: Path) -> str:
    node_dir = node_dir.expanduser().resolve()
    node_exe = require_file(node_dir / "node.exe", "Windows x64 Node.js 22")
    version = "unknown"
    if os.name == "nt":
        try:
            version = subprocess.check_output(
                [str(node_exe), "--version"], text=True, timeout=20
            ).strip()
        except Exception as exc:
            raise BuildError(f"无法运行 {node_exe} --version: {exc}") from exc
        if not version.startswith(EXPECTED_NODE_MAJOR):
            raise BuildError(
                f"node.exe 版本为 {version}，需要 Node.js {EXPECTED_NODE_MAJOR}x x64（推荐 v22.11.0）。"
            )
    shutil.copy2(node_exe, staging / "node.exe")
    license_file = node_dir / "LICENSE"
    if license_file.is_file():
        shutil.copy2(license_file, staging / "LICENSE.node.txt")
    return version


def copy_qq(staging: Path, app: Path, config_path: Path) -> None:
    for name in QQ_ROOT_FILES:
        shutil.copy2(app / name, staging / name)
    shutil.copy2(config_path, staging / "config.json")
    (staging / "win64").mkdir(exist_ok=True)
    for name in QQ_WIN64_FILES:
        shutil.copy2(app / "win64" / name, staging / "win64" / name)


def copy_gui(staging: Path, gui_dir: Path) -> None:
    gui_dir = gui_dir.expanduser().resolve()
    require_file(gui_dir / "NapCatConsole.exe", "NC-GUI 控制台")
    shutil.copytree(gui_dir, staging / "NC-GUI")


def make_zip(staging: Path, output: Path, level: int) -> int:
    files = sorted(p for p in staging.rglob("*") if p.is_file())
    tmp = output.with_name(output.name + ".tmp")
    if tmp.exists():
        tmp.unlink()
    count = 0
    with zipfile.ZipFile(
        tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=level, allowZip64=True
    ) as zf:
        for file in files:
            zf.write(file, file.relative_to(staging).as_posix())
            count += 1
    os.replace(tmp, output)
    return count


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="构建 NapCat Windows x64 便携包 (NapCat.Shell.Windows.Node.zip)"
    )
    parser.add_argument(
        "--vendor-dir",
        required=True,
        help="包含 napcat-native、napcat-shell-loader、napcat-develop 的目录"
        "（NapCatQQ v4.18.41 的 packages/ 目录，或其上级目录）",
    )
    parser.add_argument(
        "--qq-dir",
        required=True,
        help=f"解压后的 QQ {QQ_VERSION} x64 目录（含 versions/{QQ_VERSION}/resources/app）",
    )
    parser.add_argument(
        "--node-dir",
        required=True,
        help="Node.js v22.x win-x64 解压目录（含 node.exe 与 LICENSE）",
    )
    parser.add_argument(
        "--gui-dir",
        default=None,
        help="可选的 NC-GUI 发布输出目录（含 NapCatConsole.exe）；提供后会复制到 NC-GUI\\ 并随启动脚本启动",
    )
    parser.add_argument(
        "--output",
        default=str(REPO_ROOT / "dist" / f"{ASSET_NAME}.zip"),
        help=f"输出 zip 路径（默认 dist/{ASSET_NAME}.zip）",
    )
    parser.add_argument(
        "--staging-dir",
        default=None,
        help="可选的暂存目录（指定时保留其内容，便于检查后再自行打包）",
    )
    parser.add_argument(
        "--keep-staging",
        action="store_true",
        help="使用临时暂存目录打包后保留它（打印路径）",
    )
    parser.add_argument(
        "--level",
        type=int,
        default=6,
        help="zip 压缩等级 0-9（默认 6）",
    )
    args = parser.parse_args()

    if not (0 <= args.level <= 9):
        parser.error("--level 必须在 0 到 9 之间")

    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    vendor = resolve_vendor(Path(args.vendor_dir))
    qq_app, qq_config = find_qq_app(Path(args.qq_dir))
    validate_qq(qq_app, qq_config)
    version = detect_napcat_version()

    keep = args.keep_staging or args.staging_dir is not None
    if args.staging_dir:
        staging = Path(args.staging_dir).expanduser().resolve()
        if staging.exists():
            shutil.rmtree(staging)
        staging.mkdir(parents=True)
    else:
        # Avoid tempfile.mkdtemp: some Windows sandboxes deny creating children
        # inside its 0700 directories, so create a normal directory instead.
        staging = output.parent / f".{ASSET_NAME}.{os.getpid()}.{secrets.token_hex(4)}"
        staging.mkdir(parents=True)

    try:
        print(f"[1/5] 复制 NapCat 运行时 (版本 {version}) ...", flush=True)
        copy_runtime(staging)
        print("[2/5] 复制 Windows 原生模块、loader 与 QQNT.dll ...", flush=True)
        copy_vendor(staging, vendor)
        node_version = copy_node(staging, Path(args.node_dir))
        print("[3/5] 复制 QQ 9.9.31-49738 运行库 ...", flush=True)
        copy_qq(staging, qq_app, qq_config)
        gui_dir = Path(args.gui_dir) if args.gui_dir else None
        if gui_dir is not None:
            print("[3.5/5] 复制 NC-GUI 控制台 ...", flush=True)
            copy_gui(staging, gui_dir)
        write_launchers(staging, version, has_gui=gui_dir is not None)
        print(f"[4/5] 写入启动脚本与说明（Node {node_version}）...", flush=True)
        print(f"[5/5] 打包 {output} ...", flush=True)
        count = make_zip(staging, output, args.level)
        digest = sha256_of(output)
        sha_file = output.with_name(output.name + ".sha256")
        sha_file.write_text(f"{digest}  {output.name}\n", encoding="utf-8")
        size_mb = output.stat().st_size / (1024 * 1024)
        print(
            f"完成: {output}\n"
            f"  文件数: {count}\n"
            f"  zip 大小: {size_mb:.2f} MiB ({output.stat().st_size} bytes)\n"
            f"  SHA256: {digest}\n"
            f"  校验文件: {sha_file}",
            flush=True,
        )
        if keep:
            print(f"  暂存目录已保留: {staging}", flush=True)
        return 0
    finally:
        if not keep and staging.exists():
            shutil.rmtree(staging, ignore_errors=True)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    try:
        raise SystemExit(main())
    except BuildError as exc:
        print(f"构建失败: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(1)
