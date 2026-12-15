#!/bin/bash
# Lunara OS theme pack - installer (user-local; only --sddm needs an admin password).
#
#   ./install.sh                 copy every theme into ~/.local/share (nothing changes on screen)
#   ./install.sh --apply night   ...and switch the desktop to Lunara Night (or: day)
#   ./install.sh --sddm          ...and install + select the Lunara login screen (pkexec prompt)
#
# --apply never resets your panels or widgets. Your previous look is saved to
# ~/.config/lunara-os-backup.ini first, and ./uninstall.sh puts it back.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)
B=$ROOT/build
D=${XDG_DATA_HOME:-$HOME/.local/share}
CFG=${XDG_CONFIG_HOME:-$HOME/.config}
BACKUP=$CFG/lunara-os-backup.ini

apply="" sddm=0
while [ $# -gt 0 ]; do
    case $1 in
        --apply) apply=${2:-night}; shift ;;
        --sddm) sddm=1 ;;
        -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
        *) echo "Unknown option: $1 (see --help)"; exit 2 ;;
    esac
    shift
done
case $apply in ""|night|day) ;; *) echo "--apply takes night or day"; exit 2 ;; esac
[ -d "$B/plasma/look-and-feel/org.lunara.night.desktop" ] || { echo "No build found. Run ./build.sh first."; exit 1; }

put() { # src dst-dir : replace only our own folder/file of the same name
    mkdir -p "$2"
    rm -rf "$2/$(basename "$1")"
    cp -a "$1" "$2/"
}
echo "Installing Lunara into $D"
for f in "$B"/color-schemes/*.colors; do put "$f" "$D/color-schemes"; done
put "$B/plasma/desktoptheme/lunara" "$D/plasma/desktoptheme"
for p in "$B"/plasma/look-and-feel/org.lunara.*; do put "$p" "$D/plasma/look-and-feel"; done
for p in "$B"/aurorae/themes/Lunara-*; do put "$p" "$D/aurorae/themes"; done
for p in lunara lunara-light Lunara-cursors; do put "$B/icons/$p" "$D/icons"; done
put "$B/wallpapers/Lunara" "$D/wallpapers"
for f in "$B"/konsole/*; do put "$f" "$D/konsole"; done
echo "  colour schemes, Plasma style, global themes, window decorations, icons, cursors, wallpaper, Konsole: done"

if [ -n "$apply" ]; then
    if [ ! -f "$BACKUP" ]; then
        r() { kreadconfig6 "$@" 2>/dev/null || true; }
        wp=$(grep -m1 '^Image=' "$CFG/plasma-org.kde.plasma.desktop-appletsrc" 2>/dev/null | cut -d= -f2- || true)
        cat > "$BACKUP" <<EOF
[Backup]
Created=$(date -Iseconds)
LookAndFeelPackage=$(r --file kdeglobals --group KDE --key LookAndFeelPackage)
ColorScheme=$(r --file kdeglobals --group General --key ColorScheme)
IconTheme=$(r --file kdeglobals --group Icons --key Theme)
PlasmaStyle=$(r --file plasmarc --group Theme --key name)
CursorTheme=$(r --file kcminputrc --group Mouse --key cursorTheme)
DecorationLibrary=$(r --file kwinrc --group org.kde.kdecoration2 --key library)
DecorationTheme=$(r --file kwinrc --group org.kde.kdecoration2 --key theme)
SplashTheme=$(r --file ksplashrc --group KSplash --key Theme)
KonsoleProfile=$(r --file konsolerc --group "Desktop Entry" --key DefaultProfile)
LockWallpaper=$(r --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image)
Wallpaper=$wp
EOF
        echo "  saved your current look to $BACKUP"
    else
        echo "  keeping the existing backup at $BACKUP"
    fi
    echo "Applying Lunara ${apply^}"
    plasma-apply-lookandfeel -a "org.lunara.$apply.desktop"
    plasma-apply-wallpaperimage "$D/wallpapers/Lunara" > /dev/null
    kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General \
        --key Image "file://$D/wallpapers/Lunara/"
    kwriteconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile Lunara.profile
    qdbus-qt6 org.kde.KWin /KWin reconfigure > /dev/null 2>&1 || true
    echo "  done. New Konsole windows use the Lunara profile; log out and back in for the splash screen."
fi

if [ "$sddm" = 1 ]; then
    echo "Installing the Lunara login screen (an admin password prompt will appear)"
    tmp=$(mktemp -d)
    cp -a "$B/sddm/lunara" "$tmp/lunara"
    cat > "$tmp/sddm-install.sh" <<'EOF'
#!/bin/bash
set -e
src=$(dirname "$0")/lunara
rm -rf /usr/share/sddm/themes/lunara
cp -r "$src" /usr/share/sddm/themes/lunara
chmod -R a+rX /usr/share/sddm/themes/lunara
conf=/etc/sddm.conf.d/kde_settings.conf
if [ -f "$conf" ] && grep -q '^\[Theme\]' "$conf"; then
    # same file System Settings > Login Screen uses, so it keeps showing the right theme
    [ -f "$conf.before-lunara" ] || cp -p "$conf" "$conf.before-lunara"
    if sed -n '/^\[Theme\]/,/^\[/p' "$conf" | grep -q '^Current='; then
        sed -i '/^\[Theme\]/,/^\[/s/^Current=.*/Current=lunara/' "$conf"
    else
        sed -i '/^\[Theme\]/a Current=lunara' "$conf"
    fi
else
    mkdir -p /etc/sddm.conf.d
    printf '[Theme]\nCurrent=lunara\n' > /etc/sddm.conf.d/zz-lunara.conf
fi
EOF
    chmod +x "$tmp/sddm-install.sh"
    pkexec bash "$tmp/sddm-install.sh" && echo "  login screen set to Lunara (shows at next login)"
    rm -rf "$tmp"
fi
echo "Finished."
