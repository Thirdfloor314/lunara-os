#!/bin/bash
# Rebuild the Lunara OS theme pack from src/ into build/.
#   ./build.sh            everything except the slow wallpaper render (reused if present)
#   ./build.sh --all      re-render the wallpapers and splash moons too (~1 min)
#   ./build.sh --shots    rebuild, then retake every screenshot (invisible nested session)
set -euo pipefail
cd "$(dirname "$0")/src"
python3 gen_colors.py
if [ "${1:-}" = "--all" ] || [ ! -f ../build/wallpapers/Lunara/contents/images_dark/3840x2160.png ]; then
    nice python3 -W ignore moon.py phases wallpapers
fi
python3 -W ignore gen_frames.py
QT_QPA_PLATFORM=offscreen python3 gen_cursors.py 2>/dev/null
python3 -W ignore gen_packages.py
if [ "${1:-}" = "--shots" ]; then
    ./shoot.sh
    python3 -W ignore gen_packages.py   # pick up the new screenshots as theme previews
fi
echo "Build complete: $(cd .. && pwd)/build"
