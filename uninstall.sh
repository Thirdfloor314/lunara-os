#!/bin/bash
# Lunara OS theme pack - uninstaller.
#
#   ./uninstall.sh               restore your previous look (from the backup) and remove Lunara's files
#   ./uninstall.sh --keep-files  restore your previous look only
#   ./uninstall.sh --sddm        also remove the Lunara login screen (pkexec prompt)
set -uo pipefail
D=${XDG_DATA_HOME:-$HOME/.local/share}
CFG=${XDG_CONFIG_HOME:-$HOME/.config}
BACKUP=$CFG/lunara-os-backup.ini
keep=0 sddm=0
for a in "$@"; do
    case $a in --keep-files) keep=1 ;; --sddm) sddm=1 ;; -h|--help) sed -n '2,7p' "$0"; exit 0 ;; esac
done

if [ -f "$BACKUP" ]; then
    g() { kreadconfig6 --file "$BACKUP" --group Backup --key "$1"; }
    echo "Restoring your previous look (saved $(g Created))"
    [ -n "$(g LookAndFeelPackage)" ] && plasma-apply-lookandfeel -a "$(g LookAndFeelPackage)"
    [ -n "$(g ColorScheme)" ] && plasma-apply-colorscheme "$(g ColorScheme)" > /dev/null
    [ -n "$(g PlasmaStyle)" ] && plasma-apply-desktoptheme "$(g PlasmaStyle)" > /dev/null
    [ -n "$(g CursorTheme)" ] && plasma-apply-cursortheme "$(g CursorTheme)" > /dev/null
    if [ -n "$(g IconTheme)" ]; then
        if [ -x /usr/libexec/plasma-changeicons ]; then /usr/libexec/plasma-changeicons "$(g IconTheme)"
        else kwriteconfig6 --file kdeglobals --group Icons --key Theme "$(g IconTheme)"; fi
    fi
    if [ -n "$(g DecorationLibrary)" ]; then
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library "$(g DecorationLibrary)"
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "$(g DecorationTheme)"
    fi
    [ -n "$(g SplashTheme)" ] && kwriteconfig6 --file ksplashrc --group KSplash --key Theme "$(g SplashTheme)"
    if [ -n "$(g KonsoleProfile)" ]; then
        kwriteconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile "$(g KonsoleProfile)"
    else
        kwriteconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile --delete
    fi
    lw=$(g LockWallpaper)
    if [ -n "$lw" ]; then
        kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image "$lw"
    else
        kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image --delete
    fi
    wp=$(g Wallpaper); wp=${wp#file://}
    [ -n "$wp" ] && [ -e "$wp" ] && plasma-apply-wallpaperimage "$wp" > /dev/null
    qdbus-qt6 org.kde.KWin /KWin reconfigure > /dev/null 2>&1 || true
    mv "$BACKUP" "$BACKUP.restored"
    echo "  done (backup kept as $BACKUP.restored)"
else
    echo "No backup found at $BACKUP, so the current look is left as it is."
fi

if [ "$keep" = 0 ]; then
    rm -f "$D"/color-schemes/LunaraNight.colors "$D"/color-schemes/LunaraDay.colors
    rm -rf "$D"/plasma/desktoptheme/lunara "$D"/plasma/look-and-feel/org.lunara.night.desktop \
           "$D"/plasma/look-and-feel/org.lunara.day.desktop "$D"/aurorae/themes/Lunara-Night \
           "$D"/aurorae/themes/Lunara-Day "$D"/icons/lunara "$D"/icons/lunara-light "$D"/icons/Lunara-cursors \
           "$D"/wallpapers/Lunara
    rm -f "$D"/konsole/Lunara.colorscheme "$D"/konsole/Lunara.profile
    echo "Removed Lunara's files from $D"
fi

if [ "$sddm" = 1 ]; then
    tmp=$(mktemp -d)
    cat > "$tmp/sddm-remove.sh" <<'EOF'
#!/bin/bash
conf=/etc/sddm.conf.d/kde_settings.conf
[ -f "$conf.before-lunara" ] && mv -f "$conf.before-lunara" "$conf"
rm -f /etc/sddm.conf.d/zz-lunara.conf
rm -rf /usr/share/sddm/themes/lunara
EOF
    pkexec bash "$tmp/sddm-remove.sh" && echo "Removed the Lunara login screen (SDDM falls back to its previous theme)"
    rm -rf "$tmp"
fi
