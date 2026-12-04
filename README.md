# dotfile-arch-linux

[简体中文](README_zh.md) / [English](README.md)

Arch Linux dotfiles backup. Last updated: 2026-09-27.

## Structure

```
home/           # Top-level dotfiles (~/.*)
  .zshrc
  .bashrc
  .gitconfig
  ...

bin/            # Personal scripts (~/bin/)
  fetch_anime.sh
  ff
  fuzzel-hitokoto.sh

local/          # Selected color schemes, Fcitx5 themes, and Rime overrides

config/         # Config directories (~/.config/<name>)
  niri/         # Wayland compositor (Niri)
  kitty/        # Terminal emulator
  nvim/         # Neovim (LazyVim based)
  starship/     # Shell prompt
  fastfetch/    # System info fetcher
  fuzzel/       # Launcher
  btop/         # Resource monitor
  yazi/         # Terminal file manager
  fcitx5/       # Input method (Rime)
  cava/         # Audio visualizer
  mpv/          # Media player
  noctalia/     # Niri bar (noctalia-shell) config & templates
  qt5ct/qt6ct/  # Qt theme config
  gtk-3.0/gtk-4.0/  # GTK theme config
  environment.d/    # Environment variables
  xsettingsd/   # Xsettings daemon
  xdg-desktop-portal/  # Desktop portal (portals.conf: prefer KDE portal)
  pacseek/      # Pacman frontend
  yay/          # AUR helper
  fontconfig/   # Font configuration (CJK, aliases)
  dolphinrc     # Dolphin file manager (main fm on Niri)
  qq-flags.conf # QQ Electron wayland flags (env var workaround)
  kglobalshortcutsrc, kdeglobals, ...  # KDE rc files
  mimeapps.list # MIME type associations (Zen/Dolphin as defaults)
  ...
```

## Backup

Requires Bash and Python 3.11 or later. Run `./run_backup.sh --dry-run` to list each selected file by category without writing anything. Run `./run_backup.sh` to update this repository, or pass an empty destination directory to create a standalone snapshot.

The commented arrays in `run_backup.sh` define the allowlist: Shell/Git, KDE desktop, KDE apps, Niri/Noctalia, appearance/fonts, terminals/editors, Yazi, input methods, tools/media, and personal scripts/services. Add new dotfiles to the corresponding array using paths relative to HOME. `.config/` maps to `config/`, `.local/` to `local/`, and top-level dotfiles to `home/`.

The backup excludes browser profiles, QQ/WeChat data and launchers, chat logs, caches, history, sessions, cookies, learned dictionaries, old backups, and downloaded plugin implementations. It retains Neovim's `lazy-lock.json` and Yazi theme licenses. The Fcitx5 backup includes separate KDE and Niri profiles, the KDE autostart entry, and the session launcher. For Noctalia, it saves the main settings, plugin settings, templates, and the current Qt6ct and Fcitx5 Matugen palettes. Noctalia regenerates the other theme outputs, and its plugins require a separate installation.

Known KDE recent-file/history/hardware-layout fields are filtered. Recognized JSON credentials and the Noctalia weather location are cleared; other text containing suspected credentials is skipped. These checks cannot detect every embedded secret. Git identity, ordinary local paths, and wallpaper directories are retained for review before publication. Source and destination symlinks are not followed.

Backups overlay selected files without deleting old destination files, committing, or pushing. Ignore rules do not untrack existing files. See the [backup audit](docs/backup-audit.md) for existing privacy issues, redundant files, and restore dependencies.

## Key Details

- **Compositor**: Niri
- **Shell**: Zsh with Oh-My-Zsh + Starship prompt
- **Niri bar**: noctalia-shell
- **File Manager**: Dolphin (primary on Niri)
- **KDE Plasma Theme**: ChromeOS-dark
- **QQ Wayland**: Electron Ozone env var has no effect on QQ; use `~/.config/qq-flags.conf` to pass `--ozone-platform=wayland` and other flags
- **Zen Browser**: uses noctalia color scheme
- **Font**: ChillRoundM
- **Icons**: Tela
- **Cursor**: cat_cursors (on niri) / hei_cursors (on KDE)
- **Terminal Font**: JetBrainsMonoNLNF-Regular
- **XDG Desktop Portal**: `~/.config/xdg-desktop-portal/portals.conf` sets `default=kde`, preferring the KDE portal

## Screenshots

### Niri

![Effect 1](pic/effect4.png)

### KDE

![Effect 2](pic/effect2.png)
