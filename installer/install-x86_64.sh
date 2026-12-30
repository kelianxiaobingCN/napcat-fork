#!/bin/sh
# NapCat 4.18.55bata2 通用安装脚本（x86_64 Linux）
# 用法: sh install.sh <qqlinux版本下载链接|linuxqq-3.2.35-54395-amd64.deb>
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
PREFIX=${PREFIX:-${HOME:-/root}}

log() { printf '[napcat] %s\n' "$*"; }
warn() { printf '[napcat] 警告: %s\n' "$*" >&2; }
die() { printf '[napcat] 错误: %s\n' "$*" >&2; exit 1; }

ARCH=$(uname -m 2>/dev/null || true)
case "$ARCH" in
  x86_64|amd64) ;;
  *) die "此安装包仅支持 x86_64 Linux（当前架构: ${ARCH:-未知}）" ;;
esac

[ -d "$HERE/napcat" ] || die "安装包缺少 napcat/ 目录，请重新解压完整安装包"
[ -f "$HERE/loadNapCat.js" ] || die "安装包缺少 loadNapCat.js，请重新解压完整安装包"
for _lib in libnss_compat.so.2 libqt5quick.so; do
  [ -f "$HERE/shim/lib/$_lib" ] || die "安装包缺少 shim/lib/$_lib，请重新解压完整安装包"
done

SUDO=""
if [ "$(id -u)" -ne 0 ]; then
  if command -v sudo >/dev/null 2>&1; then
    SUDO="sudo"
  else
    die "安装依赖与 Linux QQ 需要 root 权限，请使用 root 或安装 sudo 后重试"
  fi
fi
as_root() {
  if [ -n "$SUDO" ]; then
    "$SUDO" "$@"
  else
    "$@"
  fi
}

for _cmd in dpkg dpkg-query dpkg-deb; do
  command -v "$_cmd" >/dev/null 2>&1 || die "未检测到 $_cmd，请确认运行环境为 Debian/Ubuntu 系 Linux"
done

TMP_DIR="${TMPDIR:-/tmp}/napcat-install-$$"
mkdir -p "$TMP_DIR"
cleanup() { rm -rf "$TMP_DIR" >/dev/null 2>&1 || true; }
trap cleanup 0 1 2 3 15

# 安装 NapCat 运行时与注入库
mkdir -p "$PREFIX/napcat" "$PREFIX/.libs"
cp -a "$HERE/napcat/." "$PREFIX/napcat/"
cp -a "$HERE/loadNapCat.js" "$PREFIX/loadNapCat.js"
cp -a "$HERE/shim/lib/." "$PREFIX/.libs/"
chmod 755 "$PREFIX/.libs/libnss_compat.so.2" "$PREFIX/.libs/libqt5quick.so"
log "已复制 NapCat 运行时与中间层到 $PREFIX"

# 1. 优先尝试用系统软件源安装当前发行版匹配的 GUI 必需依赖。
#    在线失败不致命，后面会继续使用离线依赖（但不使用 --force-depends）。
if command -v apt-get >/dev/null 2>&1 && command -v apt-cache >/dev/null 2>&1; then
  log "检查在线依赖源（失败不影响离线安装）..."
  if as_root env DEBIAN_FRONTEND=noninteractive apt-get update \
      -o Acquire::http::Timeout=10 -o Acquire::https::Timeout=10 -o Acquire::Retries=1 \
      >"$TMP_DIR/apt-update.log" 2>&1; then
    ONLINE_LIST=""
    add_online() {
      _pkg=""
      for _cand in "$@"; do
        if apt-cache show "$_cand" >/dev/null 2>&1; then
          _pkg=$_cand
          break
        fi
      done
      [ -n "$_pkg" ] && ONLINE_LIST="$ONLINE_LIST $_pkg"
    }
    # 兼容 Ubuntu 24.04+ / Debian 的 t64 软件包重命名。
    add_online libglib2.0-0t64 libglib2.0-0
    add_online libgtk-3-0t64 libgtk-3-0
    add_online libasound2t64 libasound2
    add_online libatspi2.0-0t64 libatspi2.0-0
    for _p in libnss3 libgbm1 xvfb libnotify4 libxss1 libxtst6 xdg-utils libuuid1 libsecret-1-0; do
      add_online "$_p"
    done
    if [ -n "$ONLINE_LIST" ]; then
      log "尝试在线安装 GUI 必需依赖:$ONLINE_LIST"
      # shellcheck disable=SC2086
      if ! as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
          -o DPkg::Lock::Timeout=30 -o Acquire::http::Timeout=15 -o Acquire::https::Timeout=15 \
          $ONLINE_LIST >"$TMP_DIR/apt-install.log" 2>&1; then
        warn "在线依赖安装未完全成功，将使用离线依赖补齐；apt 输出末尾如下:"
        tail -n 12 "$TMP_DIR/apt-install.log" >&2 || true
      fi
    fi
  else
    warn "apt-get update 失败或超时，跳过在线依赖补全，继续使用离线依赖"
    tail -n 8 "$TMP_DIR/apt-update.log" >&2 || true
  fi
fi

# 2. 离线依赖：跳过已安装且版本不低于离线包者、gcc-12-base 与已由 t64 包提供的依赖。
if [ -d "$HERE/deps" ]; then
  : > "$TMP_DIR/offline.list"
  for _d in "$HERE"/deps/*.deb; do
    [ -f "$_d" ] || continue
    _base=${_d##*/}
    _pkg=$(dpkg-deb -f "$_d" Package 2>/dev/null || true)
    _ver=$(dpkg-deb -f "$_d" Version 2>/dev/null || true)
    if [ -z "$_pkg" ] || [ -z "$_ver" ]; then
      warn "无法读取依赖元数据，已跳过: $_base"
      continue
    fi
    if [ "$_pkg" = "gcc-12-base" ]; then
      log "跳过 gcc-12-base（基础编译器运行时包，不应由离线依赖降级覆盖）"
      continue
    fi
    _status=$(dpkg-query -W -f='${Status}' "$_pkg" 2>/dev/null || true)
    _cur=$(dpkg-query -W -f='${Version}' "$_pkg" 2>/dev/null || true)
    case "$_status" in
      *"install ok installed"*)
        if [ -n "$_cur" ] && dpkg --compare-versions "$_cur" ge "$_ver" 2>/dev/null; then
          log "跳过已满足的依赖: $_pkg $_ver（已安装 $_cur）"
          continue
        fi
        ;;
    esac
    _t64_status=$(dpkg-query -W -f='${Status}' "${_pkg}t64" 2>/dev/null || true)
    case "$_t64_status" in
      *"install ok installed"*)
        log "跳过旧版离线依赖: $_pkg $_ver（已由 ${_pkg}t64 提供）"
        continue
        ;;
    esac
    printf '%s\n' "$_base" >> "$TMP_DIR/offline.list"
  done

  if [ -s "$TMP_DIR/offline.list" ]; then
    _count=$(wc -l < "$TMP_DIR/offline.list" | tr -d ' ')
    log "安装 $_count 个离线依赖（不使用 --force-depends）..."
    # 离线包集中在 deps/ 下，借子目录相对路径避免安装路径含空格带来的分词问题。
    # shellcheck disable=SC2046
    if ! (cd "$HERE/deps" && as_root dpkg -i $(cat "$TMP_DIR/offline.list")) >"$TMP_DIR/dpkg-deps.log" 2>&1; then
      printf '[napcat] 离线依赖安装失败，dpkg 输出末尾如下:\n' >&2
      tail -n 60 "$TMP_DIR/dpkg-deps.log" >&2 || true
      die "离线依赖安装失败（未使用 --force-depends）。请检查上方 dpkg 错误信息；系统不是 Ubuntu 22.04 时可先手动安装 xvfb libgtk-3-0 libnss3 libasound2 libgbm1 后重试"
    fi
    log "离线依赖安装完成"
  else
    log "所有离线依赖均已满足，无需安装离线包"
  fi
else
  warn "安装包缺少 deps/ 目录，跳过离线依赖；请确保系统已安装 GTK3、Xvfb、libnss3、libasound2 等依赖"
fi

# 确保没有遗留的半安装状态；失败不再静默忽略。
if ! as_root env DEBIAN_FRONTEND=noninteractive dpkg --configure -a >"$TMP_DIR/dpkg-configure.log" 2>&1; then
  printf '[napcat] dpkg --configure -a 失败，输出末尾如下:\n' >&2
  tail -n 40 "$TMP_DIR/dpkg-configure.log" >&2 || true
  die "依赖配置失败，请根据上方 dpkg 输出修复后重试"
fi

# 3. 安装 Linux QQ（本地 .deb 或 HTTP(S) 下载链接）。
QQ_SPEC="${1:-}"
if [ -n "$QQ_SPEC" ]; then
  case "$QQ_SPEC" in
    http://*|https://*)
      QQ_DEB="$TMP_DIR/linuxqq.deb"
      if command -v curl >/dev/null 2>&1; then
        curl -fL --retry 3 --connect-timeout 15 -o "$QQ_DEB" "$QQ_SPEC" || die "Linux QQ 下载失败: $QQ_SPEC"
      elif command -v wget >/dev/null 2>&1; then
        wget -O "$QQ_DEB" "$QQ_SPEC" || die "Linux QQ 下载失败: $QQ_SPEC"
      else
        die "未找到 curl/wget，无法下载 Linux QQ：$QQ_SPEC"
      fi
      ;;
    *) QQ_DEB="$QQ_SPEC" ;;
  esac
  [ -f "$QQ_DEB" ] || die "未找到 Linux QQ 安装包: $QQ_DEB"

  _qpkg=$(dpkg-deb -f "$QQ_DEB" Package 2>/dev/null || true)
  _qarch=$(dpkg-deb -f "$QQ_DEB" Architecture 2>/dev/null || true)
  _qver=$(dpkg-deb -f "$QQ_DEB" Version 2>/dev/null || true)
  [ "$_qpkg" = "linuxqq" ] || die "不是有效的 Linux QQ 安装包（Package=$_qpkg）: $QQ_DEB"
  [ "$_qarch" = "amd64" ] || die "Linux QQ 安装包架构必须为 amd64（当前: $_qarch）"
  [ -n "$_qver" ] || die "无法读取 Linux QQ 安装包版本: $QQ_DEB"

  _qstatus=$(dpkg-query -W -f='${Status}' linuxqq 2>/dev/null || true)
  _qcur=$(dpkg-query -W -f='${Version}' linuxqq 2>/dev/null || true)
  _skip_qq=0
  case "$_qstatus" in
    *"install ok installed"*)
      if [ -n "$_qcur" ] && dpkg --compare-versions "$_qcur" ge "$_qver" 2>/dev/null; then
        log "已安装 Linux QQ $_qcur（不低于安装包 $_qver），跳过安装"
        _skip_qq=1
      fi
      ;;
  esac
  if [ "$_skip_qq" != "1" ]; then
    log "安装 Linux QQ $_qver ($_qarch)..."
    if ! as_root dpkg -i "$QQ_DEB" >"$TMP_DIR/dpkg-qq.log" 2>&1; then
      printf '[napcat] Linux QQ 安装失败，dpkg 输出末尾如下:\n' >&2
      tail -n 60 "$TMP_DIR/dpkg-qq.log" >&2 || true
      die "Linux QQ 安装失败（未使用 --force-depends）。请根据上方 dpkg 输出补齐依赖后重试"
    fi
    log "Linux QQ 安装完成"
  fi
else
  if command -v qq >/dev/null 2>&1 || [ -x /opt/QQ/qq ]; then
    log "未指定 Linux QQ 安装包，检测到已安装的 Linux QQ，跳过安装"
  else
    die "未指定 Linux QQ 安装包且系统未检测到已安装的 Linux QQ；请传入 .deb 路径或下载链接"
  fi
fi

log "安装完成。启动: PREFIX=$PREFIX sh $HERE/run.sh"
log "注意：非官方版本，禁止商业用途。"
