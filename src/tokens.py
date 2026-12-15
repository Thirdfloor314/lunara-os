"""Lunara OS design tokens: the single source of truth for every generator.

Names come from lunar geology:
  mare      the dark basalt plains   -> window/view backgrounds (Night)
  highland  the pale anorthosite     -> text (Night), surfaces (Day)
  regolith  loose grey dust          -> secondary text
  harvest   the low gold moon        -> accent / selection / the full-moon button
  earthshine sunlight bounced off Earth onto the moon's dark side -> links
"""

NIGHT = dict(
    void="#0E1118",        # deepest: sky, shadows
    mare_deep="#14171F",   # view background (lists, editors)
    mare="#1B1F2A",        # window background
    header="#1F2430",      # toolbars + active title bar
    crater="#262B38",      # buttons, fields
    ridge="#343B4C",       # borders, separators, alternate button
    regolith="#9297A3",    # inactive / secondary text
    highland="#E4E2DC",    # primary text
    harvest="#E6C06E",     # accent, selection, focus
    harvest_dim="#B8954A", # pressed accent
    earthshine="#8FB3E8",  # links
    dusk="#B3A7DD",        # visited links
    flare="#EB8471",       # negative
    sage="#8FCBA3",        # positive
    on_accent="#1B1F2A",   # text on the gold selection
)

DAY = dict(
    void="#C9D2E0",
    mare_deep="#F5F6F9",   # view background
    mare="#E7E9EF",        # window background ("lunar dust")
    header="#DCE0E8",
    crater="#F0F2F6",      # buttons, fields
    ridge="#C5CAD5",
    regolith="#5B6170",
    highland="#1C202B",    # primary text (basalt)
    harvest="#D9A93F",     # selection fill
    harvest_dim="#A87A16", # focus ring / accent strokes (3.5:1 on view bg)
    earthshine="#2E5C9E",
    dusk="#6A4FA8",
    flare="#B23A2A",
    sage="#2D7A4B",
    on_accent="#1C202B",
)

FONTS = dict(display="URW Gothic", ui="Noto Sans", mono="Hack")

RADIUS = dict(window=10, dialog=12, panel=14, tooltip=8, widget=12, field=8, pill=999)

MOTION = dict(fast=120, normal=200, slow=400, splash_phase=650)  # ms


def rgb(hexstr):
    h = hexstr.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def csv(hexstr):
    return ",".join(str(c) for c in rgb(hexstr))


def _lin(c):
    c = c / 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hexstr):
    r, g, b = (_lin(c) for c in rgb(hexstr))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def mix(a, b, t):
    ra, rb = rgb(a), rgb(b)
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(ra, rb))
