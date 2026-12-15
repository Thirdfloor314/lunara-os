#!/bin/bash
# Lunara OS screenshot harness.
# Runs an invisible nested KWin (--virtual) + plasmashell on a private D-Bus with a
# throwaway HOME, applies the Lunara global theme there and captures screenshots.
# Your real desktop, config and plasmashell are never touched.
#
#   src/shoot.sh            all scenes -> screenshots/
#   src/shoot.sh night      one scene (night | day | splash | sddm)
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=${OUT:-$ROOT/screenshots}
mkdir -p "$OUT"

if [ "${1:-}" != "--inner" ]; then
    scenes=${*:-night day splash sddm}
    for s in $scenes; do
        echo "== scene $s"
        mkdir -p "$ROOT/.sandbox"
        timeout 240 dbus-run-session -- bash "$0" --inner "$s" < /dev/null > "$ROOT/.sandbox/$s.out" 2>&1
        grep -E "shot|FAILED" "$ROOT/.sandbox/$s.out"
        sleep 2   # sweep stragglers from that scene (marker + sandbox path; never by name)
        for p in /proc/[0-9]*; do
            [ -r "$p/environ" ] || continue
            tr '\0' '\n' < "$p/environ" 2>/dev/null | grep -q "^XDG_CONFIG_HOME=$ROOT/.sandbox/" && kill "${p#/proc/}" 2>/dev/null
        done
    done
    sleep 3   # final sweep: late starters such as plasma-keyboard (TERM, then KILL)
    for sig in TERM KILL; do
        for p in /proc/[0-9]*; do
            [ -r "$p/environ" ] || continue
            tr '\0' '\n' < "$p/environ" 2>/dev/null | grep -q "^XDG_CONFIG_HOME=$ROOT/.sandbox/" && kill -$sig "${p#/proc/}" 2>/dev/null
        done
        sleep 1
    done
    [ -z "${KEEP:-}" ] && rm -rf "$ROOT/.sandbox"
    exit 0
fi

# ------------------------------------------------------------------ inside the private bus
scene=$2
export LUNARA_SANDBOX=1
S=$ROOT/.sandbox/$scene
rm -rf "$S"; mkdir -p "$S"/{config,data,cache,state,home}
export HOME=$S/home XDG_CONFIG_HOME=$S/config XDG_DATA_HOME=$S/data XDG_CACHE_HOME=$S/cache XDG_STATE_HOME=$S/state
export KWIN_SCREENSHOT_NO_PERMISSION_CHECKS=1
# like startplasma: global-theme defaults live in kdedefaults and must be on the config path
mkdir -p "$S/config/kdedefaults"
export XDG_CONFIG_DIRS="$S/config/kdedefaults:/etc/xdg"

cleanup() {
    # kill only processes that carry this sandbox's marker, never by name
    for p in /proc/[0-9]*; do
        pid=${p#/proc/}
        [ "$pid" = "$$" ] && continue
        [ -r "$p/environ" ] || continue
        tr '\0' '\n' < "$p/environ" 2>/dev/null | grep -qx "LUNARA_SANDBOX=1" || continue
        tr '\0' '\n' < "$p/environ" 2>/dev/null | grep -qx "XDG_CONFIG_HOME=$S/config" || continue
        kill "$pid" 2>/dev/null
    done
    sleep 1
    kill -9 "$KW" 2>/dev/null
}
KW=0
trap cleanup EXIT

# install the build into the sandbox (links to the package folders)
B=$ROOT/build D=$XDG_DATA_HOME
mkdir -p "$D"/plasma/desktoptheme "$D"/plasma/look-and-feel "$D"/aurorae/themes "$D"/icons "$D"/wallpapers "$D"/color-schemes "$D"/konsole
ln -s "$B"/plasma/desktoptheme/lunara "$D"/plasma/desktoptheme/
ln -s "$B"/plasma/look-and-feel/org.lunara.* "$D"/plasma/look-and-feel/
ln -s "$B"/aurorae/themes/Lunara-* "$D"/aurorae/themes/
ln -s "$B"/icons/* "$D"/icons/
ln -s "$B"/wallpapers/Lunara "$D"/wallpapers/
cp "$B"/color-schemes/*.colors "$D"/color-schemes/
cp "$B"/konsole/* "$D"/konsole/

# a tidy demo home
mkdir -p "$HOME"/{Desktop,Documents,Downloads,Music,Pictures/Moon,Projects/lunara-os,Videos,Public,Templates}
cp "$B"/_art/phase-*.png "$HOME"/Pictures/Moon/
cp "$B"/wallpapers/Lunara/contents/images_dark/1920x1080.png "$HOME/Pictures/Lunara night.png"
cp "$B"/wallpapers/Lunara/contents/images/1920x1080.png "$HOME/Pictures/Lunara day.png"
for f in "Observation log.md" "Crater survey.ods" "Launch checklist.odt"; do echo "Lunara" > "$HOME/Documents/$f"; done
cp -r "$ROOT"/src "$HOME"/Projects/lunara-os/ 2>/dev/null

kw() { kwriteconfig6 "$@"; }
kw --file konsolerc --group "Desktop Entry" --key DefaultProfile Lunara.profile
kw --file konsolerc --group KonsoleWindow --key ShowMenuBarByDefault false
kw --file dolphinrc --group General --key RememberOpenedTabs false
kw --file dolphinrc --group General --key ShowFullPath false
kw --file kwinrc --group Plugins --key blurEnabled true
# window rules so every shot has the same composition
rule() { # n wmclass x y w h
    kw --file kwinrulesrc --group "$1" --key Description "lunara-$2"
    kw --file kwinrulesrc --group "$1" --key wmclass "$2"
    kw --file kwinrulesrc --group "$1" --key wmclassmatch 2
    kw --file kwinrulesrc --group "$1" --key position "$3,$4"
    kw --file kwinrulesrc --group "$1" --key positionrule 3
    kw --file kwinrulesrc --group "$1" --key size "$5,$6"
    kw --file kwinrulesrc --group "$1" --key sizerule 3
}
rule 1 dolphin 64 72 930 600
rule 2 konsole 560 520 640 400
rule 3 systemsettings 120 60 1180 760
kw --file kwinrulesrc --group General --key count 3
kw --file kwinrulesrc --group General --key rules "1,2,3"

SOCK=lunara-shot-$scene-$$
kwin_wayland --virtual --width 1920 --height 1080 --socket "$SOCK" --no-lockscreen > "$S/kwin.log" 2>&1 &
KW=$!
for i in $(seq 1 60); do [ -S "$XDG_RUNTIME_DIR/$SOCK" ] && break; sleep 0.25; done
export WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland XDG_SESSION_TYPE=wayland XDG_CURRENT_DESKTOP=KDE \
       KDE_FULL_SESSION=true KDE_SESSION_VERSION=6

shot() { spectacle -b -n -f -o "$OUT/$1.png" > /dev/null 2>&1 && echo "   shot $1" || echo "   FAILED $1"; }

case $scene in
night|day)
    plasmashell --no-respawn > "$S/plasma.log" 2>&1 &
    sleep 9
    plasma-apply-lookandfeel -a "org.lunara.$scene.desktop" > "$S/lnf.log" 2>&1
    plasma-apply-wallpaperimage "$D/wallpapers/Lunara" >> "$S/lnf.log" 2>&1
    qdbus-qt6 org.kde.KWin /KWin reconfigure > /dev/null 2>&1
    sleep 5
    shot "$scene-1-desktop"
    dolphin --new-window "$HOME" > /dev/null 2>&1 &
    sleep 3
    konsole --hold -e bash "$ROOT/src/demo-term.sh" > /dev/null 2>&1 &
    sleep 5
    shot "$scene-2-windows"
    qdbus-qt6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.activateLauncherMenu > /dev/null 2>&1
    sleep 3
    shot "$scene-3-launcher"
    qdbus-qt6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.activateLauncherMenu > /dev/null 2>&1
    sleep 1
    systemsettings kcm_colors > /dev/null 2>&1 &
    sleep 8
    shot "$scene-4-settings"
    ;;
splash)
    ksplashqml --test org.lunara.night.desktop > "$S/splash.log" 2>&1 &
    for i in $(seq 1 14); do sleep 0.7; shot "splash-$(printf %02d "$i")"; done
    ;;
sddm)
    sddm-greeter-qt6 --test-mode --theme "$B/sddm/lunara" > "$S/sddm.log" 2>&1 &
    sleep 6
    shot "sddm-login"
    ;;
esac
cp "$S"/*.log "$ROOT/.sandbox/" 2>/dev/null
sleep 1
