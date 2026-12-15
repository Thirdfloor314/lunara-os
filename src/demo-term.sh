#!/bin/bash
# What the Konsole window shows in the Lunara screenshots.
g=$'\e[33m'; b=$'\e[34m'; d=$'\e[2m'; r=$'\e[0m'; w=$'\e[97m'
clear
printf '\n'
printf "   ${g}    ▄▄███▄▄    ${r}   ${w}lunara${r}${d}@mare${r}\n"
printf "   ${g}  ▄██▀▀       ${w}✦${r}   ${d}─────────────────────${r}\n"
printf "   ${g} ███          ${r}    ${g}os${r}       Lunara OS 1.0\n"
printf "   ${g} ███          ${r}    ${g}shell${r}    Plasma 6 · Wayland\n"
printf "   ${g}  ▀██▄▄       ${r}    ${g}theme${r}    Lunara\n"
printf "   ${g}    ▀▀███▀▀    ${r}   ${g}accent${r}   harvest gold\n"
printf "                     ${g}cursor${r}   Lunara (phases)\n\n"
printf "   "; for c in 0 1 2 3 4 5 6 7; do printf "\e[4${c}m    \e[0m"; done; printf "\n   "
for c in 0 1 2 3 4 5 6 7; do printf "\e[10${c}m    \e[0m"; done; printf "\n\n"
printf "   ${d}~/Projects/lunara-os${r} ${g}❯${r} ls\n"
printf "   ${b}build${r}  ${b}screenshots${r}  ${b}src${r}  install.sh  README.md\n"
printf "   ${d}~/Projects/lunara-os${r} ${g}❯${r} "
