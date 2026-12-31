"""Generate Egyptian mythology-style Eye of Horus (Wedjat · 全视之眼) icon assets
for 「全视之眼 · THE ALL-SEEING EYE」 (Anubis v3.0 Dual-Engine Research Monitor).

Outputs:
- assets/all_seeing_eye_logo.svg  (Full sacred medallion SVG)
- assets/all_seeing_eye_mark.svg  (Minimal transparent-bg Wedjat mark SVG)
- assets/all_seeing_eye_logo.png  (512x512 master PNG)
- assets/all_seeing_eye_{16,32,36,48,64,128,256}.png
- assets/all_seeing_eye_logo.ico  (Native Windows 11 multi-DPI ICO: 256 PNG + <=128 BGRA DIBs)
"""

from __future__ import annotations

import io
import math
import struct
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def _cubic_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    steps: int = 80,
) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt**3) * p0[0] + 3 * (mt**2) * t * p1[0] + 3 * mt * (t**2) * p2[0] + (t**3) * p3[0]
        y = (mt**3) * p0[1] + 3 * (mt**2) * t * p1[1] + 3 * mt * (t**2) * p2[1] + (t**3) * p3[1]
        pts.append((x, y))
    return pts


def _stroke_polyline_mask(
    size: int,
    pts: list[tuple[float, float]],
    width_start: float,
    width_end: float | None = None,
    taper_mid: float | None = None,
) -> Image.Image:
    """Seam-free tapered round-cap stroke mask along `pts`."""
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    if not pts:
        return mask
    w_end = width_start if width_end is None else width_end
    n = max(1, len(pts) - 1)
    for i, (x, y) in enumerate(pts):
        t = i / n
        if taper_mid is not None:
            # Smooth bell/arch taper: width_start -> taper_mid -> w_end
            if t <= 0.5:
                k = t * 2.0
                w = width_start + (taper_mid - width_start) * math.sin(k * math.pi * 0.5)
            else:
                k = (t - 0.5) * 2.0
                w = taper_mid + (w_end - taper_mid) * (1.0 - math.cos(k * math.pi * 0.5))
        else:
            w = width_start + (w_end - width_start) * t
        rad = max(0.75, w * 0.5)
        draw.ellipse([x - rad, y - rad, x + rad, y + rad], fill=255)
    return mask


def _make_sacred_gold_texture(size: int) -> Image.Image:
    """Burnished Pharaonic Gold metallic sheen (#FFF0B8 -> #E8C35A -> #C5942B -> #8E6315)."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 255))
    px = img.load()
    inv = 1.0 / max(1, size - 1)
    stops = [
        (0.00, (255, 242, 194)),  # Pale Sun-Gold highlight
        (0.26, (242, 206, 108)),  # Luminous Royal Gold
        (0.55, (212, 165, 55)),   # Sacred Pharaonic Gold
        (0.82, (166, 118, 28)),   # Burnished Temple Bronze-Gold
        (1.00, (226, 184, 78)),   # Rim bounce gold
    ]

    def sample(t: float) -> tuple[int, int, int]:
        t = max(0.0, min(1.0, t))
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t <= t1:
                k = (t - t0) / max(1e-6, t1 - t0)
                return (
                    int(c0[0] + (c1[0] - c0[0]) * k),
                    int(c0[1] + (c1[1] - c0[1]) * k),
                    int(c0[2] + (c1[2] - c0[2]) * k),
                )
        return stops[-1][1]

    for y in range(size):
        ny = y * inv
        for x in range(size):
            nx = x * inv
            t = 0.62 * ny + 0.38 * nx
            r, g, b = sample(t)
            # Subtle specular band
            band = max(0.0, 1.0 - abs((nx * 0.55 + ny * 0.45) - 0.30) * 4.5) * 0.16
            px[x, y] = (
                int(min(255, r + 255 * band)),
                int(min(255, g + 245 * band)),
                int(min(255, b + 200 * band)),
                255,
            )
    return img


def _make_lapis_obsidian_bg(size: int) -> Image.Image:
    """Deep Egyptian Temple Obsidian + Royal Lapis Lazuli radial medallion background."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx = cy = (size - 1) * 0.5
    inv_r = 1.0 / max(1.0, size * 0.5)
    for y in range(size):
        dy = (y - cy) * inv_r
        for x in range(size):
            dx = (x - cx) * inv_r
            dist = math.sqrt(dx * dx + dy * dy)
            t = min(1.0, dist)
            # Center: deep lapis (#162854) -> mid temple indigo (#0B1226) -> rim obsidian (#05070E)
            if t < 0.55:
                k = t / 0.55
                r = int(24 + (11 - 24) * k)
                g = int(46 + (19 - 46) * k)
                b = int(96 + (42 - 96) * k)
            else:
                k = (t - 0.55) / 0.45
                r = int(11 + (5 - 11) * k)
                g = int(19 + (7 - 19) * k)
                b = int(42 + (14 - 42) * k)
            px[x, y] = (r, g, b, 255)
    return img


def _make_turquoise_iris_texture(size: int, center: tuple[float, float], radius: float) -> Image.Image:
    """Radiant Nile Turquoise & Horus Emerald-Cyan iris gradient."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx, cy = center
    inv_r = 1.0 / max(1.0, radius)
    x0 = max(0, int(cx - radius - 2))
    x1 = min(size, int(cx + radius + 3))
    y0 = max(0, int(cy - radius - 2))
    y1 = min(size, int(cy + radius + 3))
    for y in range(y0, y1):
        dy = (y - cy) * inv_r
        for x in range(x0, x1):
            dx = (x - cx) * inv_r
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.05:
                t = min(1.0, d)
                # Inner luminous cyan (#A5F3FC) -> Nile turquoise (#2DD4BF) -> deep lapis teal (#0D5E6B)
                if t < 0.55:
                    k = t / 0.55
                    r = int(165 + (45 - 165) * k)
                    g = int(243 + (212 - 243) * k)
                    b = int(252 + (191 - 252) * k)
                else:
                    k = (t - 0.55) / 0.45
                    r = int(45 + (11 - 45) * k)
                    g = int(212 + (88 - 212) * k)
                    b = int(191 + (108 - 191) * k)
                px[x, y] = (r, g, b, 255)
    return img


def render_icon(target_size: int) -> Image.Image:
    """Render an ultra-crisp Egyptian All-Seeing Eye (Wedjat) medallion icon at `target_size`."""
    scale = 8 if target_size <= 48 else (4 if target_size <= 128 else 2)
    s = target_size * scale
    cx, cy = s * 0.5, s * 0.5

    # Coordinate helper normalized to [0..100] canvas
    def P(ux: float, uy: float) -> tuple[float, float]:
        return (ux * s / 100.0, uy * s / 100.0)

    small_boost = 1.24 if target_size <= 24 else (1.12 if target_size <= 48 else 1.0)
    gold_tex = _make_sacred_gold_texture(s)
    canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))

    # 1. Outer Obsidian-Lapis Medallion Disc (94% diameter, razor-sharp anti-aliased edge)
    outer_r = s * 0.475
    disc_mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(disc_mask).ellipse([cx - outer_r, cy - outer_r, cx + outer_r, cy + outer_r], fill=255)

    bg_tex = _make_lapis_obsidian_bg(s)
    bg_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    bg_layer.paste(bg_tex, (0, 0), disc_mask)
    canvas = Image.alpha_composite(canvas, bg_layer)

    # Subtle golden solar rays radiating inside medallion (visible >= 48px)
    if target_size >= 48:
        rays = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        rdraw = ImageDraw.Draw(rays)
        eye_c = P(49.0, 46.5)
        for deg in range(0, 360, 15):
            ang = math.radians(deg)
            r0 = s * 0.16
            r1 = s * (0.43 if deg % 30 == 0 else 0.37)
            w = max(1, int(round(s * (0.0055 if deg % 30 == 0 else 0.0032))))
            alpha = 46 if deg % 30 == 0 else 24
            rdraw.line(
                [
                    (eye_c[0] + r0 * math.cos(ang), eye_c[1] + r0 * math.sin(ang)),
                    (eye_c[0] + r1 * math.cos(ang), eye_c[1] + r1 * math.sin(ang)),
                ],
                fill=(232, 195, 92, alpha),
                width=w,
            )
        rays_clipped = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        rays_clipped.paste(rays, (0, 0), disc_mask)
        canvas = Image.alpha_composite(canvas, rays_clipped)

    # 2. Concentric Sacred Gold Amulet Rim + Inner Fine Filigree Ring
    ring_w = s * 0.044 * small_boost
    outer_ring_mask = Image.new("L", (s, s), 0)
    od = ImageDraw.Draw(outer_ring_mask)
    od.ellipse([cx - outer_r, cy - outer_r, cx + outer_r, cy + outer_r], fill=255)
    inner_cut = outer_r - ring_w
    od.ellipse([cx - inner_cut, cy - inner_cut, cx + inner_cut, cy + inner_cut], fill=0)

    if target_size >= 40:
        # Thin inner sanctuary hairline ring + 4 cardinal solar studs
        f_out = outer_r - ring_w - s * 0.022
        f_in = f_out - max(1.5, s * 0.010)
        f_mask = Image.new("L", (s, s), 0)
        fd = ImageDraw.Draw(f_mask)
        fd.ellipse([cx - f_out, cy - f_out, cx + f_out, cy + f_out], fill=255)
        fd.ellipse([cx - f_in, cy - f_in, cx + f_in, cy + f_in], fill=0)
        # Cardinal diamond studs at N, S, E, W
        stud_r = s * 0.022
        for ang_deg in (0, 90, 180, 270):
            ang = math.radians(ang_deg)
            sx = cx + (f_out + s * 0.011) * math.cos(ang)
            sy = cy + (f_out + s * 0.011) * math.sin(ang)
            fd.polygon(
                [(sx, sy - stud_r), (sx + stud_r, sy), (sx, sy + stud_r), (sx - stud_r, sy)],
                fill=255,
            )
        outer_ring_mask = ImageChops.lighter(outer_ring_mask, f_mask.point(lambda a: int(a * 0.72)))

    ring_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ring_layer.paste(gold_tex, (0, 0), outer_ring_mask)
    canvas = Image.alpha_composite(canvas, ring_layer)

    # 3. Eye of Horus (Wedjat) Geometry — Bold, balanced, authentic Egyptian proportions
    # 3a. Arched Horus Eyebrow (sweeps gracefully from upper-left to upper-right)
    brow_pts = _cubic_bezier(P(17.5, 39.5), P(35.0, 20.5), P(63.0, 20.5), P(83.5, 34.5), steps=100)
    brow_mask = _stroke_polyline_mask(
        s,
        brow_pts,
        width_start=s * 0.036 * small_boost,
        width_end=s * 0.030 * small_boost,
        taper_mid=s * 0.056 * small_boost,
    )

    # 3b. Almond Eye Outline (upper lid + lower lid + sleek outer cosmetic kohl wing)
    upper_lid = _cubic_bezier(P(19.5, 48.0), P(35.5, 32.0), P(61.5, 32.0), P(77.0, 47.0), steps=90)
    lower_lid = _cubic_bezier(P(19.5, 48.0), P(36.0, 61.5), P(60.5, 61.5), P(77.0, 47.0), steps=90)
    outer_wing = _cubic_bezier(P(75.5, 47.2), P(80.5, 46.5), P(84.5, 44.5), P(87.5, 41.5), steps=40)
    inner_spur = _cubic_bezier(P(19.8, 48.0), P(17.5, 49.0), P(15.2, 50.6), P(13.5, 52.2), steps=30)

    # Sclera interior polygon (deep lapis-cyan luminescent aura behind iris)
    eye_poly = upper_lid + list(reversed(lower_lid))
    sclera_mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(sclera_mask).polygon(eye_poly, fill=255)

    # Fill sclera with crisp luminous alabaster-lapis tint so iris pops fiercely
    sclera_fill = Image.new("RGBA", (s, s), (22, 42, 74, 255))
    sclera_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sclera_layer.paste(sclera_fill, (0, 0), sclera_mask)
    canvas = Image.alpha_composite(canvas, sclera_layer)

    # Soft inner turquoise glow inside eye cavity
    iris_c = P(48.5, 47.0)
    iris_r = s * 0.122
    glow_mask = Image.new("L", (s, s), 0)
    gr = iris_r * 1.55
    ImageDraw.Draw(glow_mask).ellipse([iris_c[0] - gr, iris_c[1] - gr, iris_c[0] + gr, iris_c[1] + gr], fill=255)
    glow_mask = glow_mask.filter(ImageFilter.GaussianBlur(radius=s * 0.04))
    glow_mask = ImageChops.multiply(glow_mask, sclera_mask)
    glow_layer = Image.new("RGBA", (s, s), (45, 212, 191, 0))
    glow_layer.putalpha(glow_mask.point(lambda a: int(a * 0.45)))
    canvas = Image.alpha_composite(canvas, glow_layer)

    # 3c. Radiant Nile Turquoise Iris + Golden Iris Rim + Obsidian Pupil + Star Catchlight
    iris_mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(iris_mask).ellipse(
        [iris_c[0] - iris_r, iris_c[1] - iris_r, iris_c[0] + iris_r, iris_c[1] + iris_r], fill=255
    )
    iris_mask = ImageChops.multiply(iris_mask, sclera_mask)
    iris_tex = _make_turquoise_iris_texture(s, iris_c, iris_r)
    iris_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    iris_layer.paste(iris_tex, (0, 0), iris_mask)
    canvas = Image.alpha_composite(canvas, iris_layer)

    # Thin gold iris bezel ring
    iris_rim_mask = Image.new("L", (s, s), 0)
    ird = ImageDraw.Draw(iris_rim_mask)
    r_out = iris_r * 1.04
    r_in = iris_r * 0.86
    ird.ellipse([iris_c[0] - r_out, iris_c[1] - r_out, iris_c[0] + r_out, iris_c[1] + r_out], fill=255)
    ird.ellipse([iris_c[0] - r_in, iris_c[1] - r_in, iris_c[0] + r_in, iris_c[1] + r_in], fill=0)
    iris_rim_mask = ImageChops.multiply(iris_rim_mask, sclera_mask)
    iris_rim_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    iris_rim_layer.paste(gold_tex, (0, 0), iris_rim_mask)
    canvas = Image.alpha_composite(canvas, iris_rim_layer)

    # Obsidian Pupil + crisp 4-point specular glint
    pupil_r = iris_r * 0.48
    pupil_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(pupil_layer)
    pdraw.ellipse(
        [iris_c[0] - pupil_r, iris_c[1] - pupil_r, iris_c[0] + pupil_r, iris_c[1] + pupil_r],
        fill=(6, 9, 18, 255),
    )
    # Bright diamond catchlight upper-left of pupil
    gl_x = iris_c[0] - pupil_r * 0.52
    gl_y = iris_c[1] - pupil_r * 0.52
    gl_r = max(1.5, iris_r * 0.22)
    pdraw.ellipse([gl_x - gl_r, gl_y - gl_r, gl_x + gl_r, gl_y + gl_r], fill=(255, 250, 235, 240))
    # Tiny secondary counter-glint
    if target_size >= 40:
        g2x = iris_c[0] + pupil_r * 0.55
        g2y = iris_c[1] + pupil_r * 0.50
        g2r = max(1.0, iris_r * 0.09)
        pdraw.ellipse([g2x - g2r, g2y - g2r, g2x + g2r, g2y + g2r], fill=(165, 243, 252, 210))
    canvas = Image.alpha_composite(canvas, pupil_layer)

    # 3d. Golden Eye Lids + Outer Wing + Wedjat Falcon Cheek Drop + Wedjat Spiral Volute
    lid_w = s * 0.044 * small_boost
    eye_gold_mask = brow_mask
    eye_gold_mask = ImageChops.lighter(
        eye_gold_mask,
        _stroke_polyline_mask(s, upper_lid, width_start=lid_w * 0.72, width_end=lid_w * 0.85, taper_mid=lid_w * 1.18),
    )
    eye_gold_mask = ImageChops.lighter(
        eye_gold_mask,
        _stroke_polyline_mask(s, lower_lid, width_start=lid_w * 0.72, width_end=lid_w * 0.82, taper_mid=lid_w * 0.96),
    )
    eye_gold_mask = ImageChops.lighter(
        eye_gold_mask,
        _stroke_polyline_mask(s, outer_wing, width_start=lid_w * 0.95, width_end=lid_w * 0.36),
    )
    eye_gold_mask = ImageChops.lighter(
        eye_gold_mask,
        _stroke_polyline_mask(s, inner_spur, width_start=lid_w * 0.78, width_end=lid_w * 0.32),
    )

    # Falcon Cheek Tear Drop (vertical tapered plume below center-left of lower lid)
    drop_pts = _cubic_bezier(P(47.0, 58.0), P(46.5, 65.5), P(44.5, 73.5), P(42.5, 81.5), steps=60)
    drop_mask = _stroke_polyline_mask(
        s, drop_pts, width_start=s * 0.036 * small_boost, width_end=s * 0.064 * small_boost
    )
    eye_gold_mask = ImageChops.lighter(eye_gold_mask, drop_mask)

    # Classic Wedjat Spiral Volute (sweeps from lower lid rightward then curls elegantly down-right)
    spiral_a = _cubic_bezier(P(53.0, 57.5), P(61.5, 64.5), P(73.0, 69.5), P(72.5, 77.5), steps=70)
    spiral_b = _cubic_bezier(P(72.5, 77.5), P(72.0, 84.5), P(62.0, 85.0), P(60.5, 78.5), steps=60)
    spiral_c = _cubic_bezier(P(60.5, 78.5), P(59.8, 74.5), P(64.5, 73.0), P(66.5, 76.0), steps=40)
    spiral_pts = spiral_a + spiral_b[1:] + spiral_c[1:]
    spiral_mask = _stroke_polyline_mask(
        s, spiral_pts, width_start=s * 0.038 * small_boost, width_end=s * 0.022 * small_boost
    )
    eye_gold_mask = ImageChops.lighter(eye_gold_mask, spiral_mask)

    # Drop shadow under golden Wedjat strokes for carved temple relief depth
    sh_mask = eye_gold_mask.filter(ImageFilter.GaussianBlur(radius=s * 0.014))
    sh_layer = Image.new("RGBA", (s, s), (4, 6, 14, 0))
    sh_layer.putalpha(sh_mask.point(lambda a: int(a * 0.72)))
    sh_shifted = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sh_shifted.paste(sh_layer, (0, max(1, int(s * 0.010))))
    sh_clipped = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sh_clipped.paste(sh_shifted, (0, 0), disc_mask)
    canvas = Image.alpha_composite(canvas, sh_clipped)

    # Composite burnished gold Wedjat strokes
    wedjat_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    wedjat_layer.paste(gold_tex, (0, 0), eye_gold_mask)
    canvas = Image.alpha_composite(canvas, wedjat_layer)

    return canvas.resize((target_size, target_size), Image.Resampling.LANCZOS)


def write_svg_assets() -> None:
    """Write crisp vector SVGs for web headers, sidebar, and favicon."""
    full_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" fill="none">
  <defs>
    <radialGradient id="lapisBg" cx="50%" cy="46%" r="54%">
      <stop offset="0%" stop-color="#182E5E"/>
      <stop offset="56%" stop-color="#0B1328"/>
      <stop offset="100%" stop-color="#05070E"/>
    </radialGradient>
    <linearGradient id="sacredGold" x1="12%" y1="8%" x2="88%" y2="92%">
      <stop offset="0%" stop-color="#FFF2C2"/>
      <stop offset="30%" stop-color="#F2CE6C"/>
      <stop offset="62%" stop-color="#D4A537"/>
      <stop offset="100%" stop-color="#9A6E1C"/>
    </linearGradient>
    <radialGradient id="nileIris" cx="46%" cy="44%" r="56%">
      <stop offset="0%" stop-color="#A5F3FC"/>
      <stop offset="55%" stop-color="#2DD4BF"/>
      <stop offset="100%" stop-color="#0B586C"/>
    </radialGradient>
  </defs>
  <circle cx="50" cy="50" r="47.5" fill="url(#lapisBg)" stroke="url(#sacredGold)" stroke-width="4.2"/>
  <circle cx="50" cy="50" r="41.5" stroke="url(#sacredGold)" stroke-opacity="0.58" stroke-width="1"/>
  <g stroke="#E8C35C" stroke-opacity="0.22" stroke-width="0.7">
    <line x1="50" y1="9" x2="50" y2="21"/>
    <line x1="50" y1="79" x2="50" y2="91"/>
    <line x1="9" y1="50" x2="18" y2="50"/>
    <line x1="82" y1="50" x2="91" y2="50"/>
    <line x1="21" y1="21" x2="29" y2="29"/>
    <line x1="79" y1="21" x2="71" y2="29"/>
    <line x1="21" y1="79" x2="29" y2="71"/>
    <line x1="79" y1="79" x2="71" y2="71"/>
  </g>
  <path d="M19.5 48 C35.5 32 61.5 32 77 47 C60.5 61.5 36 61.5 19.5 48 Z" fill="#162A4A"/>
  <circle cx="48.5" cy="47" r="12.2" fill="url(#nileIris)" stroke="url(#sacredGold)" stroke-width="1.8"/>
  <circle cx="48.5" cy="47" r="5.8" fill="#060912"/>
  <circle cx="45.6" cy="44" r="2.5" fill="#FFFAEB"/>
  <circle cx="51.6" cy="49.8" r="1.1" fill="#A5F3FC"/>
  <path d="M17.5 39.5 C35 20.5 63 20.5 83.5 34.5" stroke="url(#sacredGold)" stroke-width="4.8" stroke-linecap="round"/>
  <path d="M13.5 52.2 C16 49.8 18 48.6 19.5 48 C35.5 32 61.5 32 77 47 C81 46.2 84.8 44.2 87.5 41.5" stroke="url(#sacredGold)" stroke-width="4.3" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M19.5 48 C36 61.5 60.5 61.5 77 47" stroke="url(#sacredGold)" stroke-width="3.8" stroke-linecap="round"/>
  <path d="M47 58 C46.5 65.5 44.5 73.5 42.5 81.5" stroke="url(#sacredGold)" stroke-width="4.6" stroke-linecap="round"/>
  <path d="M53 57.5 C61.5 64.5 73 69.5 72.5 77.5 C72 84.5 62 85 60.5 78.5 C59.8 74.5 64.5 73 66.5 76" stroke="url(#sacredGold)" stroke-width="3.4" stroke-linecap="round"/>
</svg>
"""
    mark_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" fill="none">
  <defs>
    <linearGradient id="goldMark" x1="12%" y1="10%" x2="88%" y2="90%">
      <stop offset="0%" stop-color="#FFF2C2"/>
      <stop offset="40%" stop-color="#EBC45B"/>
      <stop offset="100%" stop-color="#B08124"/>
    </linearGradient>
    <radialGradient id="irisMark" cx="46%" cy="44%" r="56%">
      <stop offset="0%" stop-color="#A5F3FC"/>
      <stop offset="60%" stop-color="#2DD4BF"/>
      <stop offset="100%" stop-color="#0D5E6B"/>
    </radialGradient>
  </defs>
  <path d="M19.5 48 C35.5 32 61.5 32 77 47 C60.5 61.5 36 61.5 19.5 48 Z" fill="#10213D" fill-opacity="0.88"/>
  <circle cx="48.5" cy="47" r="12.2" fill="url(#irisMark)" stroke="url(#goldMark)" stroke-width="1.8"/>
  <circle cx="48.5" cy="47" r="5.8" fill="#060912"/>
  <circle cx="45.6" cy="44" r="2.5" fill="#FFFAEB"/>
  <path d="M16 39 C34 19.5 63 19.5 85 34" stroke="url(#goldMark)" stroke-width="5.2" stroke-linecap="round"/>
  <path d="M12.5 52.5 C15.5 49.8 18 48.6 19.5 48 C35.5 32 61.5 32 77 47 C81.5 46.2 85.5 44 88.5 41" stroke="url(#goldMark)" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M19.5 48 C36 61.5 60.5 61.5 77 47" stroke="url(#goldMark)" stroke-width="4.0" stroke-linecap="round"/>
  <path d="M47 58 C46.5 66 44.5 74 42.5 82.5" stroke="url(#goldMark)" stroke-width="5.0" stroke-linecap="round"/>
  <path d="M53 57.5 C62 64.5 73.5 69.5 73 78 C72.4 85.2 61.8 85.8 60.2 79 C59.4 74.8 64.5 73 66.8 76.2" stroke="url(#goldMark)" stroke-width="3.7" stroke-linecap="round"/>
</svg>
"""
    (ASSETS_DIR / "all_seeing_eye_logo.svg").write_text(full_svg, encoding="utf-8")
    (ASSETS_DIR / "all_seeing_eye_mark.svg").write_text(mark_svg, encoding="utf-8")


def _encode_bmp_dib_frame(im: Image.Image) -> bytes:
    rgba = im.convert("RGBA")
    w, h = rgba.size
    header = struct.pack(
        "<IIIHHIIIIII",
        40, w, h * 2, 1, 32, 0, w * h * 4, 0, 0, 0, 0,
    )
    px = rgba.load()
    xor_buf = bytearray()
    for y in range(h - 1, -1, -1):
        for x in range(w):
            r, g, b, a = px[x, y]
            xor_buf.extend((b, g, r, a))
    and_row_bytes = ((w + 31) // 32) * 4
    and_buf = bytearray()
    for y in range(h - 1, -1, -1):
        row = bytearray(and_row_bytes)
        for x in range(w):
            if px[x, y][3] == 0:
                row[x >> 3] |= 0x80 >> (x & 7)
        and_buf.extend(row)
    return header + bytes(xor_buf) + bytes(and_buf)


def _encode_png_frame(im: Image.Image) -> bytes:
    buf = io.BytesIO()
    im.convert("RGBA").save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def write_native_windows_ico(ico_path: Path, frames_by_size: list[tuple[int, Image.Image]]) -> None:
    ordered = sorted(frames_by_size, key=lambda kv: kv[0], reverse=True)
    encoded = [
        (sz, _encode_png_frame(im) if sz >= 256 else _encode_bmp_dib_frame(im))
        for sz, im in ordered
    ]
    count = len(encoded)
    offset = 6 + count * 16
    out = bytearray(struct.pack("<HHH", 0, 1, count))
    body = bytearray()
    for sz, payload in encoded:
        w_byte = 0 if sz >= 256 else sz
        h_byte = 0 if sz >= 256 else sz
        out.extend(struct.pack("<BBBBHHII", w_byte, h_byte, 0, 0, 1, 32, len(payload), offset))
        body.extend(payload)
        offset += len(payload)
    ico_path.write_bytes(bytes(out) + bytes(body))


def main() -> None:
    write_svg_assets()

    master = render_icon(512)
    master.save(ASSETS_DIR / "all_seeing_eye_logo.png", format="PNG", optimize=True)

    png_sizes = [16, 32, 36, 48, 64, 128, 256]
    ico_sizes = [16, 20, 24, 32, 36, 40, 48, 64, 96, 128, 256]
    rendered: dict[int, Image.Image] = {}
    for sz in ico_sizes:
        im = render_icon(sz)
        rendered[sz] = im
        if sz in png_sizes:
            im.save(ASSETS_DIR / f"all_seeing_eye_{sz}.png", format="PNG", optimize=True)

    write_native_windows_ico(
        ASSETS_DIR / "all_seeing_eye_logo.ico",
        [(sz, rendered[sz]) for sz in ico_sizes],
    )
    print(f"Generated All-Seeing Eye assets in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
