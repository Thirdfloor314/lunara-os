"""Lunara cursors: SVG (Plasma 6.2+ scalable cursors) + Xcursor bitmaps for X11/XWayland.

32-unit canvas == nominal size 24 (same convention as Breeze). Pale highland fill,
basalt outline, soft shadow. Busy cursors cycle through the moon's phases in gold.
"""
import math
import os
import shutil
import struct
import json

from PyQt6.QtCore import QByteArray, QRectF, Qt
from PyQt6.QtGui import QGuiApplication, QImage, QPainter
from PyQt6.QtSvg import QSvgRenderer

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "build", "icons", "Lunara-cursors")
BREEZE = "/usr/share/icons/breeze_cursors/cursors"

FILL, INK = "#F4F2EC", "#14171F"
GOLD, BLUE, SAGE, CORAL, DARK = "#E6C06E", "#8FB3E8", "#8FCBA3", "#EB8471", "#262B38"
SIZES = [24, 30, 36, 48, 60, 72, 96]

SHADOW_FILTER = ('<filter id="sh" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB">'
                 '<feGaussianBlur stdDeviation=".75"/></filter>')


def svg(body, shapes_for_shadow=""):
    sh = f'<g transform="translate(.4 1.1)" filter="url(#sh)" opacity=".32">{shapes_for_shadow}</g>' if shapes_for_shadow else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'
            f'<defs>{SHADOW_FILTER}</defs>{sh}{body}</svg>')


def solid(d, fill=FILL, w=2.3, extra=""):
    """A filled shape with an outer outline (outline stroke drawn under the fill)."""
    out = f'<path d="{d}" style="fill:{INK};stroke:{INK};stroke-width:{w};stroke-linejoin:round"/>'
    return out + f'<path d="{d}" style="fill:{fill}"/>' + extra, f'<path d="{d}" style="fill:#000;stroke:#000;stroke-width:{w};stroke-linejoin:round"/>'


def lines(d, w=1.8, col=FILL, cap="round"):
    out = f'<path d="{d}" style="fill:none;stroke:{INK};stroke-width:{w + 2.3};stroke-linecap:{cap};stroke-linejoin:round"/>'
    out += f'<path d="{d}" style="fill:none;stroke:{col};stroke-width:{w};stroke-linecap:{cap};stroke-linejoin:round"/>'
    return out, f'<path d="{d}" style="fill:none;stroke:#000;stroke-width:{w + 2.3};stroke-linecap:{cap}"/>'


def group(parts, transform=""):
    body = "".join(p[0] for p in parts)
    shadow = "".join(p[1] for p in parts)
    if transform:
        body = f'<g transform="{transform}">{body}</g>'
        shadow = f'<g transform="{transform}">{shadow}</g>'
    return body, shadow


ARROW = "M4,4 L4,21.6 L8.6,17.5 L11.7,23.8 L14.7,22.4 L11.8,16.3 L17.8,16.1 Z"
HAND_PARTS = [
    "M10,15.5 V5.6 A1.8,1.8 0 0 1 13.6,5.6 V13",                       # index finger (as stroke-ish path below)
]


def rrect(x, y, w, h, r):
    return (f"M {x + r},{y} H {x + w - r} A {r},{r} 0 0 1 {x + w},{y + r} V {y + h - r} "
            f"A {r},{r} 0 0 1 {x + w - r},{y + h} H {x + r} A {r},{r} 0 0 1 {x},{y + h - r} "
            f"V {y + r} A {r},{r} 0 0 1 {x + r},{y} Z")


def hand(kind):
    """pointer / open / fist, built from rounded rects merged by the outline trick."""
    parts = []
    palm = rrect(8.4, 12.4, 13.0, 11.6, 3.8)
    if kind == "pointer":
        pieces = [rrect(10.0, 3.2, 3.7, 13, 1.85), palm,
                  rrect(13.4, 10.6, 3.1, 6.2, 1.55), rrect(16.0, 11.2, 3.1, 6.2, 1.55), rrect(18.4, 12.0, 3.0, 6.0, 1.5)]
        thumb = rrect(5.6, 13.6, 3.5, 7.4, 1.75)
        seams = "M16.1,12.4 V15.2 M18.6,13.2 V15.8"
    elif kind == "open":
        pieces = [palm, rrect(8.8, 5.4, 3.0, 10, 1.5), rrect(11.8, 4.0, 3.0, 11, 1.5),
                  rrect(14.8, 4.6, 3.0, 11, 1.5), rrect(17.8, 6.6, 3.0, 10, 1.5)]
        thumb = rrect(4.8, 12.6, 3.5, 8.4, 1.75)
        seams = "M11.8,10 V13.4 M14.8,10 V13.4 M17.8,10.5 V13.4"
    else:  # fist
        pieces = [rrect(8.4, 11.0, 13.0, 13.0, 3.8), rrect(8.8, 8.6, 3.2, 5.4, 1.6), rrect(11.9, 8.0, 3.2, 5.4, 1.6),
                  rrect(15.0, 8.2, 3.2, 5.4, 1.6), rrect(18.1, 9.0, 3.2, 5.4, 1.6)]
        thumb = rrect(6.4, 14.0, 3.4, 6.0, 1.7)
        seams = "M11.9,10 V12.6 M15.0,10 V12.6 M18.1,10.6 V12.6"
    allp = pieces + [thumb]
    tr = "rotate(-28 7.6 20.5)"
    outline = "".join(f'<path d="{p}" style="fill:{INK};stroke:{INK};stroke-width:2.3;stroke-linejoin:round"/>' for p in pieces)
    outline += f'<g transform="{tr}"><path d="{thumb}" style="fill:{INK};stroke:{INK};stroke-width:2.3"/></g>'
    fill = "".join(f'<path d="{p}" style="fill:{FILL}"/>' for p in pieces)
    fill += f'<g transform="{tr}"><path d="{thumb}" style="fill:{FILL}"/></g>'
    fill += f'<path d="{seams}" style="fill:none;stroke:{INK};stroke-width:.8;stroke-linecap:round;opacity:.55"/>'
    shadow = "".join(f'<path d="{p}" style="fill:#000;stroke:#000;stroke-width:2.3"/>' for p in pieces)
    shadow += f'<g transform="{tr}"><path d="{thumb}" style="fill:#000;stroke:#000;stroke-width:2.3"/></g>'
    return outline + fill, shadow


def double_arrow(angle, bar=False):
    d = ("M5,16 L10.5,10.6 L10.5,14.6 L21.5,14.6 L21.5,10.6 L27,16 L21.5,21.4 L21.5,17.4 "
         "L10.5,17.4 L10.5,21.4 Z")
    parts = [solid(d)]
    if bar:
        parts.append(solid("M14.9,6.5 h2.2 v19 h-2.2 Z"))
    return group(parts, f"rotate({angle} 16 16)")


def single_arrow(angle):
    d = "M16,4 L23,12 L18,12 L18,27 L14,27 L14,12 L9,12 Z"
    return group([solid(d)], f"rotate({angle} 16 16)")


def fleur():
    d = ("M16,3.5 L20.5,8.5 L17.4,8.5 L17.4,14.6 L23.5,14.6 L23.5,11.5 L28.5,16 L23.5,20.5 L23.5,17.4 "
         "L17.4,17.4 L17.4,23.5 L20.5,23.5 L16,28.5 L11.5,23.5 L14.6,23.5 L14.6,17.4 L8.5,17.4 L8.5,20.5 "
         "L3.5,16 L8.5,11.5 L8.5,14.6 L14.6,14.6 L14.6,8.5 L11.5,8.5 Z")
    return group([solid(d)])


def phase_path(cx, cy, r, p):
    """p in [0,1): 0 new, .25 first quarter, .5 full, .75 last quarter."""
    k = math.cos(2 * math.pi * p)          # 1 new .. -1 full
    if abs(k) > 0.995 and k > 0:
        return ""
    if k < -0.995:
        return f"M {cx - r},{cy} A {r},{r} 0 1 1 {cx + r},{cy} A {r},{r} 0 1 1 {cx - r},{cy} Z"
    rx = abs(k) * r
    top, bot = f"{cx},{cy - r}", f"{cx},{cy + r}"
    right_lit = p < 0.5
    outer = f"M {top} A {r},{r} 0 0 {1 if right_lit else 0} {bot}"
    # crescent when k>0 (terminator bulges toward lit side), gibbous when k<0
    if right_lit:
        sweep = 0 if k > 0 else 1
    else:
        sweep = 1 if k > 0 else 0
    return f"{outer} A {rx:.3f},{r} 0 0 {sweep} {top} Z"


def moon_badge(cx, cy, r, p, ring=GOLD):
    lit = phase_path(cx, cy, r, p)
    body = (f'<circle cx="{cx}" cy="{cy}" r="{r + 1.15}" style="fill:{INK}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" style="fill:{DARK}"/>')
    if lit:
        body += f'<path d="{lit}" style="fill:{GOLD}"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="{r - .35}" style="fill:none;stroke:{ring};stroke-width:.7;opacity:.55"/>'
    return body, f'<circle cx="{cx}" cy="{cy}" r="{r + 1.15}" style="fill:#000"/>'


def badge(kind):
    cx, cy, r = 22.6, 22.6, 5.0
    base = (f'<circle cx="{cx}" cy="{cy}" r="{r + 1.1}" style="fill:{INK}"/>')
    sh = f'<circle cx="{cx}" cy="{cy}" r="{r + 1.1}" style="fill:#000"/>'
    st = f"fill:none;stroke:{INK};stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round"
    if kind == "help":
        b = base + f'<circle cx="{cx}" cy="{cy}" r="{r}" style="fill:{BLUE}"/>'
        b += (f'<path d="M20.9,21.2 A1.8,1.8 0 1 1 23.6,22.7 C22.9,23.1 22.6,23.5 22.6,24.2" style="{st}"/>'
              f'<circle cx="22.6" cy="26.0" r=".85" style="fill:{INK}"/>')
    elif kind == "copy":
        b = base + f'<circle cx="{cx}" cy="{cy}" r="{r}" style="fill:{SAGE}"/>'
        b += f'<path d="M{cx},{cy - 2.6} V{cy + 2.6} M{cx - 2.6},{cy} H{cx + 2.6}" style="{st}"/>'
    elif kind == "alias":
        b = base + f'<circle cx="{cx}" cy="{cy}" r="{r}" style="fill:{BLUE}"/>'
        b += f'<path d="M20.4,24.8 L24.6,20.6 M21.6,20.4 H24.8 V23.6" style="{st}"/>'
    elif kind == "no-drop":
        b = base + f'<circle cx="{cx}" cy="{cy}" r="{r}" style="fill:{FILL}"/>'
        b += (f'<circle cx="{cx}" cy="{cy}" r="3.1" style="fill:none;stroke:{CORAL};stroke-width:1.5"/>'
              f'<path d="M20.4,24.8 L24.8,20.4" style="fill:none;stroke:{CORAL};stroke-width:1.5"/>')
    elif kind == "context-menu":
        b = (f'<path d="{rrect(18.2, 17.4, 10, 10.4, 1.8)}" style="fill:{INK};stroke:{INK};stroke-width:2.2"/>'
             f'<path d="{rrect(18.2, 17.4, 10, 10.4, 1.8)}" style="fill:{FILL}"/>'
             f'<path d="M20.6,20.4 H25.8 M20.6,22.6 H25.8 M20.6,24.8 H24.2" style="fill:none;stroke:{INK};stroke-width:1.1;stroke-linecap:round"/>')
        sh = f'<path d="{rrect(18.2, 17.4, 10, 10.4, 1.8)}" style="fill:#000;stroke:#000;stroke-width:2.2"/>'
    return b, sh


def arrow_with(extra=None):
    parts = [solid(ARROW)]
    if extra:
        parts.append(extra)
    return group(parts)


def ibeam(rot=0):
    return group([lines("M12.6,7 C14.6,7 16,7.6 16,9.2 C16,7.6 17.4,7 19.4,7 M16,9 V23 "
                        "M12.6,25 C14.6,25 16,24.4 16,22.8 C16,24.4 17.4,25 19.4,25", 1.6)],
                 f"rotate({rot} 16 16)" if rot else "")


def crosshair():
    return group([lines("M16,5 V12.5 M16,19.5 V27 M5,16 H12.5 M19.5,16 H27", 1.7, cap="butt"),
                  (f'<circle cx="16" cy="16" r="2.1" style="fill:{INK}"/><circle cx="16" cy="16" r="1.05" style="fill:{GOLD}"/>', "")])


def cell():
    return group([solid("M14,6.5 H18 V14 H25.5 V18 H18 V25.5 H14 V18 H6.5 V14 H14 Z")])


def forbidden():
    out = (f'<circle cx="16" cy="16" r="8.4" style="fill:none;stroke:{INK};stroke-width:5.2"/>'
           f'<path d="M10.1,21.9 L21.9,10.1" style="stroke:{INK};stroke-width:5.2"/>'
           f'<circle cx="16" cy="16" r="8.4" style="fill:none;stroke:{CORAL};stroke-width:2.8"/>'
           f'<path d="M10.1,21.9 L21.9,10.1" style="stroke:{CORAL};stroke-width:2.8"/>')
    return out, f'<circle cx="16" cy="16" r="10.9" style="fill:#000"/>'


def zoom(plus):
    glass = (f'<circle cx="13" cy="13" r="7.3" style="fill:{INK};stroke:{INK};stroke-width:2.3"/>'
             f'<path d="M18.2,18.2 L26,26" style="stroke:{INK};stroke-width:6;stroke-linecap:round"/>'
             f'<path d="M18.6,18.6 L25.6,25.6" style="stroke:{FILL};stroke-width:3.4;stroke-linecap:round"/>'
             f'<circle cx="13" cy="13" r="6.2" style="fill:{DARK};stroke:{FILL};stroke-width:2"/>')
    sign = "M10,13 H16" + (" M13,10 V16" if plus else "")
    glass += f'<path d="{sign}" style="stroke:{GOLD};stroke-width:1.8;stroke-linecap:round"/>'
    return glass, '<circle cx="13" cy="13" r="8.5" style="fill:#000"/><path d="M18.2,18.2 L26,26" style="stroke:#000;stroke-width:6"/>'


def pencil():
    body = solid("M4,28 L5.6,21.4 L20.6,6.4 L25.6,11.4 L10.6,26.4 Z")
    band = (f'<path d="M18.4,8.6 L23.4,13.6" style="stroke:{GOLD};stroke-width:2.2"/>'
            f'<path d="M4,28 L5.6,21.4 L10.6,26.4 Z" style="fill:{INK}"/>', "")
    return group([body, band])


def picker():
    body = solid("M4.5,27.5 L5.2,23.6 L16.4,12.4 L19.6,15.6 L8.4,26.8 Z")
    bulb = solid("M17,9.6 L22.4,4.2 A3.2,3.2 0 0 1 27.8,9.6 L22.4,15 Z", fill=GOLD)
    return group([body, bulb])


def default_arrow_mirror():
    return group([solid(ARROW)], "translate(32 0) scale(-1 1)")


def center_ptr():
    return group([solid("M16,3.6 L23,16.6 L17.7,15.2 L17.7,27 L14.3,27 L14.3,15.2 L9,16.6 Z")])


STATIC = {  # name: (builder, hotspot)
    "default": (lambda: arrow_with(), (4, 4)),
    "wayland-cursor": (lambda: arrow_with(), (4, 4)),
    "pointer": (lambda: hand("pointer"), (11.8, 3.6)),
    "openhand": (lambda: hand("open"), (14, 14)),
    "dnd-move": (lambda: hand("fist"), (14, 14)),
    "text": (lambda: ibeam(), (16, 16)),
    "vertical-text": (lambda: ibeam(90), (16, 16)),
    "crosshair": (crosshair, (16, 16)),
    "cell": (cell, (16, 16)),
    "help": (lambda: arrow_with(badge("help")), (4, 4)),
    "copy": (lambda: arrow_with(badge("copy")), (4, 4)),
    "alias": (lambda: arrow_with(badge("alias")), (4, 4)),
    "context-menu": (lambda: arrow_with(badge("context-menu")), (4, 4)),
    "no-drop": (lambda: arrow_with(badge("no-drop")), (4, 4)),
    "dnd-no-drop": (lambda: arrow_with(badge("no-drop")), (4, 4)),
    "not-allowed": (forbidden, (16, 16)),
    "pirate": (forbidden, (16, 16)),
    "x-cursor": (forbidden, (16, 16)),
    "fleur": (fleur, (16, 16)),
    "all-scroll": (fleur, (16, 16)),
    "size_hor": (lambda: double_arrow(0), (16, 16)),
    "left_side": (lambda: double_arrow(0), (16, 16)),
    "right_side": (lambda: double_arrow(0), (16, 16)),
    "size_ver": (lambda: double_arrow(90), (16, 16)),
    "top_side": (lambda: double_arrow(90), (16, 16)),
    "bottom_side": (lambda: double_arrow(90), (16, 16)),
    "size_fdiag": (lambda: double_arrow(45), (16, 16)),
    "top_left_corner": (lambda: double_arrow(45), (16, 16)),
    "bottom_right_corner": (lambda: double_arrow(45), (16, 16)),
    "size_bdiag": (lambda: double_arrow(-45), (16, 16)),
    "top_right_corner": (lambda: double_arrow(-45), (16, 16)),
    "bottom_left_corner": (lambda: double_arrow(-45), (16, 16)),
    "col-resize": (lambda: double_arrow(0, True), (16, 16)),
    "row-resize": (lambda: double_arrow(90, True), (16, 16)),
    "up-arrow": (lambda: single_arrow(0), (16, 4)),
    "right-arrow": (lambda: single_arrow(90), (28, 16)),
    "down-arrow": (lambda: single_arrow(180), (16, 28)),
    "left-arrow": (lambda: single_arrow(270), (4, 16)),
    "center_ptr": (center_ptr, (16, 3.6)),
    "right_ptr": (default_arrow_mirror, (28, 4)),
    "zoom-in": (lambda: zoom(True), (13, 13)),
    "zoom-out": (lambda: zoom(False), (13, 13)),
    "pencil": (pencil, (4, 28)),
    "draft": (pencil, (4, 28)),
    "color-picker": (picker, (4.5, 27.5)),
}
FRAMES = 12
ANIMATED = {  # name: (frame builder(p), hotspot, delay ms)
    "wait": (lambda p: moon_badge(16, 16, 9.0, p), (16, 16), 70),
    "progress": (lambda p: group([solid(ARROW), moon_badge(22.4, 22.4, 5.0, p)]), (4, 4), 70),
}


def render(svg_text, px):
    r = QSvgRenderer(QByteArray(svg_text.encode()))
    img = QImage(px, px, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    r.render(p, QRectF(0, 0, px, px))
    p.end()
    return img


def xcursor(frames, path):
    """frames: list of (nominal, QImage(premultiplied), xhot, yhot, delay)."""
    chunks = []
    for nominal, img, xh, yh, delay in frames:
        w, h = img.width(), img.height()
        ptr = img.constBits()
        ptr.setsize(img.sizeInBytes())
        pixels = bytes(ptr)  # BGRA little-endian == ARGB32 premultiplied
        if img.bytesPerLine() != w * 4:
            pixels = b"".join(pixels[y * img.bytesPerLine(): y * img.bytesPerLine() + w * 4] for y in range(h))
        header = struct.pack("<IIIIIIIII", 36, 0xFFFD0002, nominal, 1, w, h, int(xh), int(yh), delay)
        chunks.append((nominal, header + pixels))
    ntoc = len(chunks)
    pos = 16 + ntoc * 12
    toc, data = b"", b""
    for nominal, blob in chunks:
        toc += struct.pack("<III", 0xFFFD0002, nominal, pos)
        pos += len(blob)
        data += blob
    with open(path, "wb") as f:
        f.write(b"Xcur" + struct.pack("<III", 16, 0x10000, ntoc) + toc + data)


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    cur, sca = os.path.join(OUT, "cursors"), os.path.join(OUT, "cursors_scalable")
    os.makedirs(cur); os.makedirs(sca)
    made = {}
    for name, (fn, (hx, hy)) in STATIC.items():
        body, shadow = fn()
        text = svg(body, shadow)
        d = os.path.join(sca, name); os.makedirs(d)
        open(os.path.join(d, f"{name}.svg"), "w").write(text)
        json.dump([{"filename": f"{name}.svg", "hotspot_x": hx, "hotspot_y": hy, "nominal_size": 24}],
                  open(os.path.join(d, "metadata.json"), "w"), indent=4)
        frames = []
        for n in SIZES:
            px = round(n * 32 / 24)
            frames.append((n, render(text, px), round(hx * px / 32), round(hy * px / 32), 0))
        xcursor(frames, os.path.join(cur, name))
        made[name] = text
    for name, (fn, (hx, hy), delay) in ANIMATED.items():
        d = os.path.join(sca, name); os.makedirs(d)
        meta, texts = [], []
        for i in range(FRAMES):
            p = (i / FRAMES + 0.02) % 1.0
            body, shadow = fn(p)
            text = svg(body, shadow)
            texts.append(text)
            fn_ = f"{name}-{i + 1:02d}.svg"
            open(os.path.join(d, fn_), "w").write(text)
            meta.append({"filename": fn_, "delay": delay, "hotspot_x": hx, "hotspot_y": hy, "nominal_size": 24})
        json.dump(meta, open(os.path.join(d, "metadata.json"), "w"), indent=4)
        frames = []
        for n in SIZES:
            px = round(n * 32 / 24)
            for t in texts:
                frames.append((n, render(t, px), round(hx * px / 32), round(hy * px / 32), delay))
        xcursor(frames, os.path.join(cur, name))
        made[name] = texts[3]
    # aliases: mirror Breeze's link table exactly
    links = 0
    for entry in sorted(os.listdir(BREEZE)):
        src = os.path.join(BREEZE, entry)
        if os.path.islink(src):
            target = os.readlink(src)
            os.symlink(target, os.path.join(cur, entry))
            os.symlink(target, os.path.join(sca, entry))
            links += 1
        elif entry not in made:
            print("WARNING: no Lunara design for", entry)
    open(os.path.join(OUT, "index.theme"), "w").write(
        "[Icon Theme]\nName=Lunara Cursors\nComment=Moonlit cursors for Lunara OS; busy cursors cycle the lunar phases\n"
        "Inherits=breeze_cursors\n")
    open(os.path.join(OUT, "cursor.theme"), "w").write("[Icon Theme]\nInherits=Lunara-cursors\n")
    print(f"cursors ok: {len(made)} designs, {links} aliases")
    return made


def sheet(made, path):
    """Contact sheet for the screenshots folder."""
    names = ["default", "pointer", "text", "wait", "progress", "help", "copy", "alias", "context-menu",
             "no-drop", "not-allowed", "openhand", "dnd-move", "crosshair", "cell", "fleur", "size_hor",
             "size_ver", "size_fdiag", "size_bdiag", "col-resize", "zoom-in", "zoom-out", "pencil", "color-picker"]
    cols, cell_px = 9, 96
    rows = math.ceil(len(names) / cols)
    img = QImage(cols * cell_px, rows * cell_px + 0, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    for i, n in enumerate(names):
        x, y = (i % cols) * cell_px, (i // cols) * cell_px
        r = QSvgRenderer(QByteArray(made[n].encode()))
        r.render(p, QRectF(x + 8, y + 8, 80, 80))
    p.end()
    img.save(path)


if __name__ == "__main__":
    app = QGuiApplication([])
    made = build()
    os.makedirs(os.path.join(HERE, "..", "build", "_art"), exist_ok=True)
    sheet(made, os.path.join(HERE, "..", "build", "_art", "cursor-sheet.png"))
    # phase strip of the busy cursor
    strip = QImage(FRAMES * 64, 64, QImage.Format.Format_ARGB32_Premultiplied)
    strip.fill(Qt.GlobalColor.transparent)
    p = QPainter(strip)
    for i in range(FRAMES):
        body, sh = moon_badge(16, 16, 9.0, (i / FRAMES + 0.02) % 1.0)
        QSvgRenderer(QByteArray(svg(body, sh).encode())).render(p, QRectF(i * 64, 0, 64, 64))
    p.end()
    strip.save(os.path.join(HERE, "..", "build", "_art", "cursor-wait-frames.png"))
