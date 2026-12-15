"""Procedural moon renderer + Lunara wallpapers (Night = dark variant, Day = light variant).

The moon surface is built in map space (longitude/latitude of the visible hemisphere),
so craters foreshorten naturally toward the limb. Relief comes from a crater height
field whose gradient perturbs the sphere normal; light uses a Lommel-Seeliger/Lambert
blend, which keeps the full moon flat-bright like the real one and gives the
terminator its crater shadows.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "..", "build")
T = 2048  # map texture size


def fbm(rng, size, octaves, base=4, gain=0.55):
    acc = np.zeros((size, size), np.float32)
    amp, n, total = 1.0, base, 0.0
    for _ in range(octaves):
        small = Image.fromarray(rng.random((n, n)).astype(np.float32), "F")
        acc += amp * np.asarray(small.resize((size, size), Image.BICUBIC), np.float32)
        total += amp
        amp *= gain
        n *= 2
    return acc / total


def surface(seed=7):
    """Return (albedo, height) maps of size T x T in map space."""
    rng = np.random.default_rng(seed)
    low = fbm(rng, T, 4, base=3, gain=0.5)
    low = (low - low.min()) / (low.max() - low.min())
    # maria: a chain of flooded impact basins with ragged, noise-warped shores
    yy, xx = np.mgrid[0:T, 0:T].astype(np.float32) / T
    warp = (fbm(rng, T, 6, base=10, gain=0.6) - 0.5) * 1.6 + (fbm(rng, T, 3, base=4) - 0.5)
    basins = [(0.40, 0.36, 0.15), (0.56, 0.42, 0.09), (0.66, 0.50, 0.08), (0.78, 0.40, 0.055),
              (0.33, 0.58, 0.12), (0.52, 0.62, 0.07), (0.45, 0.80, 0.05), (0.27, 0.40, 0.06)]
    maria = np.zeros((T, T), np.float32)
    for bx, by, br in basins:
        d = np.sqrt((xx - bx) ** 2 + (yy - by) ** 2) / br + warp * 1.25
        maria = np.maximum(maria, np.clip((1.0 - d) / 0.18, 0, 1))
    maria = ndimage.gaussian_filter(maria * (0.6 + 0.7 * low), 7).clip(0, 1)
    del yy, xx
    fine = fbm(rng, T, 6, base=24, gain=0.6) - 0.5
    albedo = 0.80 - 0.30 * maria + 0.09 * fine + 0.08 * (low - 0.5)
    height = np.zeros((T, T), np.float32)
    ray = np.zeros((T, T), np.float32)
    # crater population: power-law radii
    n = 2600
    radii = (3.0 * (1 - rng.random(n)) ** (-1 / 1.45)).clip(2.5, 150)
    xs, ys = rng.random(n) * T, rng.random(n) * T
    order = np.argsort(-radii)          # big first, small craters overprint them
    for k in order:
        r, cx, cy = radii[k], xs[k], ys[k]
        R = int(r * 2.6) + 2
        x0, x1 = int(max(cx - R, 0)), int(min(cx + R, T))
        y0, y1 = int(max(cy - R, 0)), int(min(cy + R, T))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        rho = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        depth = 0.22 * r
        bowl = np.where(rho < 1, -depth * (1 - rho ** 2), 0)
        rim = 0.09 * r * np.exp(-((rho - 1.0) / 0.18) ** 2)
        ejecta = np.where(rho > 1, 0.03 * r * rho ** -3, 0)
        if r > 40:  # flat floor + central peak on big craters
            bowl = np.where(rho < 0.55, -depth * 0.70, bowl)
            bowl += 0.10 * r * np.exp(-(rho / 0.12) ** 2)
        height[y0:y1, x0:x1] += bowl + rim + ejecta
        if r > 50 and rng.random() < 0.85:  # big craters in maria get dark lava floors
            floor = np.clip(1 - rho / 0.9, 0, 1)
            albedo[y0:y1, x0:x1] -= 0.10 * floor * maria[y0:y1, x0:x1]
        if maria[int(min(cy, T - 1)), int(min(cx, T - 1))] > 0.5 and r < 30 and rng.random() < 0.6:
            continue  # maria are younger: fewer small craters
        if 9 < r < 26 and rng.random() < 0.05:  # young crater: long thin irregular rays
            RR = int(r * 9)
            ax0, ax1 = int(max(cx - RR, 0)), int(min(cx + RR, T))
            ay0, ay1 = int(max(cy - RR, 0)), int(min(cy + RR, T))
            ry, rx = np.mgrid[ay0:ay1, ax0:ax1].astype(np.float32)
            rr = np.sqrt((rx - cx) ** 2 + (ry - cy) ** 2) / r
            ang = np.arctan2(ry - cy, rx - cx)
            acc = np.exp(-((rr - 1.1) / 0.6) ** 2) * 0.35          # bright ejecta blanket
            for _ in range(rng.integers(9, 17)):
                a0 = rng.random() * 2 * np.pi
                da = np.angle(np.exp(1j * (ang - a0)))
                w = 0.06 + 0.10 * rng.random()
                length = 3 + 5 * rng.random()
                acc += np.exp(-(da * rr / (w * 2.5)) ** 2) * np.exp(-rr / length) * (rr > 1) * (0.3 + 0.5 * rng.random())
            ray[ay0:ay1, ax0:ax1] += acc
    ray = ndimage.gaussian_filter(ray, 1.5)
    albedo = np.clip(albedo + 0.13 * ray, 0.05, 1.0)
    height += 2.0 * fine
    return albedo.astype(np.float32), height.astype(np.float32)


_SURF = {}


def render_moon(D, phase_deg, waxing=True, earthshine=0.035, seed=7, tilt=0.12):
    """Render a moon of diameter D px. phase_deg: 0 = full, 90 = half, 180 = new.
    Returns float32 RGBA (premultiplied), values 0..1."""
    if seed not in _SURF:
        _SURF[seed] = surface(seed)
    albedo, height = _SURF[seed]
    gy, gx = np.gradient(ndimage.gaussian_filter(height, 0.8))
    ss = 2
    N = D * ss
    c = (np.arange(N, dtype=np.float32) + 0.5) / N * 2 - 1
    X, Y = np.meshgrid(c, -c)                       # Y up
    r2 = X * X + Y * Y
    inside = r2 < 1
    Z = np.sqrt(np.clip(1 - r2, 0, 1))
    lon = np.arctan2(X, Z)
    lat = np.arcsin(np.clip(Y, -1, 1))
    tx = (lon / math.pi + 0.5) * (T - 1)
    ty = (0.5 - lat / math.pi) * (T - 1)
    coords = np.array([ty.ravel(), tx.ravel()])
    alb = ndimage.map_coordinates(albedo, coords, order=1).reshape(N, N)
    dhx = ndimage.map_coordinates(gx, coords, order=1).reshape(N, N)
    dhy = ndimage.map_coordinates(gy, coords, order=1).reshape(N, N)
    # tangent frame
    slon, clon = np.sin(lon), np.cos(lon)
    slat, clat = np.sin(lat), np.cos(lat)
    k = 0.075
    # map +x = +lon, map +y = -lat
    nx = X - k * (dhx * clon + (-dhy) * (-slat * slon))
    ny = Y - k * ((-dhy) * clat)
    nz = Z - k * (dhx * (-slon) + (-dhy) * (-slat * clon))
    nl = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx, ny, nz = nx / nl, ny / nl, nz / nl
    a = math.radians(phase_deg)
    L = np.array([math.sin(a) * (1 if waxing else -1), tilt, math.cos(a)], np.float32)
    L /= np.linalg.norm(L)
    mu0_s = np.clip(X * L[0] + Y * L[1] + Z * L[2], 0, 1)          # smooth sphere
    mu0 = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)          # with relief
    mu = np.clip(Z, 0.02, 1)
    ls = 2 * mu0_s / (mu0_s + mu)
    lam = mu0
    soft = np.clip((X * L[0] + Y * L[1] + Z * L[2] + 0.015) / 0.06, 0, 1)
    ls_relief = 2 * mu0 / (mu0 + mu)
    I = alb * (0.78 * np.minimum(ls_relief, 1.45) + 0.22 * 1.2 * lam) * soft
    I = I * 0.90
    es = earthshine * alb * (0.4 + 0.6 * Z)
    lit = np.stack([I * 1.00, I * 0.975, I * 0.93], -1)
    dark = np.stack([es * 0.62, es * 0.72, es * 0.95], -1)
    rgb = np.clip(lit + dark, 0, 1)
    alpha = inside.astype(np.float32)
    rgba = np.concatenate([rgb * alpha[..., None], alpha[..., None]], -1)
    img = rgba.reshape(D, ss, D, ss, 4).mean(axis=(1, 3))       # supersample down
    return img.astype(np.float32)


def to_image(prem):
    a = prem[..., 3:4]
    rgb = np.where(a > 1e-4, prem[..., :3] / np.maximum(a, 1e-4), 0)
    out = np.concatenate([rgb, a], -1)
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def hexf(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def stars(W, H, seed, count, avoid=None):
    rng = np.random.default_rng(seed)
    img = np.zeros((H, W, 3), np.float32)
    n = int(count * W * H / (3840 * 2160))
    xs, ys = rng.random(n) * W, rng.random(n) * H
    mag = rng.pareto(2.2, n) * 0.18 + 0.05
    temp = rng.random(n)
    s = W / 3840
    for x, y, m, t in zip(xs, ys, mag, temp):
        sig = (0.55 + min(m, 2.0) * 0.45) * max(s, 0.5) * 1.4
        R = int(math.ceil(sig * 3))
        x0, y0 = int(x) - R, int(y) - R
        if x0 < 0 or y0 < 0 or x0 + 2 * R + 1 >= W or y0 + 2 * R + 1 >= H:
            continue
        yy, xx = np.mgrid[y0:y0 + 2 * R + 1, x0:x0 + 2 * R + 1]
        g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sig * sig)) * min(m, 1.4)
        col = np.array([0.80 + 0.2 * t, 0.86, 1.0 - 0.18 * t], np.float32)
        img[y0:y0 + 2 * R + 1, x0:x0 + 2 * R + 1] += g[..., None] * col
    if avoid is not None:
        cx, cy, rr = avoid
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / rr
        img *= np.clip((d - 1.1) / 1.2, 0, 1)[..., None]
    return img


def grain(img, rng, amt=1.1 / 255):
    return img + rng.normal(0, amt, img.shape).astype(np.float32)


def composite(sky, moon_prem, cx, cy, mode="over"):
    h, w = moon_prem.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    H, W = sky.shape[:2]
    sx0, sy0 = max(x0, 0), max(y0, 0)
    sx1, sy1 = min(x0 + w, W), min(y0 + h, H)
    m = moon_prem[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0]
    reg = sky[sy0:sy1, sx0:sx1]
    if mode == "over":
        reg[:] = m[..., :3] + reg * (1 - m[..., 3:4])
    else:  # daytime: the lit surface adds light to the sky, the dark side is invisible
        reg[:] = reg + m[..., :3] * (1 - reg) * 1.15
    return sky


def glow(W, H, cx, cy, R, color, strength, spread):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    g = np.exp(-np.clip(d - R, 0, None) / (spread * R)) * strength
    return g[..., None] * color


def night(W, H, moon_cache):
    rng = np.random.default_rng(11)
    landscape = W >= H
    D = int(0.46 * H) if landscape else int(0.62 * W)
    cx = W * (0.705 if landscape else 0.5)
    cy = H * (0.42 if landscape else 0.30)
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top, bot = hexf("#090C13"), hexf("#1A1F2C")
    sky = np.broadcast_to(top + (bot - top) * t ** 1.3, (H, W, 3)).copy()
    sky += glow(W, H, cx, cy, D / 2, hexf("#8FB3E8"), 0.050, 1.6)     # earthshine-blue air
    sky += glow(W, H, cx, cy, D / 2, hexf("#E6C06E"), 0.085, 0.22)    # harvest halo
    sky += stars(W, H, 3, 1100, avoid=(cx, cy, D / 2))
    moon = moon_cache(D)
    sky = composite(sky, moon, cx, cy)
    # faint low haze bank
    haze = fbm(np.random.default_rng(5), 512, 5, base=3)
    haze = np.asarray(Image.fromarray(haze, "F").resize((W, H), Image.BICUBIC))
    sky += (np.clip(haze - 0.45, 0, 1) * (t[..., 0] ** 3) * 0.12)[..., None] * hexf("#8FB3E8")
    return grain(sky, rng)


def day(W, H, moon_cache):
    rng = np.random.default_rng(12)
    landscape = W >= H
    D = int(0.34 * H) if landscape else int(0.46 * W)
    cx = W * (0.74 if landscape else 0.5)
    cy = H * (0.30 if landscape else 0.24)
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top, bot = hexf("#8FA6C4"), hexf("#E4E8EF")
    sky = np.broadcast_to(top + (bot - top) * t ** 0.9, (H, W, 3)).copy()
    sky += glow(W, H, cx, cy, D / 2, hexf("#FFFFFF"), 0.06, 0.7)
    # thin cirrus: noise stretched 6x horizontally, thresholded into wisps
    n = fbm(np.random.default_rng(21), 512, 6, base=14, gain=0.62)
    small = np.asarray(Image.fromarray(n).resize((96, 384), Image.BICUBIC))
    cir = np.asarray(Image.fromarray(small).resize((W, H), Image.BICUBIC))
    band = np.exp(-((t[..., 0] - 0.62) / 0.22) ** 2)
    sky += (0.07 * band)[..., None] * hexf("#FFFFFF")  # soft horizon haze, no clouds
    moon = moon_cache(D)
    sky = composite(sky, moon * 1.0, cx, cy, mode="add")
    return grain(sky, rng, 0.9 / 255)


def save(arr, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(path, optimize=True)


def wallpapers(sizes):
    night_moons, day_moons = {}, {}
    def nm(D):
        if D not in night_moons:
            night_moons[D] = render_moon(D, 48, waxing=True, earthshine=0.045)
        return night_moons[D]
    def dm(D):
        if D not in day_moons:
            day_moons[D] = render_moon(D, 92, waxing=True, earthshine=0.0, tilt=0.25)
        return day_moons[D]
    base = os.path.join(BUILD, "wallpapers", "Lunara", "contents")
    for W, H in sizes:
        save(night(W, H, nm), os.path.join(base, "images_dark", f"{W}x{H}.png"))
        save(day(W, H, dm), os.path.join(base, "images", f"{W}x{H}.png"))
        print("wallpaper", W, H, flush=True)
        night_moons.clear(); day_moons.clear()
    # screenshot used by the wallpaper picker
    Image.open(os.path.join(base, "images_dark", "1920x1080.png")).resize((400, 225), Image.LANCZOS).save(
        os.path.join(base, "screenshot.png"))


def phases(D=512):
    """Splash/logo art: new moon -> full moon in 7 steps."""
    out = os.path.join(BUILD, "_art")
    os.makedirs(out, exist_ok=True)
    for i, ph in enumerate([178, 150, 122, 92, 62, 32, 0]):
        img = render_moon(D, ph, waxing=True, earthshine=0.09, tilt=0.05)
        to_image(img).save(os.path.join(out, f"phase-{i}.png"))
    print("phases ok")


if __name__ == "__main__":
    what = sys.argv[1:] or ["phases", "wallpapers"]
    if "phases" in what:
        phases()
    if "wallpapers" in what:
        wallpapers([(1920, 1080), (3840, 2160), (2560, 1440), (1366, 768), (1280, 1024), (1080, 1920)])
    if "preview" in what:  # quick look at 1920x1080 only
        wallpapers([(1920, 1080)])
