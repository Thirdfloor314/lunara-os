"""Assemble the screenshots folder: art exports, a labelled overview sheet, and index.html."""
import glob
import os
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont
from PyQt6.QtCore import QByteArray, QRectF, Qt
from PyQt6.QtGui import QGuiApplication, QImage, QPainter, QColor
from PyQt6.QtSvg import QSvgRenderer

from tokens import NIGHT, DAY, rgb

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
BUILD = os.path.join(ROOT, "build")
SHOTS = os.path.join(ROOT, "screenshots")


def font(family, size):
    path = subprocess.run(["fc-match", "-f", "%{file}", family], capture_output=True, text=True).stdout.strip()
    return ImageFont.truetype(path, size)


def buttons_strip(path):
    """Both decorations' buttons: rest, hover, inactive."""
    app_bg = {"Lunara-Night": NIGHT["header"], "Lunara-Day": DAY["header"]}
    W, H = 1240, 300
    img = QImage(W, H, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(QColor(NIGHT["void"]))
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    y = 30
    for th in ["Lunara-Night", "Lunara-Day"]:
        p.fillRect(QRectF(30, y, W - 60, 110), QColor(app_bg[th]))
        for col, state in enumerate(["active", "hover", "inactive"]):
            for i, kind in enumerate(["minimize", "maximize", "restore", "close"]):
                r = QSvgRenderer(os.path.join(BUILD, "aurorae", "themes", th, f"{kind}.svg"))
                r.render(p, f"{state}-center", QRectF(80 + col * 390 + i * 70, y + 27, 56, 56))
        y += 140
    p.end()
    img.save(path)


def palette(path):
    W, H = 1240, 360
    im = Image.new("RGB", (W, H), rgb(NIGHT["void"]))
    d = ImageDraw.Draw(im)
    f = font("Noto Sans", 18)
    fs = font("Noto Sans", 15)
    names = ["mare_deep", "mare", "header", "crater", "ridge", "regolith", "highland", "harvest", "earthshine", "flare", "sage"]
    for row, (label, t) in enumerate([("Night", NIGHT), ("Day", DAY)]):
        y = 40 + row * 160
        d.text((30, y + 30), label, font=f, fill=rgb(NIGHT["highland"]))
        for i, n in enumerate(names):
            x = 120 + i * 100
            d.rounded_rectangle([x, y, x + 88, y + 88], 12, fill=rgb(t[n]), outline=rgb(NIGHT["ridge"]))
            d.text((x, y + 96), n.replace("_", " "), font=fs, fill=rgb(NIGHT["regolith"]))
            d.text((x, y + 116), t[n], font=fs, fill=rgb(NIGHT["regolith"]))
    im.save(path)


def overview(path, items):
    """items: list of rows; each row a list of (file, caption)."""
    W, pad, cap = 2400, 40, 46
    f = font("Noto Sans", 24)
    title = font("URW Gothic", 64)
    rows = []
    for row in items:
        imgs = [Image.open(os.path.join(SHOTS, fn)).convert("RGB") for fn, _ in row]
        avail = W - pad * (len(row) + 1)
        ratio = sum(i.width / i.height for i in imgs)
        h = int(avail / ratio)
        rows.append([(im.resize((int(h * im.width / im.height), h), Image.LANCZOS), c) for im, (_, c) in zip(imgs, row)])
    H = 170 + sum(r[0][0].height + cap + pad for r in rows) + pad
    sheet = Image.new("RGB", (W, H), rgb(NIGHT["void"]))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 50), "lunara", font=title, fill=rgb(NIGHT["highland"]))
    d.text((pad + 260, 78), "a Plasma 6 theme pack built on the phases of the moon", font=f, fill=rgb(NIGHT["regolith"]))
    y = 170
    for r in rows:
        x = pad
        for im, c in r:
            sheet.paste(im, (x, y))
            d.text((x, y + im.height + 10), c, font=f, fill=rgb(NIGHT["regolith"]))
            x += im.width + pad
        y += r[0][0].height + cap + pad
    sheet.save(path, optimize=True)


HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lunara OS — screenshots</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin: 0; background: {void}; color: {highland}; font: 16px/1.55 "Noto Sans", system-ui, sans-serif; }}
  main {{ max-width: 1280px; margin: 0 auto; padding: 56px 28px 80px; }}
  h1 {{ font: 400 64px/1 "URW Gothic", "Century Gothic", sans-serif; letter-spacing: .12em; margin: 0 0 10px; }}
  .lede {{ color: {regolith}; max-width: 62ch; margin: 0 0 48px; }}
  h2 {{ font: 400 26px/1.2 "URW Gothic", sans-serif; letter-spacing: .04em; margin: 56px 0 18px; }}
  figure {{ margin: 0 0 28px; }}
  img {{ width: 100%; height: auto; border-radius: 10px; display: block; background: #000; }}
  figcaption {{ color: {regolith}; margin-top: 10px; max-width: 72ch; }}
  .two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
  @media (max-width: 760px) {{ .two {{ grid-template-columns: 1fr; }} }}
  a {{ color: {earthshine}; }} a:focus-visible {{ outline: 2px solid {harvest}; outline-offset: 3px; }}
</style></head>
<body><main>
<h1>lunara</h1>
<p class="lede">A complete KDE Plasma 6 theme pack built on one idea: the phases of the moon. Window buttons are moon
phases, the boot splash waxes from new to full as Plasma loads, and the busy cursor cycles the lunar month.
Install it with <code>./install.sh --apply night</code> from the <code>lunara-os</code> folder.</p>
{sections}
</main></body></html>
"""


def gallery(sections):
    out = []
    for title, figs in sections:
        out.append(f"<h2>{title}</h2>")
        if len(figs) == 2:
            out.append('<div class="two">')
        for fn, cap in figs:
            out.append(f'<figure><a href="{fn}"><img src="{fn}" alt="{cap}" loading="lazy"></a><figcaption>{cap}</figcaption></figure>')
        if len(figs) == 2:
            out.append("</div>")
    return HTML.format(sections="\n".join(out), **NIGHT)


if __name__ == "__main__":
    app = QGuiApplication([])
    art = os.path.join(BUILD, "_art")
    shutil.copy(os.path.join(art, "cursor-sheet.png"), os.path.join(SHOTS, "art-cursors.png"))
    shutil.copy(os.path.join(art, "cursor-wait-frames.png"), os.path.join(SHOTS, "art-busy-cursor-phases.png"))
    shutil.copy(os.path.join(art, "lunara-logo.svg"), os.path.join(SHOTS, "art-logo.svg"))
    phases = [Image.open(os.path.join(art, f"phase-{i}.png")).resize((220, 220), Image.LANCZOS) for i in range(7)]
    strip = Image.new("RGB", (7 * 240 + 20, 260), rgb(NIGHT["void"]))
    for i, ph in enumerate(phases):
        strip.paste(ph, (20 + i * 240, 20), ph)
    strip.save(os.path.join(SHOTS, "art-splash-phases.png"))
    buttons_strip(os.path.join(SHOTS, "art-window-buttons.png"))
    palette(os.path.join(SHOTS, "art-palette.png"))
    # pick the splash frame closest to each look: early, middle, late
    splash = sorted(glob.glob(os.path.join(SHOTS, "splash-*.png")))
    overview(os.path.join(SHOTS, "00-overview.png"), [
        [("night-2-windows.png", "Lunara Night: moon-phase window buttons, gold folders, Konsole"),
         ("day-2-windows.png", "Lunara Day: the daytime moon")],
        [("night-3-launcher.png", "App launcher with the Lunara mark"),
         ("night-4-settings.png", "System Settings, colour schemes"),
         ("sddm-login.png", "Login screen")],
        [("art-window-buttons.png", "Window buttons: rest, hover, inactive"),
         ("art-cursors.png", "Cursors")],
        [("art-splash-phases.png", "Boot splash: the moon waxes with each startup stage"),
         ("art-palette.png", "Palette")],
    ])
    open(os.path.join(SHOTS, "index.html"), "w").write(gallery([
        ("Overview", [("00-overview.png", "Everything at a glance.")]),
        ("Lunara Night", [("night-1-desktop.png", "The desktop: a procedural waxing gibbous moon with earthshine on its dark side."),
                          ("night-2-windows.png", "Dolphin and Konsole. Crescent, half and full-moon window buttons; folders follow the gold accent.")]),
        ("", [("night-3-launcher.png", "The app launcher uses the Lunara crescent."),
              ("night-4-settings.png", "System Settings with the Lunara Night colour scheme.")]),
        ("Lunara Day", [("day-1-desktop.png", "Lunar-dust greys and a daytime half moon."),
                        ("day-2-windows.png", "The same windows in Day. The close button is a deeper bronze so it stays visible on a light title bar.")]),
        ("", [("day-3-launcher.png", "Launcher, Day."), ("day-4-settings.png", "System Settings, Day.")]),
        ("Login and boot", [("sddm-login.png", "SDDM login: clock in URW Gothic, the login button is a full moon."),
                            ("art-splash-phases.png", "Splash: one phase per startup stage, new moon to full.")]),
        ("Details", [("art-window-buttons.png", "Window buttons at rest, on hover and in inactive windows (Night, then Day)."),
                     ("art-cursors.png", "47 cursor designs; all 115 cursor names are covered.")]),
        ("", [("art-busy-cursor-phases.png", "The busy cursor's 12 frames: one lunar month, every 0.8 s."),
              ("art-palette.png", "The palette, named after lunar geology.")]),
    ]))
    print("sheet ok")
