# Lunara OS — a complete KDE Plasma 6 theme pack

A moonlit look for the whole desktop, built around one idea: **the phases of the moon**.
The window buttons are moon phases, the boot splash waxes from new to full moon as Plasma
loads, and the busy cursor cycles through the lunar month. Everything else stays quiet:
basalt greys, pale highland text, one harvest-gold accent.

![Lunara Night: Dolphin and Konsole over the moon wallpaper](screenshots/night-2-windows.png)

Screenshots of everything are in [`screenshots/`](screenshots/).

## What's in the pack

| Part | Night | Day | Where it installs |
|---|---|---|---|
| Global theme (applies everything below in one click) | Lunara Night | Lunara Day | `~/.local/share/plasma/look-and-feel/` |
| Colour scheme | Lunara Night | Lunara Day | `~/.local/share/color-schemes/` |
| Plasma style (panel, popups, tooltips) | Lunara — follows the colour scheme | same | `~/.local/share/plasma/desktoptheme/lunara` |
| Window decoration (moon-phase buttons) | Lunara Night | Lunara Day | `~/.local/share/aurorae/themes/` |
| Icons (Breeze + Lunara mark; folders turn gold) | `lunara` | `lunara-light` | `~/.local/share/icons/` |
| Cursors (47 designs, all 115 names, SVG + Xcursor) | Lunara Cursors | same | `~/.local/share/icons/Lunara-cursors` |
| Wallpaper (6 sizes; switches with light/dark) | moon in a night sky | daytime half moon | `~/.local/share/wallpapers/Lunara` |
| Boot splash (moon waxes with each startup stage) | ✓ | ✓ | inside the global themes |
| Login screen (SDDM, Qt 6) | Lunara | — | `/usr/share/sddm/themes/lunara` (needs admin) |
| Konsole colours + profile | Lunara | — | `~/.local/share/konsole/` |

GTK apps follow the colour scheme automatically through Breeze-GTK.

## Install

The pack comes prebuilt in `build/`, so installing needs nothing beyond KDE Plasma 6.

```bash
git clone https://github.com/Thirdfloor314/lunara-os.git
cd lunara-os
./install.sh                  # copies the themes; your desktop doesn't change yet
./install.sh --apply night    # switch to Lunara Night   (or: --apply day)
./install.sh --sddm           # also set the Lunara login screen (asks for your password)
```

`--apply` keeps your panels and widgets as they are. Before switching, it saves your current
look (global theme, colours, icons, Plasma style, cursor, window decoration, splash,
wallpaper, lock-screen wallpaper, Konsole profile) to `~/.config/lunara-os-backup.ini`.

You can also pick any single part by hand in **System Settings** (Colours, Plasma Style,
Window Decorations, Icons, Cursors, Splash Screen, Global Theme).

## Undo

```bash
./uninstall.sh                # restore your saved look, then remove Lunara's files
./uninstall.sh --keep-files   # restore your look but keep Lunara installed
./uninstall.sh --sddm         # also remove the login screen (asks for your password)
```

## Rebuild or change it

Every file in `build/` is generated from `src/`. Rebuilding needs Python 3 with Pillow,
NumPy, SciPy and PyQt6; retaking screenshots also needs `kwin_wayland` and `spectacle`.

| File | Makes |
|---|---|
| `src/tokens.py` | the palette, radii, fonts, motion — change a colour here and rebuild |
| `src/gen_colors.py` | colour schemes, Konsole scheme + profile |
| `src/moon.py` | procedural moon (craters, maria, rays, relief lighting) → wallpapers + splash phases |
| `src/gen_frames.py` | Plasma style frames, Aurorae decorations and moon-phase buttons |
| `src/gen_cursors.py` | SVG + Xcursor cursors (writes Xcursor files directly, no xcursorgen needed) |
| `src/gen_packages.py` | logo + icon themes, global themes, splash QML, SDDM theme |
| `src/shoot.sh` | retakes every screenshot in an invisible nested Plasma session |

```bash
./build.sh            # rebuild (reuses the rendered wallpapers)
./build.sh --all      # also re-render wallpapers and moon phases
./build.sh --shots    # rebuild and retake every screenshot
```

`shoot.sh` runs a hidden `kwin_wayland --virtual` with its own D-Bus and a throwaway home
folder, so it never touches your real desktop.

## Design system

**Palette, named after lunar geology**

| Token | Night | Day | Role |
|---|---|---|---|
| mare (window) | `#1B1F2A` | `#E7E9EF` | window background |
| mare_deep (view) | `#14171F` | `#F5F6F9` | lists, editors |
| header | `#1F2430` | `#DCE0E8` | toolbars, active title bar |
| crater | `#262B38` | `#F0F2F6` | buttons, fields |
| ridge | `#343B4C` | `#C5CAD5` | borders |
| regolith | `#9297A3` | `#5B6170` | secondary text |
| highland | `#E4E2DC` | `#1C202B` | primary text |
| harvest | `#E6C06E` | `#D9A93F` | accent, selection, focus |
| earthshine | `#8FB3E8` | `#2E5C9E` | links |
| flare / sage | `#EB8471` / `#8FCBA3` | `#B23A2A` / `#2D7A4B` | negative / positive |

**Type:** URW Gothic (its circular bowls echo the moon) for the wordmark, clock and splash;
Noto Sans for the interface; Hack in Konsole.
**Radii:** window 10 · dialog 12 · panel 14 · tooltip 8.
**Motion:** 140 ms button hover, 650 ms per splash phase.

**The phase motif**

| Window button | Phase | On hover |
|---|---|---|
| Minimise | waxing crescent | disc fills, shows − |
| Maximise | first quarter | disc fills, shows ⌃ |
| Restore | gibbous | disc fills, shows ⌄ |
| Close | full moon, in gold | shows × |

## Accessibility (WCAG 2.2 AA, checked from the tokens)

All 25 text pairs pass 4.5:1 and all 10 checked UI parts pass 3:1 (35 checks). Highlights:

| Pair | Night | Day |
|---|---|---|
| Body text on view | 13.8:1 | 15.1:1 |
| Secondary text on window | 5.6:1 | 5.1:1 |
| Links on view | 8.4:1 | 6.2:1 |
| Selected text on gold | 9.5:1 | 7.5:1 |
| Focus ring vs window | 9.5:1 | 3.2:1 |
| Close button vs title bar | 9.0:1 | 3.7:1 |

Two parts failed the first audit and were fixed: the login password field's resting border
(1.6:1 → 3.9:1) and the Day close button (2.0:1 → 3.7:1, now a deeper bronze).

## Notes

- The login screen lists the users on this computer, and at a real login the session picker
  remembers the last session you used.
- Kvantum isn't needed: apps use Breeze widgets with Lunara colours, which is the KDE
  default and needs nothing extra.
- Credits: the Plasma style keeps KDE Breeze's SVGs for buttons, sliders and other widgets
  (LGPL-2.0-or-later); only the frame shapes are new.
