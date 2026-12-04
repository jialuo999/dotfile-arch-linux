# KDE 与 Niri 的应用配色

## 目的

- Niri 的 Dolphin、Qt 6 应用和 Fcitx5 使用 Noctalia 的壁纸配色。
- KDE 的 Dolphin 使用系统设置选定的配色，Fcitx5 使用固定的默认浅色主题。

## 更改内容

### Dolphin 和 Qt

- Noctalia 保留内置 `Qt` 模板，关闭会应用全局配色的 `KColorScheme` 模板。
- `~/.config/noctalia/user-templates.toml` 中的 `niri-kde-colors` 生成 `~/.config/qt6ct/colors/noctalia.colors`。
- Niri 使用 `QT_QPA_PLATFORMTHEME=qt6ct`。`~/.config/qt6ct/qt6ct.conf` 指向上述 `.colors`，Qt 调色板和 KDE 取色接口都读取这份壁纸配色。KDE 会话继续读取 `~/.config/kdeglobals`。
- 换壁纸后重新打开 Dolphin，即可加载新配色。

### Fcitx5

- `~/.config/autostart/org.fcitx.Fcitx5.desktop` 调用 `~/bin/fcitx5-session`。Niri 用 `FCITX_CONFIG_HOME` 选择 `~/.config/fcitx5-niri` 中的 `Matugen` 主题，KDE 用 `~/.config/fcitx5` 中的 `default` 主题。KWin 继续使用原有的 Wayland 输入法启动器。
- Noctalia 更新 `~/.local/share/fcitx5/themes/Matugen/theme.conf` 后，只重载运行中的 Fcitx5 经典界面。
- 两个会话共用 `~/.local/share/fcitx5` 下的 Rime 数据。自启动配置在注销并重新登录后生效。

#### 2026-12-04 启动入口修复

- `~/.config/autostart/org.fcitx.Fcitx5.desktop` 当前含有 `OnlyShowIn=KDE`，不会在 Niri 中运行。
- 因此在 `~/.config/niri/config.kdl` 中显式添加 `spawn-at-startup "/home/jialuo/bin/fcitx5-session"`，确保 Niri 使用独立配置；保留 KDE 的 KWin Wayland 输入法启动器。
- Niri 配色修改 `~/.config/fcitx5-niri/conf/classicui.conf`；KDE 配色修改 `~/.config/fcitx5/conf/classicui.conf`。不要将 Matugen 设置到 KDE 那份配置中。

### 其他应用

- Kitty 通过配置文件的 `include ~/.config/kitty/${XDG_CURRENT_DESKTOP}.conf` 读入对应桌面的配色。
- Starship 在 `~/.zshrc` 中选择配置。Yazi 和 btop 由同文件中的 `yazi()` 和 `btop()` 函数处理。

### 2026-12-04 Kvantum 跟随 Noctalia

- Niri 当前设置 `QT_QPA_PLATFORMTHEME=qt6ct` 和 `QT_STYLE_OVERRIDE=kvantum`，qt6ct 的 `style=kvantum`。
- `~/.config/noctalia/user-templates.toml` 中的 `kvantum-libadwaita` 使用 `templates/kvantum-palette.toml`，生成 `~/.config/Kvantum/noctalia-palette.toml`。模板包含当前深浅模式及亮暗两套强调色、强调色上的文字颜色。
- 模板的同步钩子执行 `templates/apply-kvantum.py`。脚本从 `~/.config/Kvantum/KvLibadwaita/` 读取亮暗两套 SVG 和 kvconfig，生成 `KvLibadwaitaNoctalia/` 中的两套变体，并通过 `kvantummanager --set` 选择当前模式对应的主题。
- 备份需包含模板、转换脚本、原始主题、生成主题、当前调色板以及 `Kvantum/kvantum.kvconfig`。原始 SVG 是重新生成主题的输入，恢复时需保留。
- 原聊天已验证亮暗切换、两张测试图换色和自动选择主题。已打开的 KDE 窗口即时刷新仍未验证，必要时完全退出并重开应用。

#### 当前隔离状态与待实施方案

- 当前 Kvantum 的主题选择和主题文件仍位于共用的 `~/.config/Kvantum`。Plasma 选择 Kvantum 时也会读取这些文件。
- 原聊天观察到共用 `~/.config/kdeglobals` 已含 Noctalia 配色。因此上文描述的桌面配色隔离目标仍需进一步验证，当前不能视为完整隔离。
- 给 Niri 单独准备 KDE、qt6ct、Kvantum 主题配置，并让 KDE Portal 和 D-Bus 启动的 Dolphin 按会话选配置，属于待实施方案。原聊天后续只讨论了方案。
- Dolphin 的“选择应用程序”和文件选择弹窗已通过窗口 app_id 与进程确认由 KDE Portal 绘制。Qt Quick 弹窗的控件样式和配色需单独验证。

### 2026-12-04 Dolphin 接管“打开所在位置”

- 文件夹的 MIME 默认关联在 `~/.config/mimeapps.list`，`inode/directory` 指向 `org.kde.dolphin.desktop`。
- 用户自定义 `~/.local/share/dbus-1/services/org.freedesktop.FileManager1.service` 指定“打开所在位置”的 D-Bus 入口，备份内容如下。

```ini
[D-BUS Service]
Name=org.freedesktop.FileManager1
Exec=/usr/bin/dolphin --daemon
SystemdService=plasma-dolphin.service
```

- 原聊天已重新加载 D-Bus 配置并测试服务激活，确认 `org.freedesktop.FileManager1` 由 `/usr/bin/dolphin --daemon` 提供，`plasma-dolphin.service` 正常运行。QQ 内实际点击的结果仍待验证。
- 恢复该用户级 D-Bus 文件后，可运行 `busctl --user call org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus ReloadConfig`，再验证应用内“打开所在位置”。
- `plasma-dolphin.service` 是 Dolphin 软件包提供的 systemd unit，按本仓库规则由软件包安装提供。用户写的 D-Bus 服务选择文件进入备份。
