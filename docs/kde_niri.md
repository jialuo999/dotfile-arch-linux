# KDE / Niri 应用配置

- **Dolphin / Qt 6：Niri 跟壁纸，KDE 用系统配色。** Noctalia 保留 `Qt` 模板，关闭全局 `KColorScheme`；`niri-kde-colors` 生成 `~/.config/qt6ct/colors/noctalia.colors`，由 Niri 的 `QT_QPA_PLATFORMTHEME=qt6ct` 和 `qt6ct.conf` 选用。KDE 仍读 `~/.config/kdeglobals`
- **Kvantum：Niri 跟随 Noctalia 配色和深浅模式。** Niri 设置 `QT_STYLE_OVERRIDE=kvantum`、qt6ct 设置 `style=kvantum`；`kvantum-libadwaita` 和 `apply-kvantum.py` 生成并选用 `KvLibadwaitaNoctalia` 亮暗主题。`~/.config/Kvantum` 仍与 KDE 共用。
- **Fcitx5：Niri 跟壁纸，KDE 固定浅色，共用 Rime。** Niri 的 `config.kdl` 启动 `~/bin/fcitx5-session`，用 `FCITX_CONFIG_HOME` 选 `~/.config/fcitx5-niri`（`Matugen`）；Noctalia 只重载经典界面。KDE 保留 KWin Wayland 输入法入口，使用 `~/.config/fcitx5`（`default`）；桌面自启动项仅限 KDE。Rime 数据共用 `~/.local/share/fcitx5`。
- **终端工具：按桌面选配置。** Kitty 引入 `~/.config/kitty/${XDG_CURRENT_DESKTOP}.conf`；Starship、Yazi、btop 由 `~/.zshrc` 选配置。
- **文件夹和「打开所在位置」：交给 Dolphin。** `~/.config/mimeapps.list` 将 `inode/directory` 关联到 `org.kde.dolphin.desktop`；`~/.local/share/dbus-1/services/org.freedesktop.FileManager1.service` 指向 `/usr/bin/dolphin --daemon` 和 `plasma-dolphin.service`。
- **系统全局亮色暗色切换** : 回答亮色暗色模式的portal从kde改为gtk，更改 `/home/jialuo/.config/xdg-desktop-portal/niri-portals.conf`
