# dotfile-arch-linux

[简体中文](README_zh.md) / [English](README.md)

Arch Linux dotfiles 备份。最近更新：2026-09-27。

## 目录结构

```
home/           # 顶级 dotfiles (~/.*)
  .zshrc
  .bashrc
  .gitconfig
  ...

bin/            # 个人脚本 (~/bin/)
  fetch_anime.sh
  ff
  fuzzel-hitokoto.sh

local/          # 自定义配色、Fcitx5 主题、Rime 覆盖配置 (~/.local/share/ 下的选定文件)

config/         # 配置目录 (~/.config/<name>)
  niri/         # Wayland 合成器 (Niri)
  kitty/        # 终端模拟器
  nvim/         # Neovim (基于 LazyVim)
  starship/     # Shell 提示符
  fastfetch/    # 系统信息工具
  fuzzel/       # 启动器
  btop/         # 资源监控器
  yazi/         # 终端文件管理器
  fcitx5/       # 输入法 (Rime)
  cava/         # 音频可视化
  mpv/          # 媒体播放器
  noctalia/     # Niri 状态栏 (noctalia-shell) 配置与模板
  qt5ct/qt6ct/  # Qt 主题配置
  gtk-3.0/gtk-4.0/  # GTK 主题配置
  environment.d/    # 环境变量
  xsettingsd/   # Xsettings 守护进程
  xdg-desktop-portal/  # 桌面门户 (portals.conf：优先使用 KDE portal)
  pacseek/      # Pacman 前端
  yay/          # AUR 助手
  fontconfig/   # 字体配置 (CJK, 别名)
  dolphinrc     # Dolphin 文件管理器 (Niri 主力文件管理器)
  qq-flags.conf # QQ Electron wayland 参数 (环境变量失效的替代方案)
  kglobalshortcutsrc, kdeglobals, ...  # KDE rc 文件
  mimeapps.list # MIME 类型关联 (Zen/Dolphin 为默认应用)
  ...
```

## 自动备份

依赖 Bash 和 Python 3.11 或更新版本。在仓库内运行以下命令。

```bash
./run_backup.sh --dry-run           # 按应用分类列出每个选中文件，不写入
./run_backup.sh                     # 更新当前仓库中的备份
./run_backup.sh /path/to/dotfiles   # 指定空目录生成独立快照
```

备份范围以 `run_backup.sh` 中带注释的分类数组为准：Shell/Git、KDE 桌面、KDE 应用、Niri/Noctalia、GTK/Qt/字体、终端/编辑器、Yazi、Fcitx5/Rime、工具/媒体、个人脚本/服务。新增 dotfile 时添加到对应数组，使用相对 HOME 的路径；不会扫描整份 `.config`、`bin` 或应用程序数据目录。`.config/` 映射到 `config/`，`.local/` 映射到 `local/`，顶层 dotfile 放到 `home/`。

备份排除浏览器档案、QQ/微信数据和启动器、聊天记录、历史、缓存、会话、cookie、学习词库、备份副本和下载的插件源码。保留 Neovim 的 `lazy-lock.json` 和 Yazi 主题许可证。Fcitx5 备份包含 KDE 和 Niri 的独立配置、KDE 自启动项与会话启动脚本。Noctalia 保留主设置、插件清单及设置、主题模板，以及当前的 Qt6ct 和 Fcitx5 Matugen 配色。其他配色由 Noctalia 重新生成，插件需单独安装。

复制时会过滤 KDE 最近文件/历史/硬件平铺信息，清空 JSON 中识别到的凭据和 Noctalia 天气位置；其他文本检测到疑似凭据时跳过整文件。过滤仅覆盖已知格式，不保证识别所有内嵌隐私。Git 用户名/邮箱、普通本地路径、壁纸目录仍保留，公开提交前需要审阅差异。源或目标中的符号链接均不会被跟随。

备份只做覆盖更新，不删除旧文件，不提交或推送。新的排除规则也不会自动移除已经跟踪的文件。当前遗留隐私和冗余项见 [备份审计](docs/backup-audit.md)。

## 关键配置

- **合成器**: Niri
- **Shell**: Zsh + Oh-My-Zsh + Starship
- **状态栏**: noctalia-shell
- **文件管理器**: Dolphin (Niri 主力文件管理器)
- **KDE Plasma 主题**: ChromeOS-dark
- **QQ Wayland**: Electron Ozone 环境变量对 QQ 失效，改用 `~/.config/qq-flags.conf` 传入 `--ozone-platform=wayland` 等参数
- **Zen 浏览器**: 使用 noctalia 配色
- **字体**: ChillRoundM
- **图标**: Tela
- **光标**: cat_cursors (niri) / hei_cursors (KDE)
- **终端字体**: JetBrainsMonoNLNF-Regular
- **XDG Desktop Portal**: `~/.config/xdg-desktop-portal/portals.conf` 设置 `default=kde`，优先使用 KDE 的 portal

## 截图

### Niri

![Effect 1](pic/effect4.png)

### KDE

![Effect 2](pic/effect2.png)
