# NapCat 4.18.55bata2（个人改版 · 非官方）

[![Version](https://img.shields.io/badge/version-4.18.55bata2-blue)](https://github.com/kelianxiaobingCN/napcat-fork/releases)
[![License](https://img.shields.io/badge/license-PolyForm%20Noncommercial%201.0.0-orange)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-arm64%20%2F%20x86_64%20Linux%20%2F%20Windows%20x64-green)](#)
[![Release](https://img.shields.io/github/v/release/kelianxiaobingCN/napcat-fork?color=orange)](https://github.com/kelianxiaobingCN/napcat-fork/releases)

> ⚠️ **非官方版本，请注意辨别**
> 原版 NapCat 已停更并清空仓库。本仓库是个人基于 NapCat 最后开源版本 **4.18.41** 继续修改的版本，与 NapCat 官方、腾讯均无任何关系。
> 禁止任何商业交易、买卖、付费分发等行为；账号风险自负。

## 关于 NapCat

NapCat 是基于 NTQQ 的 QQ 机器人框架，采用 **Node.js + Native 混合架构**：由 JavaScript 驱动业务逻辑，原生模块承载关键能力，兼顾开发效率与运行性能，资源占用低、响应速度快。

本改版保留了 NapCat 原生的 **WebUI、配置项与账号信息展示**，继续沿用 OneBot 11 标准协议，兼容现有生态，并提供丰富的 API 接口与 WebHook 扩展能力，上手和迁移都更省心。

| | 特点 | 说明 |
|---|---|---|
| 🚀 | 高性能混合架构 | Node.js + Native 混合架构，资源占用低，响应速度快 |
| 🔌 | OneBot 11 | 深度集成标准协议，兼容现有生态 |
| 🧩 | 极易扩展 | 提供丰富的 API 接口与 WebHook 支持 |
| 🎨 | 保留官方 UI 与信息 | 延续 NapCat 原生 WebUI、配置方式与账号信息展示，原有使用习惯不变 |

如果你喜欢我维护的这一版 NC，欢迎点个 [Star](https://github.com/kelianxiaobingCN/napcat-fork) 支持一下，谢谢啦！

## 简介

在 NapCat 4.18.41 基础上继续维护的个人改版，面向 arm64 Linux（含 Android proot）、x86_64 Linux 与 Windows x86_64 环境，做了反检测加固与 QQ 版本适配。

> 注意：当前 Linux x86_64 预发布测试版为 **`v4.18.55bata2`**，运行时、启动日志与 WebUI 版本号同步为 `4.18.55bata2`。该版本在 v4.18.55 基础上恢复插件商店的使用，支持自定义商店索引与插件下载校验，修复 WebUI 终端无法复制粘贴的问题，关于页新增 Fork 仓库入口；缓存清理、关键词回复、入群欢迎、运行状态四个扩展插件改为通过插件商店获取，不随包内置。新增 Windows x86_64 便携包（自带 Node.js 22.11.0 与 QQ 9.9.31-49738 运行库，免装桌面 QQ）。Linux x86_64 版本已根据 Docker Ubuntu 22.04 实测反馈补齐 QQ 3.2.35/3.2.36 x64 适配，并修复离线依赖、启动预加载与登录循环问题，仍可能存在其他兼容性问题；Windows 便携包仍使用 `v4.18.55bata`，arm64 稳定版仍使用 `v4.18.55`。

## 特性

| | 特性 | 说明 |
|---|---|---|
| 🔄 | 架构隔离在线更新 | WebUI 更新页仅显示当前平台（arm64 / x86_64 / Windows x64）有发布包的版本，并自动选择对应更新包，避免跨架构误更新；Windows 便携版自动匹配 `NapCat.Shell.Windows.Node.zip`，当前 4.18.55 已是 Windows 端最新版本 |
| 🛡️ | 反检测中间层 | LD_PRELOAD 注入，隐藏 TracerPid / Seccomp / Android 路径 / 挂载信息，伪装内核、主机名、CPU |
| 🧩 | QQ 版本适配 | 补齐 `3.2.35-54395-arm64` 与 `3.2.36-55173-arm64` 的 QAe（MoeHoo）偏移表与 appid / QUA |
| 🧹 | 日志修复 | 修复日志清理竞态导致的 `File already deleted` 警告 |
| 🔄 | 兼容性 | 兼容 35 及 36 版本 |
| 📦 | 通用安装包 | 自带依赖与反检测中间层，一条命令安装 |
| 🖥️ | x86_64 支持 | 支持 x86_64 Linux / Docker；补齐 QQ 3.2.35/3.2.36 x64 AppID 与 Packet 偏移，普通 Linux 仅预加载 `libqt5quick.so`，proot/Termux 自动追加反检测层，离线依赖失败不再静默忽略 |
| 🪟 | Windows x64 便携包 | 自带 Node.js 22.11.0、QQ 9.9.31-49738 原生运行库与 Windows 原生模块；解压后运行 `启动NapCat.bat` 即可，无需安装桌面 QQ；支持 WebUI 在线更新并自动选择 Windows 版 `NapCat.Shell.Windows.Node.zip`，当前 4.18.55 已是 Windows 端最新版本 |
| 🧰 | 扩展插件 | 缓存清理、关键词回复、入群欢迎、运行状态不随包内置，可在插件商店安装或手动放入 `napcat/plugins/` |
| 🏪 | 插件商店 | 恢复插件商店的使用，默认索引优先使用维护者插件商店并合并社区索引源，放开社区插件加载白名单限制，支持自定义商店索引、一键安装社区插件与下载校验 |
| 📋 | 终端剪贴板 | 修复 WebUI 内置终端无法复制粘贴的问题，支持复制选区/全部与粘贴，提供按钮、右键/长按菜单和快捷键，兼容非 HTTPS 访问 |
| 🔗 | 关于页 | 保留官方 GitHub 链接，新增 `GitHub · Fork` 仓库入口 |

## 环境要求

- arm64 Linux（Android proot / Termux / 容器 均可）
- 设备内核版本高于 4.9（推荐）
- Linux QQ 3.2.35-54395 arm64 `.deb`（本仓库不包含 QQ 客户端，支持直接传下载链接安装）
- x86_64 Linux / Docker（Ubuntu/Debian；需要 Linux QQ amd64 `.deb`，Docker/注入环境登录可能被服务器提前踢下线，请预留扫码恢复时间并使用测试账号）
- Windows 10/11 x64（使用 Windows 便携包时；包内已自带运行库，无需安装桌面 QQ）

## 安装

### 方式一：通用安装包（推荐）

1. 到 [Releases](https://github.com/kelianxiaobingCN/napcat-fork/releases) 下载 `napcat-4.18.55-arm64-generic.tar.gz`
2. 解压并安装 Linux QQ（把 `<qqlinux版本下载链接>` 换成 Linux QQ arm64 `.deb` 的下载链接；也支持直接传本地 `.deb` 路径）：

```sh
tar xzf napcat-4.18.55-arm64-generic.tar.gz
cd napcat-4.18.55-arm64-generic
sh install.sh <qqlinux版本下载链接>
```

> 只想安装 Linux QQ 也可以单独执行：`sh install.sh <qqlinux版本下载链接>`。
> 默认安装到当前用户目录（`~/napcat`），也可用 `PREFIX=/自定义目录 sh install.sh ...` 指定。
> 安装脚本会自动检测 `deps/` 中的离线依赖版本：宿主机已装版本不低于离线包时跳过旧依赖；若宿主机版本较低，会先检查在线新版本，有则自动下载安装新版本，没有或在线检查失败则回退安装离线包。

3. 启动：

```sh
sh run.sh
```

4. 启动后 NapCat WebUI 默认监听 `http://127.0.0.1:6099`（token 见启动日志），数据与配置在 `~/napcat/`（即 `$PREFIX/napcat/`）。

### 方式一（x86_64 Linux / Docker）

1. 到 [Releases](https://github.com/kelianxiaobingCN/napcat-fork/releases) 下载最新 Linux x86_64 预发布 `v4.18.55bata2` 提供的 `napcat-4.18.55bata2-x86_64-generic.tar.gz`（WebUI 在线更新则使用同版的 `NapCat.Shell.x86_64.zip` 预构建包）
2. 解压并安装 Linux QQ（支持下载链接或本地 `.deb`）：

```sh
tar xzf napcat-4.18.55bata2-x86_64-generic.tar.gz
cd napcat-4.18.55bata2-x86_64-generic
sh install.sh <qqlinux版本下载链接>
```

3. 启动：`sh run.sh`

> ⚠️ x86_64 包内置 153 个 Ubuntu 22.04（jammy）离线依赖（含 Xvfb、GTK3、`libglib2.0-0`、libasound2 等）。安装脚本会先尝试用系统 apt 在线安装当前发行版匹配的 GUI 依赖（兼容 Ubuntu 24.04+ 的 t64 包名），在线失败时再使用离线依赖；离线安装会跳过已满足的包与 `gcc-12-base`，不使用 `--force-depends`，依赖或 Linux QQ 安装失败会直接报错退出。
>
> 启动脚本默认在普通 Linux/Docker 只预加载 `libqt5quick.so`（`launcher.c`）；仅在 proot/Termux/Android 环境自动追加 `libnss_compat.so.2`（`hideproot.c`）反检测层。可用 `NAPCAT_HIDEPROOT_LAYER=1` 或 `=0` 强制切换。重编中间层需保证 GLIBC 符号版本不高于 2.34（例如 `zig cc -target x86_64-linux-gnu.2.35 -shared -fPIC -O2 ... -ldl`）。仓库内的安装、启动脚本与 x86 说明位于 `installer/`（`install-x86_64.sh`、`run-x86_64.sh`、`README-x86_64.md`）。
>
> 登录态失效后的快速登录失败现在会提示“登录态已失效，请手动刷新二维码重新扫码登录”，并停止约每 2 分钟自动刷新二维码的循环；WebUI 手动刷新仍然有效，正常二维码过期后仍会自动刷新。

### 方式二：从源码重新打包

```bash
python build/repack.py <base_payload.tar.gz> [outdir]
```

脚本把仓库里的 `napcat/` 覆盖进底包，输出新的 payload `.tar.gz`。

### Windows x86_64 便携包

1. 获取 Windows 便携包 `NapCat.Shell.Windows.Node.zip`（本地构建产物位于 `dist/NapCat.Shell.Windows.Node.zip`；如已发布到 Releases 则下载同名文件），解压到任意单独目录。
2. 双击 `启动NapCat.bat`，或在命令行运行 `napcat.bat`。
3. 首次启动会生成登录二维码并保存到 `data\cache\qrcode.png`；WebUI 地址为 `http://127.0.0.1:6099/webui`，token 见启动日志或 `data\config\webui.json`。

> 便携包自带 Node.js 22.11.0 x64、QQ 9.9.31-49738 原生运行库（`wrapper.node`、`QQNT.dll` 等）与 Windows x64 原生模块（MoeHoo、FFmpeg、PTY、DPAPI、napi2native），**不需要另外安装桌面 QQ**；请使用包内的 `node.exe`，不要替换为系统其它版本的 Node。
> 配置、日志、缓存与插件数据默认保存在便携目录下的 `data\`；可在运行前设置 `NAPCAT_WORKDIR` 指向其它目录。
> `napcat.bat` 默认启用单进程模式（`NAPCAT_DISABLE_MULTI_PROCESS=1`），兼容无法 fork 子进程的受限环境；如需启用上游多进程 Worker 隔离，可先执行 `set NAPCAT_DISABLE_MULTI_PROCESS=0` 再运行 `napcat.bat`，或删除 `napcat.bat` 中对应的那一行。
> Windows 便携包**支持 WebUI 在线更新**：更新页会读取 GitHub Releases 并仅列出提供 Windows 包 `NapCat.Shell.Windows.Node.zip` 的版本，更新时自动下载并替换。当前 Windows 端最新版本为 **4.18.55**（发布在 `v4.18.55bata` Release 中）。如在线更新失败，也可从 GitHub Releases 手动下载新的 `NapCat.Shell.Windows.Node.zip` 覆盖解压（保留 `data\` 即可保留配置、缓存与插件数据）。

从源码构建 Windows 便携包（需要 Python 3，仅用标准库）：

```bash
python build/build_windows.py \
  --vendor-dir <包含 napcat-native、napcat-shell-loader、napcat-develop 的目录> \
  --qq-dir <解压后的 QQ 9.9.31-49738 x64 目录> \
  --node-dir <node-v22.11.0-win-x64 目录> \
  --output dist/NapCat.Shell.Windows.Node.zip
```

`--vendor-dir` 可直接指向 NapCatQQ v4.18.41 的 `packages/` 目录（或其上级目录）；`--qq-dir` 支持解压后的 QQ 安装目录（包含 `versions/9.9.31-49738/resources/app`）、`versions` 目录或 `resources/app` 目录；`--node-dir` 为 Node.js v22 x64 官方 zip 解压目录。脚本会校验 QQ 版本与必需文件，并同时生成 `.sha256` 校验文件。加 `--staging-dir <目录>` 可在打包后保留暂存目录便于检查。该脚本也可在 Linux/macOS 上交叉打包。

## 从 git 更新

### 1. 获取最新代码

```bash
git clone https://github.com/kelianxiaobingCN/napcat-fork.git
cd napcat-fork
# 之后更新：
git pull origin main
```

### 2. 更新失败怎么办

| 现象 / 报错 | 原因 | 处理 |
|---|---|---|
| `fatal: refusing to merge unrelated histories` / `have diverged` / `non-fast-forward` | 仓库历史被重写过（压缩为单条提交），本地旧克隆与远端分叉 | `git fetch origin` 后 `git reset --hard origin/main`（本地有改动就先 `git stash`） |
| `Could not resolve host` / 连接超时 / TLS 错误 | 网络问题（代理/墙） | 重试；或配置代理 `git config --global http.proxy http://127.0.0.1:7890` 后再 `git pull` |
| `Authentication failed` / 403 | GitHub 凭据过期或无权限 | 重新登录（Git Credential Manager）或改用 HTTPS + PAT |
| 拉下来了但设备还是旧版本 | 只更新了仓库，没同步到设备 | 按下面「同步到设备」执行；或直接用 `build/repack.py` 重新打包后覆盖 |
| 更新后启动异常 | 覆盖不完整 / 残留旧文件 | 恢复备份（安装时旧文件有 `.bak*`），或 `git reset --hard v4.18.55bata2` 回到本次发布版本 |

### 3. 同步到设备（Android proot 场景）

```bash
# 以实际路径为准：B=/data/data/com.astrbot.astrbot_bubble/files
# BR=$B/usr/var/lib/proot-distro/installed-rootfs/ubuntu
adb push napcat/napcat.mjs /sdcard/Download/napcat.mjs
adb shell "su -c 'cp <BR>/root/napcat/napcat.mjs <BR>/root/napcat/napcat.mjs.bak && cp /sdcard/Download/napcat.mjs <BR>/root/napcat/napcat.mjs'"
# 重启 NapCat 后验证：
# 启动日志应显示 NapCat.Core Version: 4.18.55bata2，WebUI 版本接口返回 4.18.55bata2
```

### 4. 回滚

```bash
git fetch --tags
git checkout v4.18.55bata2      # 回到本次发布
# 或
git reset --hard origin/main
```

## 目录结构

```
napcat/      NapCat 运行时（napcat.mjs 补丁版 + static/ + node_modules/）
shim/        反检测中间层 C 源码与编译脚本（build_shim.sh）
tools/       逆向 / 补丁工具（符号、偏移、反汇编辅助脚本）
docs/        部署与排查文档
build/       重新打包脚本（repack.py、build_windows.py）
```

## 扩展插件

以下四个扩展插件已迁移至插件商店仓库 [kelianxiaobingCN/napcat-plugin-store](https://github.com/kelianxiaobingCN/napcat-plugin-store)，**不再随仓库或安装包内置**；可在 WebUI 插件商店中安装，或手动放入 `napcat/plugins/<插件 ID>/`，启动后可在 WebUI 的插件管理中启用并打开插件页面：

| 插件 ID | 名称 | 功能 |
|---|---|---|
| `napcat-plugin-cache-cleaner` | 缓存清理 | 扫描并清理 `cache` / `logs` / `temp`，支持保留天数、单次删除上限、自动定时清理与清理历史 |
| `napcat-plugin-keyword-reply` | 关键词回复 | 群聊/私聊关键词自动回复，支持包含、完全匹配、正则、分群生效、冷却、限流、变量替换与匹配测试 |
| `napcat-plugin-group-welcome` | 入群欢迎 | 新成员入群自动发送欢迎语，支持 `@新成员`、延迟发送、全局模板与分群自定义/停用 |
| `napcat-plugin-runtime-status` | 运行状态 | 查看运行时长、内存/磁盘/系统信息、消息与事件计数、插件加载状态和历史趋势 |

插件配置与数据保存在 `~/napcat/config/plugins/<插件 ID>/` 下（即 `$PREFIX/napcat/config/plugins/<插件 ID>/`）。

## 更新日志

见 [CHANGELOG.md](CHANGELOG.md)。

### v4.18.55bata2

- Linux x86_64 预发布测试版，运行时、WebUI 与文档版本号统一为 `4.18.55bata2`
- 修复 Linux x86_64 在全新 Docker Ubuntu 22.04 上的安装与启动：补齐 `libglib2.0-0`，安装脚本先在线补全当前发行版匹配的 GUI 依赖、离线依赖不使用 `--force-depends` 且失败显式报错退出，已安装足够新版本 Linux QQ 时跳过安装；启动脚本仅在 proot/Termux/Android 环境加载 `libnss_compat.so.2`，普通 Linux/Docker 只加载 `libqt5quick.so`，并重编 `hideproot` 兼容 GLIBC ≤ 2.34
- 补齐 x86_64 Linux QQ 3.2.35-54395 与 3.2.36-55173/55539/55648/55723 的 AppID、QUA 与 Packet 偏移表
- 修复登录态失效后快速登录失败约每 2 分钟自动刷新二维码刷日志的循环：检测失效提示后停止自动刷新，保留 WebUI 手动刷新与正常二维码过期自动刷新

### v4.18.55

- 恢复插件商店的使用：默认索引优先使用维护者插件商店 `kelianxiaobingCN/napcat-plugin-store`，并合并 `HolyFoxTeam/napcat-plugin-community-index`、`ChaceQC/napcat-plugin-index` 社区索引源，多源去重、单源失败自动回退镜像；放开社区插件加载白名单限制，同时保留敏感词扫描
- 新增自定义商店索引：自定义索引源优先于默认源，留空恢复默认
- 新增下载校验：插件下载时校验 ZIP 文件头，拒绝错误页面/非压缩包，下载链接失效时给出明确提示
- 修复 WebUI 内置终端无法复制粘贴的问题：新增「复制」「复制全部」「粘贴」按钮、右键/长按菜单与 `Ctrl+Shift+C/V` 等快捷键，兼容 HTTP 非安全上下文
- 关于页面新增 Fork 仓库入口：保留官方 GitHub 链接，并显示 `GitHub · Fork` 链接指向 `kelianxiaobingCN/napcat-fork`
- 新增 Windows x86_64 便携包：自带 Node.js 22.11.0 x64、QQ 9.9.31-49738 原生运行库与 Windows 原生模块，无需安装桌面 QQ；解压后运行 `启动NapCat.bat` 即可，默认单进程模式
- 新增 `build/build_windows.py` 构建脚本，可复现生成 `NapCat.Shell.Windows.Node.zip` 与 `.sha256` 校验文件
- 缓存清理、关键词回复、入群欢迎、运行状态 4 个扩展插件不再随包内置，改为通过插件商店获取
- 修复架构兼容与版本筛选：在线更新仅识别 Release 中明确提供对应平台更新包（arm64 为 `NapCat.Shell.arm64.zip`，x86_64 为 `NapCat.Shell.x86_64.zip`，Windows x64 为 `NapCat.Shell.Windows.Node.zip`）的版本，不再把裸名 `NapCat.Shell.zip` 当作 arm64；arm64 同时忽略 Actions 临时版本，缺少对应 zip 时阻止更新，`v4.18.55bata` 等标签正确标记为预发布
- Windows 便携版恢复 WebUI 在线更新：自动识别 Windows 资产并选择 `NapCat.Shell.Windows.Node.zip`，当前 Windows 端 4.18.55 已是最新版本，不再提示“Windows 便携版不支持在线更新”
- 修复在线更新镜像连接失败：移除会占满解析线程池的并发 HEAD 测速，改为按已验证镜像优先级对实际下载地址分批校验并跟随重定向，全部镜像参与兜底；下载器支持 301/302/303/307/308 跳转与超时处理
- 版本号更新至 4.18.55

### v4.18.54

- 新增反检测中间层：隐藏 TracerPid / Seccomp 等 ptrace 痕迹
- 清理 /proc/self/maps 中的 Android 路径与注入器痕迹
- 伪装内核版本、主机名、CPU 与挂载信息为 Debian 环境
- 隐藏 /sys/fs/selinux 等 Android 特征
- Container / JS / Cmdline / Maps / Window 五组反检测生效
- 运行库改名 libqt5quick.so，路径去除 napcat 字样
- 补齐 3.2.35 与 3.2.36 的偏移表（QAe）更新
- 已完美兼容 35 及 36 版本，如有报错可能是因为手机太老或其他原因

## 免责声明

- 本项目为非官方个人改版，与 NapCat 官方、腾讯无关。
- 禁止商业用途；使用本项目产生的任何账号风险（风控、封号等）由使用者自行承担。
- 不得用于违法违规用途。

## 许可

- 本仓库修改部分：[PolyForm Noncommercial License 1.0.0](LICENSE)
- 上游 NapCat 部分：NapCat Limited Redistribution License（版权归原作者所有），见 [NOTICE.md](NOTICE.md)

## 致谢

- NapCatQQ 原作者及社区
