#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
DRY_RUN=0
DESTINATION=$SCRIPT_DIR
DESTINATION_SET=0

usage() {
    cat <<'EOF'
用法：./run_backup.sh [--dry-run|-n] [--yes|-y] [备份目录]

只备份下方分类清单中的 dotfiles，默认写入脚本所在仓库。
--dry-run 列出实际选中的每个文件，不写入目标目录。
--yes 保留给定时任务兼容使用；脚本始终不交互。
目标中已有的旧文件不会自动清理；脚本不提交或推送 Git。
EOF
}

while (($#)); do
    case $1 in
        -n|--dry-run) DRY_RUN=1 ;;
        -y|--yes) ;;
        -h|--help) usage; exit 0 ;;
        --) shift; break ;;
        -*) printf '未知选项：%s\n' "$1" >&2; exit 2 ;;
        *)
            if ((DESTINATION_SET)); then usage >&2; exit 2; fi
            DESTINATION=$1
            DESTINATION_SET=1
            ;;
    esac
    shift
done
if (($#)); then
    if ((DESTINATION_SET || $# != 1)); then usage >&2; exit 2; fi
    DESTINATION=$1
fi
if [[ $DESTINATION == '~' ]]; then
    DESTINATION=$HOME
elif [[ $DESTINATION == '~/'* ]]; then
    DESTINATION=$HOME/${DESTINATION:2}
fi
python3 -c 'import tomllib' 2>/dev/null || { echo '需要 Python 3.11 或更新版本。' >&2; exit 1; }

# 每组使用相对 HOME 的路径；目录递归仍受 Python 中的排除规则约束。
# 不要把 .config、.local/share、浏览器或聊天软件的完整目录加进来。

# Shell / Git / 开发工具：不含历史、密钥、Oh My Zsh 的下载插件。
SHELL_DOTFILES=(
    .zshrc .zprofile .zshenv .zlogin .zlogout
    .bashrc .bash_profile .bash_logout .profile .inputrc
    .gitconfig .gitignore .npmrc .fvmrc
    .config/git/config .config/git/ignore
    .config/starship.toml .config/starship
    '.oh-my-zsh/custom/*.zsh' '.oh-my-zsh/custom/themes/*.zsh-theme'
)

# KDE 桌面 dotfiles：快捷键、窗口规则、电源、面板布局。
# 排除 kwinoutputconfig.json（硬件标识）、ksmserverrc（会话）、metainfos。
KDE_DESKTOP_DOTFILES=(
    .config/kdeglobals .config/kglobalshortcutsrc .config/kwinrc
    .config/kwinrulesrc .config/kxkbrc .config/kcminputrc .config/kaccessrc
    .config/kscreenlockerrc .config/ksplashrc .config/kded5rc
    .config/auroraerc .config/ktimezonedrc .config/kiorc .config/kioslaverc
    .config/plasma-localerc .config/plasmanotifyrc .config/plasmaparc
    .config/plasmarc .config/plasmashellrc
    .config/plasma-org.kde.plasma.desktop-appletsrc
    .config/powermanagementprofilesrc .config/powerdevilrc
    .config/systemsettingsrc
    '.local/share/color-schemes/*.colors'
)

# KDE 类应用 dotfiles：只保留偏好；最近文件、位置和历史在复制时过滤。
KDE_APP_DOTFILES=(
    .config/arkrc .config/dolphinrc .config/filelightrc .config/gwenviewrc
    .config/harunarc .config/kclockrc .config/kclockdrc .config/katerc
    .config/katevirc .config/kate-externaltoolspluginrc .config/kwriterc
    .config/kritarc .config/kritadisplayrc .config/krunnerrc
    .config/kservicemenurc .config/spectaclerc
)

# Niri / Noctalia：保留设置、手写配色与模板。
WAYLAND_DOTFILES=(
    '.config/niri/*.kdl' .config/noctalia/settings.json
    .local/state/noctalia/settings.toml
    .config/noctalia/plugins.json .config/noctalia/user-templates.toml
    .config/noctalia/templates .config/noctalia/palettes
    '.config/noctalia/plugins/*/settings.json'
    .config/fuzzel .config/xdg-desktop-portal
)

# GTK / Qt / 字体 / 桌面集成：不含 GTK 私人书签、音频 cookie、dconf 数据库。
APPEARANCE_DOTFILES=(
    .gtkrc-2.0 .config/gtkrc .config/gtkrc-2.0
    .config/gtk-3.0 .config/gtk-4.0 .config/qt5ct .config/qt6ct
    .config/fontconfig .config/xsettingsd .config/environment.d
    .config/mimeapps.list .config/user-dirs.dirs .config/user-dirs.locale
    .config/Kvantum/kvantum.kvconfig .config/Kvantum/noctalia-palette.toml
    .config/Kvantum/KvLibadwaita .config/Kvantum/KvLibadwaitaNoctalia
    .local/share/dbus-1/services/org.freedesktop.FileManager1.service
)

# 终端 / 编辑器 dotfiles
# VS Code 只取设置、键位、代码片段，不取账号、聊天、扩展和 workspaceStorage。
EDITOR_DOTFILES=(
    .config/kitty .config/nvim/init.lua .config/nvim/lua
    .config/nvim/after .config/nvim/snippets .config/nvim/lazy-lock.json
    .config/nvim/lazyvim.json .config/nvim/stylua.toml .config/nvim/.stylua.toml
    .config/Code/User/settings.json .config/Code/User/keybindings.json
    .config/Code/User/snippets
)

# Yazi dotfiles：主配置、键位、初始化、包清单、主题；主题许可证一并保留。
# 不备份下载的插件实现、预览图片和缓存。
YAZI_DOTFILES=(
    .config/yazi/yazi.toml .config/yazi/keymap.toml .config/yazi/init.lua
    .config/yazi/package.toml .config/yazi/theme.toml
    '.config/yazi/flavors/*/flavor.toml' '.config/yazi/flavors/*/tmtheme.xml'
    '.config/yazi/flavors/*/LICENSE*'
    .config/yazi_kde/yazi.toml .config/yazi_kde/keymap.toml .config/yazi_kde/init.lua
    .config/yazi_kde/package.toml .config/yazi_kde/theme.toml
    '.config/yazi_kde/flavors/*/flavor.toml' '.config/yazi_kde/flavors/*/tmtheme.xml'
    '.config/yazi_kde/flavors/*/LICENSE*'
)

# Fcitx5 / Rime：KDE 与 Niri 各用独立配置，共用主题和 Rime 用户方案覆盖。
# 只备份 Fcitx5 自启动项，不包含其他应用的自启动项或 Rime 学习数据。
INPUT_DOTFILES=(
    .config/autostart/org.fcitx.Fcitx5.desktop
    .config/fcitx5/config .config/fcitx5/profile .config/fcitx5/conf
    .config/fcitx5-niri/config .config/fcitx5-niri/profile .config/fcitx5-niri/conf
    .local/share/fcitx5/themes
    '.local/share/fcitx5/rime/*.custom.yaml'
    .local/share/fcitx5/rime/lua
)

# 命令行工具 / 媒体：配置与 shaders；排除历史、数据库和运行日志。
TOOL_DOTFILES=(
    .config/btop .config/cava .config/fastfetch .config/pacseek .config/yay
    .config/mpv/mpv.conf .config/mpv/input.conf .config/mpv/scripts
    .config/mpv/script-opts .config/mpv/shaders
)

# 用户脚本 / 自定义服务：只列出已知个人脚本，避免复制整个 ~/bin。
# systemd 只逐个列出确认手写的路径。当前 HOME 中没有确认项。
SCRIPT_DOTFILES=(
    bin/fetch_anime.sh bin/ff bin/fuzzel-hitokoto.sh bin/fcitx5-session
    bin/yazi bin/btop
)

# Cities: Skylines 字体修复：Cities.x64 当前是手写 shell 包装器，不是 ELF。
# 只取三个脚本；不复制游戏二进制、Workshop、存档或诊断日志。
GAME_SCRIPT_DOTFILES=(
    .local/share/Steam/steamapps/common/Cities_Skylines/font-diag.sh
    .local/share/Steam/steamapps/common/Cities_Skylines/Cities.x64
    .local/share/Steam/steamapps/common/Cities_Skylines/patch-fonts.py
)

BACKUP_ARGS=()
add_group() {
    local category=$1
    shift
    local pattern
    for pattern in "$@"; do
        BACKUP_ARGS+=(--item "$category" "$pattern")
    done
}
add_group 'Shell / Git' "${SHELL_DOTFILES[@]}"
add_group 'KDE 桌面' "${KDE_DESKTOP_DOTFILES[@]}"
add_group 'KDE 应用' "${KDE_APP_DOTFILES[@]}"
add_group 'Niri / Noctalia' "${WAYLAND_DOTFILES[@]}"
add_group 'GTK / Qt / 字体' "${APPEARANCE_DOTFILES[@]}"
add_group '终端 / 编辑器' "${EDITOR_DOTFILES[@]}"
add_group 'Yazi' "${YAZI_DOTFILES[@]}"
add_group 'Fcitx5 / Rime' "${INPUT_DOTFILES[@]}"
add_group '工具 / 媒体' "${TOOL_DOTFILES[@]}"
add_group '个人脚本 / 服务' "${SCRIPT_DOTFILES[@]}"
add_group '游戏修复脚本' "${GAME_SCRIPT_DOTFILES[@]}"

if ((DRY_RUN)); then BACKUP_ARGS+=(--dry-run); fi
exec python3 "$SCRIPT_DIR/scripts/backup_dotfiles.py" \
    --source-home "$HOME" --destination "$DESTINATION" "${BACKUP_ARGS[@]}"
