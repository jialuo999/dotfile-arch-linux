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
