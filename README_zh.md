# dotfile-arch-linux

[简体中文](README_zh.md) / [English](README.md)

Arch Linux dotfiles

更新时间: 2026-12-15 UTC+8

> 注：文件不包含壁纸

除非另有说明，本仓库采用 [MIT 许可证](LICENSE)。单独附有许可证的文件或目录仍遵循其各自的许可证。

## 备份脚本

使用python脚本备份

```bash
./run_backup.sh --dry-run           # 分类列出每个选中文件
./run_backup.sh                     # 执行备份
./run_backup.sh /path/to/dotfiles   # 指定目录
```

## 截图

### Niri

![Effect 1](pic/effect6.png)

### KDE

![Effect 2](pic/effect2.png)

## 关键配置

- **桌面**: kde与niri，配色与主题隔离
- **合成器**: Niri
- **Shell**: Zsh + Oh-My-Zsh + Starship
- **状态栏**: noctalia-shell
- **应用启动器**：noctalia 内置
- **KDE Plasma 主题**: ChromeOS-dark
- **字体**: ChillRoundM
- **图标**: Tela
- **光标**: Bibata-Modern-Ice
- **终端字体**: JetBrainsMonoNLNF-Regular

[完整备份列表](BACKUP_LIST.md)
