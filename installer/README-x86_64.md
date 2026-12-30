# NapCat 4.18.55bata2（x86_64 通用安装包 · 非官方）

> ⚠️ **非官方版本，请注意辨别**
> 原版 NapCat 已停更并清空仓库。本包是个人基于 NapCat 最后开源版本 **4.18.41** 继续修改的版本，与 NapCat 官方、腾讯均无任何关系。修改部分版权归 可怜的小兵 所有。
> 禁止任何商业交易、买卖、付费分发等行为；账号风险自负。
>
> 注意：本包为 Linux x86_64 **预发布测试版 4.18.55bata2**，启动日志与 WebUI 显示的运行时版本号同步为 `4.18.55bata2`。已根据 Docker Ubuntu 22.04 实测反馈补齐 QQ 3.2.35/3.2.36 x64 的 AppID 与 Packet 偏移、修复离线依赖与登录循环问题；但仍可能存在其他兼容性问题。容器/注入环境下登录可能被服务器提前踢下线，请预留扫码恢复时间，**不要使用长期生产账号**。
>
> 登录态失效后的快速登录失败会提示“登录态已失效，请手动刷新二维码重新扫码登录”，并停止每约 2 分钟自动刷新二维码的循环；在 WebUI 手动刷新二维码或重启后重新扫码即可。

## 环境要求

- x86_64 Linux（Ubuntu / Debian 等桌面或容器均可），普通用户目录即可运行
- **Linux QQ 3.2.35-54395 amd64 `.deb`**（本包不含 QQ，支持直接传下载链接或本地 `.deb` 路径；同时兼容 QQ 3.2.35/3.2.36 x64）
- 已内置 153 个 Ubuntu 22.04（jammy）x86_64 离线依赖 deb（`deps/`，含 Xvfb、GTK3、字体、libglib2.0-0、libasound2 等 QQ 运行库）。安装脚本会先尝试用系统 apt 在线安装当前发行版匹配的 GUI 依赖（兼容 Ubuntu 24.04+ 的 t64 包名），在线失败时再使用离线依赖；离线安装会跳过已满足版本、`gcc-12-base` 与已由 t64 包提供的依赖，不使用 `--force-depends`，安装失败会直接报错退出
- 本包已内置 x86_64 版反检测/注入库（`shim/lib/libnss_compat.so.2`、`shim/lib/libqt5quick.so`），源码见 `shim/src/`（`hideproot.c`、`launcher.c`），QQ 本体需自行准备

## 本版更新（4.18.55bata2）

- 恢复插件商店的使用：默认索引优先使用维护者插件商店 `kelianxiaobingCN/napcat-plugin-store`，并合并 `HolyFoxTeam/napcat-plugin-community-index`、`ChaceQC/napcat-plugin-index` 社区索引源，多源去重、单源失败自动回退镜像；放开社区插件加载白名单限制，同时保留敏感词扫描
- 新增自定义商店索引：自定义索引源优先于默认源，留空恢复默认
- 新增下载校验：插件下载时校验 ZIP 文件头，拒绝错误页面/非压缩包，下载链接失效时给出明确提示
- 修复 WebUI 内置终端无法复制粘贴的问题：新增「复制」「复制全部」「粘贴」按钮、右键/长按菜单与 `Ctrl+Shift+C/V` 等快捷键，兼容 HTTP 非安全上下文
- 关于页面新增 Fork 仓库入口：保留官方 GitHub 链接，并显示 `GitHub · Fork` 链接指向 `kelianxiaobingCN/napcat-fork`
- 缓存清理、关键词回复、入群欢迎、运行状态 4 个扩展插件不再随包内置，改为通过插件商店获取（也可手动放入 `napcat/plugins/`）
- 补齐 x86_64 Linux QQ 3.2.35-54395 与 3.2.36-55173/55539/55648/55723 的 AppID、QUA 与 Packet 偏移表
- 修复 x86_64 安装脚本在全新 Docker Ubuntu 22.04 上静默失败：补齐 `libglib2.0-0`，安装依赖不再 `|| true` 或 `--force-depends`，离线依赖失败/Linux QQ 安装失败会输出 dpkg 错误并以非零退出；已安装不低于安装包版本的 Linux QQ 会跳过安装
- 修复 x86_64 启动脚本在普通 Docker/桌面环境错误加载 `libnss_compat.so.2`：仅在 proot/Termux/Android 环境自动加载反检测层，普通 Linux 只加载 `libqt5quick.so`；可用 `NAPCAT_HIDEPROOT_LAYER=1` 或 `=0` 强制切换；`hideproot` 重编为兼容 GLIBC ≤ 2.34
- 修复登录态失效后快速登录失败约每 2 分钟自动刷新二维码并刷日志的问题：检测失效提示后停止自动刷新，保留 WebUI 手动刷新；正常二维码过期仍自动刷新
- 版本号更新至 4.18.55bata2（运行时、WebUI 与启动弹窗同步）；详细变更见仓库 [CHANGELOG.md](https://github.com/kelianxiaobingCN/napcat-fork/blob/main/CHANGELOG.md)

## 安装 Linux QQ 与 NapCat

```sh
tar xzf napcat-4.18.55bata2-x86_64-generic.tar.gz
cd napcat-4.18.55bata2-x86_64-generic
sh install.sh <qqlinux版本下载链接>
```

- 也可以传本地 `.deb` 路径：`sh install.sh /path/to/linuxqq_3.2.35-54395_amd64.deb`
- 默认安装到当前用户目录（`~/napcat`、`~/.libs`），可用 `PREFIX=/自定义目录 sh install.sh ...` 指定
- 已经安装 Linux QQ 时，可执行 `sh install.sh` 只安装/更新 NapCat 运行时与依赖；未安装 QQ 且未传 `.deb` 时会明确报错退出
- 安装过程中会先尝试 `apt-get update` 并安装当前发行版匹配的 GUI 依赖，在线不可用或失败时会继续用离线依赖；如系统与 Ubuntu 22.04 差异过大，可手动安装 `xvfb libgtk-3-0 libnss3 libasound2 libgbm1 libglib2.0-0` 后重试

## 启动

```sh
sh run.sh
```

- 启动后 NapCat WebUI 默认监听 `http://127.0.0.1:6099`（首次启动看日志里的 `WebUi Token`）
- 数据/配置在 `$PREFIX/napcat/`（默认 `~/napcat/`）
- 反检测/注入中间层在 `$PREFIX/.libs/`：
  - `libqt5quick.so`（`launcher.c`）：启动器注入层，普通 Linux / Docker / 桌面环境默认只加载它
  - `libnss_compat.so.2`（`hideproot.c`）：反检测层，仅在 proot / Termux / Android 环境自动追加预加载；普通 Linux 默认不加载，避免误伤
  - 如需强制开关：`NAPCAT_HIDEPROOT_LAYER=1 sh run.sh` 启用反检测层；`NAPCAT_HIDEPROOT_LAYER=0 sh run.sh` 强制关闭

### 中间层重建参考命令（Linux）

```sh
# 需使用目标旧系统的工具链或 Zig 以保证 GLIBC 符号版本不高于 2.34
zig cc -target x86_64-linux-gnu.2.35 -shared -fPIC -O2 -o libnss_compat.so.2 shim/src/hideproot.c -ldl
zig cc -target x86_64-linux-gnu.2.35 -shared -fPIC -O2 -o libqt5quick.so shim/src/launcher.c -ldl
# Ubuntu 22.04 本机也可直接用：
# gcc -shared -fPIC -O2 -o libnss_compat.so.2 shim/src/hideproot.c -ldl
# gcc -shared -fPIC -O2 -o libqt5quick.so shim/src/launcher.c -ldl
```

## 更新/重装

重新执行 `sh install.sh` 即可覆盖 `napcat/` 运行时；如替换为新的 x86_64 包，先解压新版本目录再执行其中的 `install.sh`。

## 免责声明

- 本项目为非官方个人改版，与 NapCat 官方、腾讯无关。
- 禁止商业用途；使用本项目产生的任何账号风险（风控、封号等）由使用者自行承担。
- 不得用于违法违规用途。

## 许可

- 修改部分：PolyForm Noncommercial License 1.0.0（见仓库 `LICENSE`）
- 上游 NapCat 部分：NapCat Limited Redistribution License（版权归原作者所有，见 `NOTICE.md`）
