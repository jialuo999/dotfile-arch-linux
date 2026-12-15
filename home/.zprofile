# SDDM starts a non-interactive login shell before the Wayland compositor.
if [[ ! -o interactive && ${XDG_SESSION_TYPE-} == wayland &&
      -n ${XDG_SESSION_ID-} && -z ${WAYLAND_DISPLAY-} && -z ${SSH_CONNECTION-} ]]; then
    case ":${${XDG_CURRENT_DESKTOP:-}:l}:" in
        *:niri:*)
            export QT_QPA_PLATFORMTHEME=qt6ct QT_STYLE_OVERRIDE=kvantum
            ;;
        *:kde:*)
            export QT_QPA_PLATFORMTHEME=kde
            unset QT_STYLE_OVERRIDE
            ;;
    esac

    case ":${${XDG_CURRENT_DESKTOP:-}:l}:" in
        *:niri:*|*:kde:*)
            unset KDE_COLOR_SCHEME_PATH
            # D-Bus cannot remove an activation variable; overwrite stale values.
            if ! timeout 2s dbus-update-activation-environment --systemd \
                QT_QPA_PLATFORMTHEME "QT_STYLE_OVERRIDE=${QT_STYLE_OVERRIDE-}" \
                KDE_COLOR_SCHEME_PATH=; then
                logger -t desktop-qt-session 'Could not sync the Qt activation environment' || :
            fi
            ;;
    esac
fi
