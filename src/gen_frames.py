"""Lunara Plasma style (desktoptheme) + Lunara Aurorae window decorations (Night / Day).

Plasma style: Breeze's SVGs are copied; the frame pieces, blur masks and content
margins of dialogs / panel / tooltips are swapped for Lunara's rounded frames with
a lit top rim. Breeze's measured shadow pieces stay, so Plasma's sizing contract
is untouched. Colours come from the active colour scheme (ColorScheme-* classes).

Aurorae: the body + soft shadow is rendered as a raster (embedded PNG per 9-slice
cell, 2x for HiDPI); the buttons are vector moon phases.
"""
import base64
import gzip
import io
import json
import os
import shutil
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from tokens import NIGHT, DAY, RADIUS, rgb, mix

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "..", "build")
BREEZE = "/usr/share/plasma/desktoptheme/default"
for p, u in [("", "http://www.w3.org/2000/svg"), ("xlink", "http://www.w3.org/1999/xlink"),
             ("inkscape", "http://www.inkscape.org/namespaces/inkscape"),
             ("sodipodi", "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd")]:
    ET.register_namespace(p, u)

CELLS = ["topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright"]


# ----------------------------------------------------------------- Plasma style
def frame_svg(prefix, r, M, ox, oy, op, rim, side, bottom, mask=False):
    """9 frame elements, corner radius r, 1px rim. Returns SVG fragment string."""
    def bg(d):
        if mask:
            return f'<path d="{d}" style="fill:#000000"/>'
        return f'<path d="{d}" class="ColorScheme-Background" style="fill:currentColor;opacity:{op}"/>'

    def line(d, a):
        if mask:
            return f'<path d="{d}" style="fill:#000000"/>'
        return f'<path d="{d}" class="ColorScheme-Text" style="fill:currentColor;opacity:{a}"/>'

    def bounds(x, y, w, h):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" style="fill:#000000;opacity:0"/>'

    q = r - 1
    out = []
    x0, y0 = ox, oy
    g = lambda name, body: out.append(f'<g id="{prefix}{name}">{body}</g>')
    g("topleft", bounds(x0, y0, r, r)
      + line(f"M {x0},{y0+r} A {r},{r} 0 0 1 {x0+r},{y0} L {x0+r},{y0+1} A {q},{q} 0 0 0 {x0+1},{y0+r} Z", rim)
      + bg(f"M {x0+1},{y0+r} A {q},{q} 0 0 1 {x0+r},{y0+1} L {x0+r},{y0+r} Z"))
    x = ox + r
    g("top", bounds(x, y0, M, r) + line(f"M {x},{y0} h {M} v 1 h {-M} Z", rim)
      + bg(f"M {x},{y0+1} h {M} v {r-1} h {-M} Z"))
    x = ox + r + M
    g("topright", bounds(x, y0, r, r)
      + line(f"M {x},{y0} A {r},{r} 0 0 1 {x+r},{y0+r} L {x+r-1},{y0+r} A {q},{q} 0 0 0 {x},{y0+1} Z", rim)
      + bg(f"M {x},{y0+1} A {q},{q} 0 0 1 {x+r-1},{y0+r} L {x},{y0+r} Z"))
    y = oy + r
    g("left", bounds(x0, y, r, M) + line(f"M {x0},{y} h 1 v {M} h -1 Z", side)
      + bg(f"M {x0+1},{y} h {r-1} v {M} h {-(r-1)} Z"))
    g("center", bounds(ox + r, y, M, M) + bg(f"M {ox+r},{y} h {M} v {M} h {-M} Z"))
    x = ox + r + M
    g("right", bounds(x, y, r, M) + bg(f"M {x},{y} h {r-1} v {M} h {-(r-1)} Z")
      + line(f"M {x+r-1},{y} h 1 v {M} h -1 Z", side))
    y = oy + r + M
    g("bottomleft", bounds(x0, y, r, r)
      + line(f"M {x0},{y} A {r},{r} 0 0 0 {x0+r},{y+r} L {x0+r},{y+r-1} A {q},{q} 0 0 1 {x0+1},{y} Z", bottom)
      + bg(f"M {x0+1},{y} A {q},{q} 0 0 0 {x0+r},{y+r-1} L {x0+r},{y} Z"))
    x = ox + r
    g("bottom", bounds(x, y, M, r) + bg(f"M {x},{y} h {M} v {r-1} h {-M} Z")
      + line(f"M {x},{y+r-1} h {M} v 1 h {-M} Z", bottom))
    x = ox + r + M
    g("bottomright", bounds(x, y, r, r)
      + line(f"M {x},{y+r} A {r},{r} 0 0 0 {x+r},{y} L {x+r-1},{y} A {q},{q} 0 0 1 {x},{y+r-1} Z", bottom)
      + bg(f"M {x},{y+r-1} A {q},{q} 0 0 0 {x+r-1},{y} L {x},{y} Z"))
    return "".join(out)


def hints(prefix, m, ox, oy):
    s = lambda n, w, h, x: f'<rect id="{prefix}hint-{n}-margin" x="{x}" y="{oy}" width="{w}" height="{h}" style="fill:#ff6600"/>'
    return s("top", 4, m, ox) + s("bottom", 4, m, ox + 6) + s("left", m, 4, ox + 12) + s("right", m, 4, ox + 14 + m)


def restyle(src, dst, r, m, op, has_thick=False):
    raw = open(src, "rb").read()
    tree = ET.fromstring(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw)
    parent = {c: p for p in tree.iter() for c in p}
    drop = set(CELLS) | {f"mask-{c}" for c in CELLS} | {f"hint-{s}-margin" for s in ("top", "bottom", "left", "right")}
    if has_thick:
        drop.add("thick-center")
    for el in list(tree.iter()):
        if el.get("id") in drop and el in parent:
            parent[el].remove(el)
    ox = 400
    rim, side, bottom = 0.16, 0.10, 0.07
    frag = frame_svg("", r, 24, ox, 0, op, rim, side, bottom)
    frag += frame_svg("mask-", r, 24, ox + 80, 0, 1, 0, 0, 0, mask=True)
    frag += hints("", m, ox, 80)
    if has_thick:
        frag += (f'<g id="thick-center"><rect x="{ox+160}" y="0" width="24" height="24" '
                 f'class="ColorScheme-Background" style="fill:currentColor;opacity:{op}"/></g>')
    extra = ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{frag}</svg>')
    for child in list(extra):
        tree.append(child)
    tree.set("width", "600"); tree.set("height", "200"); tree.set("viewBox", "0 0 600 200")
    data = ET.tostring(tree, encoding="utf-8", xml_declaration=True)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as f:
        f.write(gzip.compress(data, 9))


def plasma_style():
    dst = os.path.join(BUILD, "plasma", "desktoptheme", "lunara")
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(BREEZE, dst)
    variants = {"": 0.86, "translucent/": 0.93, "solid/": 1.0, "opaque/": 1.0}
    kinds = {"dialogs/background.svgz": (RADIUS["dialog"], 8, False),
             "widgets/panel-background.svgz": (RADIUS["panel"], 4, True),
             "widgets/tooltip.svgz": (RADIUS["tooltip"], 6, False)}
    for v, op in variants.items():
        for rel, (r, m, thick) in kinds.items():
            src = os.path.join(BREEZE, v + rel)
            if os.path.exists(src):
                restyle(src, os.path.join(dst, v + rel), r, m, op, thick)
    meta = {
        "KPackageStructure": "Plasma/Theme",
        "KPlugin": {
            "Authors": [{"Name": "Lunara OS"}],
            "Category": "",
            "Description": "Rounded, moonlit Plasma style for Lunara OS. Follows the active colour scheme.",
            "EnabledByDefault": True,
            "Id": "lunara",
            "License": "LGPL-2.0-or-later",
            "Name": "Lunara",
            "Version": "1.0",
            "Website": "",
        },
        "X-Plasma-API-Minimum-Version": "6.0",
    }
    json.dump(meta, open(os.path.join(dst, "metadata.json"), "w"), indent=4)
    open(os.path.join(dst, "NOTICE"), "w").write(
        "Lunara Plasma style. Frame shapes by Lunara OS; all other SVGs are KDE Breeze\n"
        "(KDE Visual Design Group), LGPL-2.0-or-later.\n")
    print("plasma style ok")


# ---------------------------------------------------------------------- Aurorae
PL = PR = 26
PT, PB = 18, 34
R = 10
CW = PL + 30          # corner width (holds the whole shadow falloff)
CHT, CHB = PT + 30, PB + 16
M = 24
S = 2                 # embedded raster scale


def png_b64(img):
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def render_window(t, active, dark):
    inner_w = 2 * (CW - PL) + M
    inner_h = (CHT - PT) + M + (CHB - PB)
    W, H = PL + inner_w + PR, PT + inner_h + PB
    U = 4  # draw at 4x, keep 2x

    def mask(inset, radius):
        im = Image.new("L", (W * U, H * U), 0)
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle(
            [(PL + inset) * U, (PT + inset) * U, (PL + inner_w - inset) * U - 1, (PT + inner_h + 20) * U],
            radius=radius * U, fill=255, corners=(True, True, False, False))
        dr.rectangle([0, (PT + inner_h - inset) * U, W * U, H * U], fill=0)
        return im.resize((W * S, H * S), Image.LANCZOS)

    body = np.asarray(mask(0, R), np.float32) / 255
    inner = np.asarray(mask(1, R - 1), np.float32) / 255

    def blur_shift(a, sigma, dy, op):
        im = Image.fromarray((a * 255).astype(np.uint8))
        im = im.transform(im.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy * S))
        return np.asarray(im.filter(ImageFilter.GaussianBlur(sigma * S)), np.float32) / 255 * op

    sh_op = (0.62 if active else 0.38) if dark else (0.30 if active else 0.18)
    sh = 1 - (1 - blur_shift(body, 9 if active else 6, 6 if active else 3, sh_op)) * \
        (1 - blur_shift(body, 1.6, 1, sh_op * 0.6))
    shc = np.array(rgb("#05070C" if dark else "#2A3040"), np.float32) / 255
    hdr = np.array(rgb(t["header"] if active else t["mare"]), np.float32) / 255
    if dark:
        side = np.array(rgb(t["ridge"]), np.float32) / 255
        rimc = np.array(rgb(mix(t["header"], t["highland"], 0.20 if active else 0.10)), np.float32) / 255
    else:
        side = np.array(rgb(mix(t["header"], "#8A91A0", 0.55)), np.float32) / 255
        rimc = side
    border = np.clip(body - inner, 0, 1)
    yy = np.arange(H * S)[:, None]
    top_zone = (yy < (PT + R) * S).astype(np.float32)
    bcol = rimc * top_zone[..., None] + side * (1 - top_zone[..., None])
    col = hdr * inner[..., None] + bcol * border[..., None]           # premultiplied body
    a = body
    out_rgb = col + shc * sh[..., None] * (1 - a[..., None])
    out_a = a + sh * (1 - a)
    rgb_un = np.where(out_a[..., None] > 1e-4, out_rgb / np.maximum(out_a[..., None], 1e-4), 0)
    arr = np.concatenate([rgb_un, out_a[..., None]], -1)
    return Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA"), W, H


def deco_elements(prefix, img, W, H, oy):
    xs = [0, CW, CW + M, W]
    ys = [0, CHT, CHT + M, H]
    out = []
    k = 0
    for j in range(3):
        for i in range(3):
            x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            cell = img.crop((x0 * S, y0 * S, x1 * S, y1 * S))
            out.append(f'<image id="{prefix}{CELLS[k]}" x="{x0}" y="{y0 + oy}" width="{x1 - x0}" height="{y1 - y0}" '
                       f'preserveAspectRatio="none" xlink:href="data:image/png;base64,{png_b64(cell)}"/>')
            k += 1
    return "".join(out)


def maximized_elements(prefix, color, oy):
    out = []
    xs, ys = [0, 2, 26, 28], [0, 2, 26, 28]
    k = 0
    for j in range(3):
        for i in range(3):
            out.append(f'<rect id="{prefix}{CELLS[k]}" x="{xs[i] + 400}" y="{ys[j] + oy}" width="{xs[i+1]-xs[i]}" '
                       f'height="{ys[j+1]-ys[j]}" style="fill:{color}"/>')
            k += 1
    return "".join(out)


def decoration_svg(t, dark):
    act, W, H = render_window(t, True, dark)
    ina, _, _ = render_window(t, False, dark)
    body = deco_elements("decoration-", act, W, H, 0)
    body += deco_elements("decoration-inactive-", ina, W, H, H + 10)
    body += maximized_elements("decoration-maximized-", t["header"], 0)
    body += maximized_elements("decoration-maximized-inactive-", t["mare"], 40)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{W + 440}" height="{2 * H + 20}" viewBox="0 0 {W + 440} {2 * H + 20}">{body}</svg>')


B = 20          # button box
BR = 7.5        # disc radius


def phase_path(cx, cy, r, kind):
    top, bot = f"{cx},{cy - r}", f"{cx},{cy + r}"
    if kind == "full":
        return f"M {cx - r},{cy} A {r},{r} 0 1 1 {cx + r},{cy} A {r},{r} 0 1 1 {cx - r},{cy} Z"
    if kind == "half":
        return f"M {top} A {r},{r} 0 0 1 {bot} Z"
    rx = r * (0.45 if kind == "crescent" else 0.55)
    sweep = 0 if kind == "crescent" else 1
    return f"M {top} A {r},{r} 0 0 1 {bot} A {rx:.2f},{r} 0 0 {sweep} {top} Z"


PHASE = {"minimize": "crescent", "maximize": "half", "restore": "gibbous", "close": "full",
         "alldesktops": "ring", "keepabove": "ring", "keepbelow": "ring"}


def glyph(kind, ox):
    a, b, c = ox + 6.75, ox + 13.25, ox + 10
    return {
        "minimize": f"M {a},10 L {b},10",
        "maximize": f"M {a},11.6 L {c},8.2 L {b},11.6",
        "restore": f"M {a},8.2 L {c},11.6 L {b},8.2",
        "close": f"M {ox + 7.2},7.2 L {ox + 12.8},12.8 M {ox + 12.8},7.2 L {ox + 7.2},12.8",
        "alldesktops": f"M {c},6.75 L {c},13.25 M {a},10 L {b},10",
        "keepabove": f"M {a},11.6 L {c},8.2 L {b},11.6",
        "keepbelow": f"M {a},8.2 L {c},11.6 L {b},8.2",
    }[kind]


def button_svg(kind, t, dark):
    lit = t["highland"] if dark else t["regolith"]
    unlit = mix(t["header"], t["ridge"], 0.85) if dark else mix(t["header"], t["ridge"], 0.9)
    gold = t["harvest"] if dark else "#96690F"  # 3.66:1 on the Day title bar
    states = ["active", "hover", "pressed", "inactive", "deactivated", "hover-inactive", "pressed-inactive"]
    out = []
    for n, st in enumerate(states):
        ox = n * (B + 4)
        cx, cy = ox + B / 2, B / 2
        g = [f'<rect x="{ox}" y="0" width="{B}" height="{B}" style="fill:#000000;opacity:0"/>']
        ph = PHASE[kind]
        hovering = st.startswith("hover") or st.startswith("pressed")
        dim = st == "inactive"
        opacity = 0.22 if st == "deactivated" else (0.55 if dim else 1.0)
        if hovering:
            fill = gold if kind == "close" else lit
            if st.startswith("pressed"):
                fill = mix(fill, t["header"], 0.30)
            g.append(f'<circle cx="{cx}" cy="{cy}" r="{BR}" style="fill:{fill}"/>')
            ink = t["on_accent"] if kind == "close" else t["header"]
            g.append(f'<path d="{glyph(kind, ox)}" style="fill:none;stroke:{ink};stroke-width:1.7;'
                     f'stroke-linecap:round;stroke-linejoin:round"/>')
        else:
            l = t["regolith"] if dim else lit
            if ph == "ring":
                g.append(f'<circle cx="{cx}" cy="{cy}" r="{BR - 0.9}" style="fill:none;stroke:{l};stroke-width:1.4"/>')
                g.append(f'<circle cx="{cx + 4.2}" cy="{cy - 4.2}" r="1.9" style="fill:{l}"/>')
            else:
                g.append(f'<circle cx="{cx}" cy="{cy}" r="{BR}" style="fill:{unlit}"/>')
                col = (t["regolith"] if dim else gold) if ph == "full" else l
                g.append(f'<path d="{phase_path(cx, cy, BR, ph)}" style="fill:{col}"/>')
        out.append(f'<g id="{st}-center" style="opacity:{opacity}">{"".join(g)}</g>')
    w = len(states) * (B + 4)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{B}" viewBox="0 0 {w} {B}">{"".join(out)}</svg>'


def aurorae(t, name, dark):
    d = os.path.join(BUILD, "aurorae", "themes", name)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "decoration.svg"), "w").write(decoration_svg(t, dark))
    for kind in PHASE:
        open(os.path.join(d, f"{kind}.svg"), "w").write(button_svg(kind, t, dark))
    c = lambda h: ",".join(map(str, rgb(h)))
    open(os.path.join(d, f"{name}rc"), "w").write(f"""[General]
ActiveTextColor={c(t['highland'])}
InactiveTextColor={c(t['regolith'])}
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=140
UseTextShadow=false

[Layout]
BorderLeft=1
BorderRight=1
BorderBottom=1
TitleEdgeTop=7
TitleEdgeBottom=7
TitleEdgeLeft=10
TitleEdgeRight=10
TitleBorderLeft=10
TitleBorderRight=10
TitleHeight=20
ButtonWidth={B}
ButtonHeight={B}
ButtonSpacing=6
ButtonMarginTop=0
ExplicitButtonSpacer=10
PaddingTop={PT}
PaddingBottom={PB}
PaddingLeft={PL}
PaddingRight={PR}
TitleEdgeTopMaximized=4
TitleEdgeBottomMaximized=4
TitleEdgeLeftMaximized=8
TitleEdgeRightMaximized=8
""")
    pretty = name.replace("-", " ")
    open(os.path.join(d, "metadata.desktop"), "w").write(
        f"[Desktop Entry]\nName={pretty}\nComment=Moon-phase window buttons for Lunara OS\n"
        f"X-KDE-PluginInfo-Author=Lunara OS\nX-KDE-PluginInfo-Name={name}\n"
        f"X-KDE-PluginInfo-Version=1.0\nX-KDE-PluginInfo-License=GPL-3.0-or-later\n"
        f"X-KDE-PluginInfo-EnabledByDefault=true\n")
    json.dump({"KPackageStructure": "KWin/Aurorae", "KPlugin": {
        "Authors": [{"Name": "Lunara OS"}], "Category": "Plasma 6 Window Decorations",
        "Description": "Moon-phase window buttons for Lunara OS", "EnabledByDefault": True,
        "Id": name, "License": "GPL-3.0-or-later", "Name": pretty, "Version": "1.0"}},
        open(os.path.join(d, "metadata.json"), "w"), indent=4)
    print("aurorae", name, "ok")


if __name__ == "__main__":
    plasma_style()
    aurorae(NIGHT, "Lunara-Night", True)
    aurorae(DAY, "Lunara-Day", False)
