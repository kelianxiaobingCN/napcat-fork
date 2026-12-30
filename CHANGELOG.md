# 更新日志

## v4.18.55bata2

> Linux x86_64 预构建测试版（预发布）。运行时、启动日志与 WebUI 版本号同步为 `4.18.55bata2`；arm64 稳定版与 Windows 便携包仍分别使用 `v4.18.55` 与 `v4.18.55bata`。

- 版本号更新至 `4.18.55bata2`（运行时、WebUI、安装器说明与启动弹窗同步）
- 修复 Linux x86_64 在全新 Docker Ubuntu 22.04 上的安装与启动：离线依赖补齐 `libglib2.0-0`、移除无用 `gcc-12-base`；安装脚本先在线补全当前发行版匹配的 GUI 依赖（兼容 Ubuntu 24.04+ t64 包名），离线依赖不使用 `--force-depends`，依赖或 Linux QQ 安装失败显式报错并以非零退出；已安装版本不低于安装包的 Linux QQ 时跳过安装
- 修复 x86_64 启动脚本预加载策略：普通 Linux/Docker/桌面环境只加载 `libqt5quick.so`，仅在 proot/Termux/Android 环境自动追加 `libnss_compat.so.2` 反检测层，可通过 `NAPCAT_HIDEPROOT_LAYER=1/0` 强制开关；重编 `hideproot` 兼容 GLIBC ≤ 2.34；补齐安装器、启动脚本与 x86_64 说明
- 补齐 x86_64 Linux QQ 3.2.35-54395 与 3.2.36-55173/55539/55648/55723 的 AppID、QUA 与 Packet 偏移表
- 修复登录态失效后快速登录失败约每 2 分钟自动刷新二维码刷日志的循环：检测失效提示后停止自动刷新并提示手动刷新二维码，保留 WebUI 手动刷新；正常二维码过期仍自动刷新，网络错误不误判失效

## v4.18.55

> 基于 NapCat 最后版本 4.18.41 继续开发。

- 恢复插件商店的使用：默认索引优先使用维护者插件商店 `kelianxiaobingCN/napcat-plugin-store`，并合并 `HolyFoxTeam/napcat-plugin-community-index`、`ChaceQC/napcat-plugin-index` 社区索引源，多源去重、单源失败自动回退镜像；放开社区插件加载白名单限制，同时保留敏感词扫描
- 新增自定义商店索引：自定义索引源优先于默认源，留空恢复默认
- 新增下载校验：插件下载时校验 ZIP 文件头，拒绝错误页面/非压缩包，下载链接失效时给出明确提示
- 修复 WebUI 内置终端无法复制粘贴的问题：新增「复制」「复制全部」「粘贴」按钮、右键/长按菜单与 `Ctrl+Shift+C/V` 等快捷键，兼容 HTTP 非安全上下文
- 关于页面新增 Fork 仓库入口：保留官方 GitHub 链接，并显示 `GitHub · Fork` 链接指向 `kelianxiaobingCN/napcat-fork`
- 新增 Windows x86_64 便携包：自带 Node.js 22.11.0 x64、QQ 9.9.31-49738 原生运行库与 Windows x64 原生模块（MoeHoo、FFmpeg、PTY、DPAPI、napi2native），无需安装桌面 QQ；解压后运行 `启动NapCat.bat` 即可，默认使用单进程模式与 `data\` 数据目录
- 新增 `build/build_windows.py` 构建脚本，可从上游 NapCatQQ 4.18.41 的 `packages/`、解压后的 QQ 9.9.31-49738 与 Node.js v22 x64 生成 `NapCat.Shell.Windows.Node.zip`
- 缓存清理、关键词回复、入群欢迎、运行状态 4 个扩展插件不再随仓库/安装包内置，改为通过插件商店获取（也可手动放入 `napcat/plugins/`）
- 修复架构兼容与版本筛选：在线更新按当前平台严格过滤，仅显示 Release 资产中明确提供对应平台更新包（arm64 使用 `NapCat.Shell.arm64.zip`，x86_64 使用 `NapCat.Shell.x86_64.zip`，Windows x64 使用 `NapCat.Shell.Windows.Node.zip`）的版本；不再将裸名 `NapCat.Shell.zip` 推断为 arm64，arm64 同时忽略 Actions 临时版本，自动或手动更新缺少对应平台 zip 时直接阻止，避免跨架构误更新；`v4.18.55bata` 等标签正确标记为预发布
- Windows 便携版恢复 WebUI 在线更新：自动识别 Windows 资产并选择 `NapCat.Shell.Windows.Node.zip`，Windows 端 4.18.55 已是最新版本；不再提示“Windows 便携版不支持在线更新”，升级时无需再手动下载（在线更新失败仍可手动替换）
- 修复在线更新镜像连接失败：移除会占满 Node 解析线程池的并发 HEAD 测速，改为按已验证镜像优先级对实际下载地址分批校验；校验改用 GET 跟随 301/302/303/307/308 重定向并检查最终响应，全部镜像参与兜底；下载器支持 303/307/308 与相对跳转、超时及流错误清理
- 版本号更新至 4.18.55

## v4.18.54

> 本版本对 arm64 做小范围更新；同时开始对 Linux x86_64 进行研发，Linux x86 版本尚未实际测试，可能存在 bug。


> 基于 NapCat 最后版本 4.18.41 继续开发。

- 更新页面与版本检测指向本仓库（`kelianxiaobingCN/napcat-fork`），修复版本号重复 `v` 显示
- 恢复 WebUI 更新提示弹窗（仅提示一次）
- 修复直接访问 `/webui/config` 等子页面时因安装路径隐藏目录导致的 `unknown error`
- 修复更新页获取最新 tag 时命中旧镜像缓存导致版本显示滞后的问题，优先直连 GitHub 并修正解析
- 新增可移植 `launcher.c` 中间层与 x86_64 Linux 研发支持（尚未实际测试，可能存在 bug）
- 通用安装脚本支持直接传入 Linux QQ 下载链接（`sh install.sh <qqlinux版本下载链接>`）
- 移除 root 相关要求与说明，默认安装到用户目录
- 安装脚本与 AstrBot 离线安装器新增依赖版本自动检测：宿主机已装版本不低于离线包时跳过旧依赖；宿主机版本较低时优先检查在线新版本，有则下载安装，无网络或无新版本时回退离线依赖
- 移除 Linux QQ 安装的 `--allow-downgrades`，已装版本高于内置包时不再降级
- AstrBot 应用包内置修复版离线安装器（r15），x86_64 通用包内置 153 个 Ubuntu 22.04 离线依赖

## v4.18.53

> 基于 NapCat 最后版本 4.18.41 继续开发。

- 补齐 3.2.35 与 3.2.36 的偏移表（QAe）更新
- 已完美兼容 35 及 36 版本，如有报错可能是因为手机太老或其他原因
- 通用安装脚本支持直接传入 Linux QQ 下载链接（`sh install.sh <qqlinux版本下载链接>`）
- 移除 root 相关要求与说明，默认安装到用户目录

## v4.18.52

> 基于 NapCat 最后版本 4.18.41 继续开发。

- 新增反检测中间层：隐藏 TracerPid / Seccomp 等 ptrace 痕迹
- 清理 /proc/self/maps 中的 Android 路径与注入器痕迹
- 伪装内核版本、主机名、CPU 与挂载信息为 Debian 环境
- 隐藏 /sys/fs/selinux 等 Android 特征
- Container / JS / Cmdline / Maps / Window 五组反检测生效
- 运行库改名 libqt5quick.so，路径去除 napcat 字样
