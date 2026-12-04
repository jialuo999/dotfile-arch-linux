# Dotfiles 备份审计

本次核对了 Git 跟踪清单、当前工作目录、实际 HOME 中的配置以及配置文件之间的引用。没有删除现有文件，也没有运行真实 HOME 到仓库的覆盖备份。当前试运行选中 202 个文件；新增配置或安装情况变化会改变数量。

## 已发现的隐私问题

| 文件或目录 | 当前状态 | 判断与处理 |
| --- | --- | --- |
| `config/mozilla/` | 本地存在约 2347 个文件，未跟踪；新增忽略规则 | 含浏览器档案、站点存储、崩溃报告等。整目录不属于 dotfiles；脚本不会读取或复制。没有依据认为这些未跟踪文件已上传。 |
| `config/pulse/cookie` | 本地未跟踪，新增忽略规则 | 音频服务认证 cookie，不备份。 |
| `config/dconf/user` | 本地未跟踪，新增忽略规则 | 二进制数据库混合偏好与状态，不直接备份；有需要时应单独导出明确的设置路径。 |
| `config/katemetainfos`、`config/kwritemetainfos` | 已被 Git 跟踪 | 包含具体打开文件的路径和编辑状态；新版清单排除，已有文件仍需要单独清理。 |
| `config/gwenviewrc` 的 `[Recent Files]` | 已被 Git 跟踪 | 包含个人图片路径；新备份过滤整个最近文件节。已有仓库副本和 Git 历史没有被改写。 |
| `config/gtk-3.0/bookmarks` | 已被 Git 跟踪 | 包含用户目录、外置磁盘位置和书签。新版不备份。 |
| `config/kwinoutputconfig.json`、`config/kwinrc` | 已被 Git 跟踪 | 含显示器 UUID、设备信息及对应平铺状态。前者不再备份，后者过滤 Tiling 节。 |
| `config/gpu-screen-recorder/restore_token` | 本地存在，已经被忽略 | 认证/恢复令牌；新版清单不包含该程序数据目录。 |
| `config/secrets/` | 已被忽略 | 不遍历、不复制；`.zshrc` 引用 `ai.env` 本身可以保留。 |
| `config/noctalia/settings.json` | 已被 Git 跟踪 | 包含天气位置、头像/壁纸目录；API key 当前为空。新副本清空已知位置和凭据字段，普通资源路径保留。 |
| `home/.gitconfig` | 已被 Git 跟踪 | 含 Git 用户名与邮箱；属于有用配置，同时是身份信息。保留，由使用者决定公开身份。 |
| `home/.sys1og.conf` | 已被 Git 跟踪 | 内容为 UUID 和非文本字节，不能确认是可恢复的用户配置；不再备份。 |

对已跟踪的文本配置做了凭据赋值检查，未确认有明文 API key/密码。Polkit 插件源码和翻译中的 password 文案属于程序逻辑，不是实际密码。该检查不能证明历史提交或所有格式都没有秘密。

## 补齐的遗漏

- Shell：`.zprofile`、`.zshenv`、`.profile`、`.inputrc` 等，仅在文件实际存在时复制；Git 的 XDG 配置与忽略清单同样支持。
- KDE：面板/桌面 applet 布局 `plasma-org.kde.plasma.desktop-appletsrc`、输入设备 `kcminputrc`、`auroraerc`、Kate/截图工具偏好、自定义 `.colors` 配色文件。
- Yazi：`yazi.toml`、`keymap.toml`、`init.lua`、主题与包清单。当前机器的前三项不存在，通常意味着使用默认配置；无需生成空文件。
- Neovim：`lazy-lock.json` 是插件版本清单，应保留；旧 `.gitignore` 将其误当运行锁排除，现已修正。
- Fcitx5：`.local/share/fcitx5/themes/`，尤其 Noctalia 模板实际写入的 `Matugen/theme.conf`。
- Rime：`*.custom.yaml` 与自定义 Lua；不含 `build/`、`*.userdb/`、部署信息和 `user.yaml`。
- VS Code：只选 `User/settings.json`、键位和 snippets；不复制扩展、账号、聊天或工作区存储。
- MPV：只列配置、键位、脚本、脚本选项、shaders；当前目录没有实际配置文件，因此没有可复制项。
- 用户 systemd：只逐文件列入已确认手写的 unit 或 drop-in，当前 HOME 中没有确认项。`plasma-polkit-agent.service` 和软件包原件内容一致，启用链接及其旧备份已排除。`yin_yang.service` 和 `yin_yang.timer` 的来源未确认，未列入清单。手动编辑过的 Docker 代理 drop-in 位于 `/etc`，超出脚本的 HOME 备份范围。

## 冗余与可以保留的相似文件

- 旧副本：`home/.gtkrc-2.0.bak`、`home/.zshrc.pre-oh-my-zsh`、`config/kitty/kitty.conf.bak`、`config/fastfetch/config.jsonc.1.bak` 以及日期后缀 `.bak-*` 都不应继续备份。已有副本保留，避免在审计过程中删除用户数据。
- 运行状态：`config/fcitx5/conf/cached_layouts`、`config/ksmserverrc`、`config/fcitx/dbus/`、`config/nautilus/search-metadata` 不进入清单。
- Noctalia：只取设置、配色、模板、插件清单和插件设置；第三方插件源码与预览图片由插件管理器安装，避免重复保存上游实现。已有仓库中的源码未删除。
- `config/noctalia/templates/pywalfox-colors.json` 与 `pywalfox-colors_1.json` 当前内容完全相同，是可人工合并的副本；不按 `_1` 名称批量删除，避免误判有效变体。
- GTK3/GTK4 的 CSS、Qt5/Qt6 配色虽然部分内容相同，应用读取位置不同，应分别保留。GTK 主题不同状态的 SVG 也可能由不同路径引用，不能按内容相同直接删除。
- Yazi 主题 preview/README 不影响运行，但许可证应随主题内容保留；已移除忽略许可证的规则。
- 旧的 `home/.local/share/applications/qq.desktop`、`wechat.desktop` 是人工启动器，不是账号数据库，但本次明确不再备份 QQ/微信相关条目。`config/qq-flags.conf` 同样不在清单。

## 仍需单独安装或修正的依赖

- `config/kitty/KDE.conf` 引用 `~/.config/kitty/themes/1684 Dark.conf`，本机和仓库均缺少该路径；仓库现有 `1984 Dark.conf` 位于 kitty 根目录。需要确定期望主题后修正 include，备份脚本不替换主题选择。
- `.zshrc` 引用 Oh My Zsh 和数个下载的插件。这些是软件依赖，应安装或记录版本，不复制其整个 Git 仓库。脚本只保留自定义顶层 Zsh 配置与主题。
- Rime 使用的 `rime_ice` 方案需另行安装；这里只保存用户覆盖配置，不打包完整发行词库。
- ChromeOS-dark、图标、光标、字体等主题资源属于安装依赖，未把整个 `.icons`、fonts、Plasma/aurorae 资源目录塞进备份。
- `config/noctalia/plugins/cava-visualizer` 在 Git 索引中是一个 gitlink，现有仓库没有 `.gitmodules` 映射。新清单不复制它的工作树；插件需通过 Noctalia 插件管理器重新安装。

## 验证与使用边界

`./run_backup.sh --dry-run` 按分类列出实际文件；未匹配的候选路径表示本机未使用，直接跳过。自动测试使用临时 HOME，覆盖清单边界、遗漏补齐、备份副本过滤、隐私字段过滤、npm 凭据、重复执行、文件权限、路径重叠及源/目标符号链接。

覆盖更新不等于清理旧文件。新增 `.gitignore` 只能阻止将来误加入，已经跟踪的隐私与冗余文件仍存在；删除当前副本也不会抹掉 Git 历史。本次审计没有改写历史、提交、推送或自动清理旧备份。
