#!/bin/bash
# NapCat 4.18.55bata2 启动脚本（x86_64）
# 普通 Linux/Docker 只加载 launcher 注入层；proot/Termux/Android 环境额外加载反检测层。
HERE=$(cd "$(dirname "$0")" && pwd)
ORIG_PREFIX=${PREFIX:-}
PREFIX=${PREFIX:-${HOME:-/root}}
export HOME=${HOME:-$PREFIX}
export NAPCAT_BOOTMAIN="$PREFIX"
export NAPCAT_WORKDIR=${NAPCAT_WORKDIR:-$PREFIX/napcat}

hide_mode=${NAPCAT_HIDEPROOT_LAYER:-auto}
proot_detected=0
if [ -n "${PROOT_LOADER:-}" ] || [ -n "${PROOT_TMP_DIR:-}" ] || [ -n "${TERMUX_VERSION:-}" ]; then
  proot_detected=1
fi
case "$ORIG_PREFIX:$HOME:${ANDROID_DATA:-}:${ANDROID_ROOT:-}" in
  *termux*|*proot*|*:/data/data/*|*:/data/user/*)
    proot_detected=1
    ;;
esac

case "$hide_mode" in
  1|true|yes|on)
    use_hide=1
    ;;
  0|false|no|off)
    use_hide=0
    ;;
  auto)
    use_hide=$proot_detected
    ;;
  *)
    echo "[napcat] 警告: 未知的 NAPCAT_HIDEPROOT_LAYER=$hide_mode，按 auto 处理" >&2
    use_hide=$proot_detected
    ;;
esac

launcher_lib="$PREFIX/.libs/libqt5quick.so"
hide_lib="$PREFIX/.libs/libnss_compat.so.2"
[ -f "$launcher_lib" ] || { echo "[napcat] 错误: 未找到 $launcher_lib，请重新执行安装脚本" >&2; exit 1; }

preload="$launcher_lib"
if [ "$use_hide" = "1" ]; then
  if [ -f "$hide_lib" ]; then
    preload="$hide_lib:$launcher_lib"
    echo "[napcat] 检测到 proot/Termux/Android 环境（或已手动启用），预加载反检测层与启动器层"
  elif [ "$hide_mode" = "auto" ]; then
    echo "[napcat] 警告: 未找到 $hide_lib，仅加载启动器层" >&2
  else
    echo "[napcat] 错误: 已启用反检测层但未找到 $hide_lib，请重新执行安装脚本" >&2
    exit 1
  fi
else
  echo "[napcat] 普通 Linux 环境，仅加载启动器层 libqt5quick.so（不加载 hideproot）"
fi
export LD_PRELOAD="$preload"

if [ -z "${DISPLAY:-}" ]; then
  if ! command -v Xvfb >/dev/null 2>&1; then
    echo "[napcat] 错误: 未找到 Xvfb，请安装 xvfb（或设置 DISPLAY 使用已有 X 服务）后重试" >&2
    exit 1
  fi
  export DISPLAY=:22
  rm -f /tmp/.X22-lock /tmp/.X11-unix/X22 2>/dev/null || true
  Xvfb :22 -screen 0 1x1x8 +extension GLX +render >/tmp/xvfb-napcat.log 2>&1 &
  XVFB_PID=$!
  sleep 1
  if ! kill -0 "$XVFB_PID" 2>/dev/null; then
    echo "[napcat] 错误: Xvfb 启动失败，日志: /tmp/xvfb-napcat.log" >&2
    tail -n 20 /tmp/xvfb-napcat.log >&2 2>/dev/null || true
    exit 1
  fi
fi

cd "$PREFIX"
QQ=$(command -v qq || true)
[ -z "$QQ" ] && [ -x /opt/QQ/qq ] && QQ=/opt/QQ/qq
[ -z "$QQ" ] && { echo "[napcat] 错误: 未找到 Linux QQ（请先安装 amd64 Linux QQ 3.2.35-54395）" >&2; exit 1; }
exec "$QQ" --no-sandbox --disable-gpu --disable-gpu-compositing --disable-dev-shm-usage
