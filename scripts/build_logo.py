"""Generate the GC-ARIS collaboration logo: exact GPT 6-petal rosette colored in Gemini gradient.

Outputs:
- assets/gcaris_logo.svg       (iOS 12 squircle app icon SVG)
- assets/gcaris_logo_mark.svg  (transparent emblem SVG for favicon / inline header)
- assets/gcaris_logo.png       (512x512 crisp RGBA PNG rasterized from exact SVG path)
- assets/gcaris_logo.ico       (multi-size Windows icon for Start Menu shortcut)
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

# Exact GPT / OpenAI 6-fold interlocking blossom SVG path (viewBox 0 0 24 24)
GPT_BLOSSOM_PATH_24 = (
    "M22.2819 9.8211a5.9847 5.9847 0 0 0-.5157-4.9108 6.0462 6.0462 0 0 0-6.5098-2.9A6.0651 "
    "6.0651 0 0 0 4.9807 4.1818a5.9847 5.9847 0 0 0-3.9977 2.9 6.0462 6.0462 0 0 0 .7427 "
    "7.0966 5.98 5.98 0 0 0 .511 4.9107 6.051 6.051 0 0 0 6.5146 2.9001A5.9847 5.9847 0 0 0 "
    "13.2599 24a6.0557 6.0557 0 0 0 5.7718-4.2058 5.9894 5.9894 0 0 0 3.9977-2.9001 6.0557 "
    "6.0557 0 0 0-.7475-7.0729zm-9.022 12.6081a4.4755 4.4755 0 0 1-2.8764-1.0408l.1419-.0804 "
    "4.7783-2.7582a.7948.7948 0 0 0 .3927-.6813v-6.7369l2.02 1.1686a.071.071 0 0 1 .038.052v"
    "5.5826a4.504 4.504 0 0 1-4.4945 4.4944zm-9.6607-4.1254a4.4708 4.4708 0 0 1-.5346-3.0137l"
    ".142.0852 4.783 2.7582a.7712.7712 0 0 0 .7806 0l5.8428-3.3685v2.3324a.0804.0804 0 0 "
    "1-.0332.0615L9.74 19.9502a4.4992 4.4992 0 0 1-6.1408-1.6464zM2.3408 7.8956a4.485 4.485 "
    "0 0 1 2.3655-1.9728V11.6a.7664.7664 0 0 0 .3879.6765l5.8144 3.3543-2.0201 1.1685a.0757"
    ".0757 0 0 1-.071 0l-4.8303-2.7865A4.504 4.504 0 0 1 2.3408 7.872zm16.5963 3.8558L13.1038 "
    "8.364 15.1192 7.2a.0757.0757 0 0 1 .071 0l4.8303 2.7913a4.4944 4.4944 0 0 1-.6765 "
    "8.1042v-5.6772a.79.79 0 0 0-.407-.667zm2.0107-3.0231l-.142-.0852-4.7735-2.7818a.7759"
    ".7759 0 0 0-.7854 0L9.409 9.2297V6.8974a.0662.0662 0 0 1 .0284-.0615l4.8303-2.7866a4.4992"
    " 4.4992 0 0 1 6.6802 4.66zM8.3065 12.863l-2.02-1.1638a.0804.0804 0 0 1-.038-.0567V6.0742"
    "a4.4992 4.4992 0 0 1 7.3757-3.4537l-.142.0805L8.704 5.459a.7948.7948 0 0 0-.3927.6813zm"
    "1.0976-2.3654l2.602-1.4998 2.6069 1.4998v2.9994l-2.5974 1.4997-2.6067-1.4997Z"
)

# Subtle 4-point Gemini sparkle nested cleanly in the central hexagon
GEMINI_SPARK_PATH_24 = (
    "M12 9.65 C12.22 11.0 13.0 11.78 14.35 12 C13.0 12.22 12.22 13.0 12 14.35 "
    "C11.78 13.0 11.0 12.22 9.65 12 C11.0 11.78 11.78 11.0 12 9.65 Z"
)

SVG_APP_ICON = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="120" height="120">
  <defs>
    <linearGradient id="iosBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="100%" stop-color="#F2F4FA"/>
    </linearGradient>
    <linearGradient id="geminiGrad" x1="8%" y1="8%" x2="92%" y2="92%">
      <stop offset="0%" stop-color="#1A73E8"/>
      <stop offset="34%" stop-color="#4285F4"/>
      <stop offset="68%" stop-color="#9B72CB"/>
      <stop offset="100%" stop-color="#D96570"/>
    </linearGradient>
  </defs>
  <rect x="4" y="4" width="112" height="112" rx="26" ry="26" fill="url(#iosBg)" stroke="#D9DFEE" stroke-width="2"/>
  <g transform="translate(18, 18) scale(3.5)">
    <path d="{GPT_BLOSSOM_PATH_24}" fill="url(#geminiGrad)"/>
    <path d="{GEMINI_SPARK_PATH_24}" fill="url(#geminiGrad)"/>
  </g>
</svg>
"""

SVG_MARK = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="64" height="64">
  <defs>
    <linearGradient id="g" x1="6%" y1="6%" x2="94%" y2="94%">
      <stop offset="0%" stop-color="#1A73E8"/>
      <stop offset="34%" stop-color="#4285F4"/>
      <stop offset="68%" stop-color="#9B72CB"/>
      <stop offset="100%" stop-color="#D96570"/>
    </linearGradient>
  </defs>
  <path d="{GPT_BLOSSOM_PATH_24}" fill="url(#g)"/>
  <path d="{GEMINI_SPARK_PATH_24}" fill="url(#g)"/>
</svg>
"""


def _svg_arc_points(
    x1: float, y1: float, rx: float, ry: float, phi_deg: float, large_arc: int, sweep: int, x2: float, y2: float, steps: int = 36
) -> list[tuple[float, float]]:
    """SVG F.6.5 endpoint-to-center elliptical arc conversion."""
    if rx == 0 or ry == 0 or (abs(x1 - x2) < 1e-9 and abs(y1 - y2) < 1e-9):
        return [(x2, y2)]
    rx, ry = abs(rx), abs(ry)
    phi = math.radians(phi_deg % 360.0)
    cos_p, sin_p = math.cos(phi), math.sin(phi)
    dx2, dy2 = (x1 - x2) / 2.0, (y1 - y2) / 2.0
    x1p = cos_p * dx2 + sin_p * dy2
    y1p = -sin_p * dx2 + cos_p * dy2

    lam = (x1p * x1p) / (rx * rx) + (y1p * y1p) / (ry * ry)
    if lam > 1.0:
        s = math.sqrt(lam)
        rx *= s
        ry *= s

    num = max(0.0, rx * rx * ry * ry - rx * rx * y1p * y1p - ry * ry * x1p * x1p)
    den = rx * rx * y1p * y1p + ry * ry * x1p * x1p
    coef = math.sqrt(num / den) if den > 1e-12 else 0.0
    if large_arc == sweep:
        coef = -coef
    cxp = coef * (rx * y1p / ry)
    cyp = coef * (-ry * x1p / rx)

    cx = cos_p * cxp - sin_p * cyp + (x1 + x2) / 2.0
    cy = sin_p * cxp + cos_p * cyp + (y1 + y2) / 2.0

    def vec_angle(ux: float, uy: float, vx: float, vy: float) -> float:
        dot = ux * vx + uy * vy
        mag = math.hypot(ux, uy) * math.hypot(vx, vy)
        c = max(-1.0, min(1.0, dot / max(1e-12, mag)))
        ang = math.acos(c)
        return -ang if (ux * vy - uy * vx) < 0 else ang

    vx1, vy1 = (x1p - cxp) / rx, (y1p - cyp) / ry
    vx2, vy2 = (-x1p - cxp) / rx, (-y1p - cyp) / ry
    theta1 = vec_angle(1.0, 0.0, vx1, vy1)
    dtheta = vec_angle(vx1, vy1, vx2, vy2)
    if sweep == 0 and dtheta > 0:
        dtheta -= 2.0 * math.pi
    elif sweep == 1 and dtheta < 0:
        dtheta += 2.0 * math.pi

    pts: list[tuple[float, float]] = []
    for i in range(1, steps + 1):
        t = theta1 + dtheta * (i / steps)
        ct, st = math.cos(t), math.sin(t)
        px = cos_p * rx * ct - sin_p * ry * st + cx
        py = sin_p * rx * ct + cos_p * ry * st + cy
        pts.append((px, py))
    return pts


def _parse_svg_subpaths(d: str) -> list[list[tuple[float, float]]]:
    """Parse M/m/L/l/H/h/V/v/A/a/Z/z SVG path into closed polygon subpaths."""
    token_re = re.compile(r"[MmLlHhVvAaZz]|[-+]?(?:\d+\.\d+|\.\d+|\d+)(?:[eE][-+]?\d+)?")
    tokens = token_re.findall(d)
    subpaths: list[list[tuple[float, float]]] = []
    cur: list[tuple[float, float]] = []
    x = y = sx = sy = 0.0
    i = 0
    cmd = ""
    while i < len(tokens):
        tok = tokens[i]
        if tok.isalpha():
            cmd = tok
            i += 1
            if cmd in ("Z", "z"):
                if cur:
                    subpaths.append(cur)
                    cur = []
                x, y = sx, sy
                continue
        if cmd in ("M", "m"):
            nx, ny = float(tokens[i]), float(tokens[i + 1])
            i += 2
            if cmd == "m":
                nx += x
                ny += y
            if cur:
                subpaths.append(cur)
            x, y = nx, ny
            sx, sy = x, y
            cur = [(x, y)]
            cmd = "L" if cmd == "M" else "l"
        elif cmd in ("L", "l"):
            nx, ny = float(tokens[i]), float(tokens[i + 1])
            i += 2
            if cmd == "l":
                nx += x
                ny += y
            x, y = nx, ny
            cur.append((x, y))
        elif cmd in ("H", "h"):
            nx = float(tokens[i])
            i += 1
            x = x + nx if cmd == "h" else nx
            cur.append((x, y))
        elif cmd in ("V", "v"):
            ny = float(tokens[i])
            i += 1
            y = y + ny if cmd == "v" else ny
            cur.append((x, y))
        elif cmd in ("A", "a"):
            rx, ry = float(tokens[i]), float(tokens[i + 1])
            rot = float(tokens[i + 2])
            large_arc, sweep = int(float(tokens[i + 3])), int(float(tokens[i + 4]))
            nx, ny = float(tokens[i + 5]), float(tokens[i + 6])
            i += 7
            if cmd == "a":
                nx += x
                ny += y
            pts = _svg_arc_points(x, y, rx, ry, rot, large_arc, sweep, nx, ny)
            cur.extend(pts)
            x, y = nx, ny
        else:
            i += 1
    if cur:
        subpaths.append(cur)
    return subpaths


def _gemini_color(t: float) -> tuple[int, int, int]:
    stops = [
        (0.00, (26, 115, 232)),
        (0.34, (66, 133, 244)),
        (0.68, (155, 114, 203)),
        (1.00, (217, 101, 112)),
    ]
    t = max(0.0, min(1.0, t))
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t <= t1:
            f = (t - t0) / max(1e-6, (t1 - t0))
            return (
                int(round(c0[0] + (c1[0] - c0[0]) * f)),
                int(round(c0[1] + (c1[1] - c0[1]) * f)),
                int(round(c0[2] + (c1[2] - c0[2]) * f)),
            )
    return stops[-1][1]


def _cubic_bezier(p0, p1, p2, p3, steps=20):
    pts = []
    for i in range(1, steps + 1):
        t = i / steps
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def render_raster_icon(out_png: Path, out_ico: Path) -> None:
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # 1. Crisp iOS 12 squircle white card
    bg_mask = Image.new("L", (S, S), 0)
    bg_draw = ImageDraw.Draw(bg_mask)
    pad = int(S * 0.04)
    rad = int(S * 0.225)
    bg_draw.rounded_rectangle((pad, pad, S - pad, S - pad), radius=rad, fill=255)

    bg_grad = Image.new("RGBA", (S, S), (255, 255, 255, 255))
    bpx = bg_grad.load()
    for y in range(S):
        for x in range(S):
            f = (x + y) / (2.0 * S)
            bpx[x, y] = (int(255 - 10 * f), int(255 - 8 * f), int(255 - 2 * f), 255)
    img.paste(bg_grad, (0, 0), bg_mask)

    border_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(border_layer).rounded_rectangle(
        (pad, pad, S - pad, S - pad), radius=rad, outline=(212, 220, 238, 255), width=10
    )
    img = Image.alpha_composite(img, border_layer)

    # 2. Exact even-odd rasterization of GPT_BLOSSOM_PATH_24
    scale = (S * 0.72) / 24.0
    offset = (S - 24.0 * scale) / 2.0
    subpaths = _parse_svg_subpaths(GPT_BLOSSOM_PATH_24)

    mask = Image.new("L", (S, S), 0)
    for sp in subpaths:
        poly = [(offset + px * scale, offset + py * scale) for px, py in sp]
        if len(poly) < 3:
            continue
        layer = Image.new("L", (S, S), 0)
        ImageDraw.Draw(layer).polygon(poly, fill=255)
        # XOR implements exact SVG even-odd winding rule (outer blossom minus 7 interior cutouts!)
        mask = ImageChops.difference(mask, layer)

    # 3. Add curved 4-point Gemini star in center hexagon
    spark_pts = [(12.0, 9.65)]
    spark_pts += _cubic_bezier((12.0, 9.65), (12.22, 11.0), (13.0, 11.78), (14.35, 12.0))
    spark_pts += _cubic_bezier((14.35, 12.0), (13.0, 12.22), (12.22, 13.0), (12.0, 14.35))
    spark_pts += _cubic_bezier((12.0, 14.35), (11.78, 13.0), (11.0, 12.22), (9.65, 12.0))
    spark_pts += _cubic_bezier((9.65, 12.0), (11.0, 11.78), (11.78, 11.0), (12.0, 9.65))
    spark_poly = [(offset + px * scale, offset + py * scale) for px, py in spark_pts]
    ImageDraw.Draw(mask).polygon(spark_poly, fill=255)

    # 4. Paint Gemini 4-stop gradient across emblem mask
    grad = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gpx = grad.load()
    margin = S * 0.14
    span = S - 2 * margin
    for y in range(S):
        for x in range(S):
            t = ((x - margin) + (y - margin)) / (2.0 * span)
            r, g, b = _gemini_color(t)
            gpx[x, y] = (r, g, b, 255)

    emblem = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    emblem.paste(grad, (0, 0), mask)
    img = Image.alpha_composite(img, emblem)

    img_512 = img.resize((512, 512), Image.Resampling.LANCZOS)
    img_512.save(out_png, format="PNG")
    img_512.save(
        out_ico,
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )


def main() -> None:
    (ASSETS / "gcaris_logo.svg").write_text(SVG_APP_ICON, encoding="utf-8")
    (ASSETS / "gcaris_logo_mark.svg").write_text(SVG_MARK, encoding="utf-8")
    render_raster_icon(ASSETS / "gcaris_logo.png", ASSETS / "gcaris_logo.ico")
    print("EXACT_LOGO_GENERATED_OK")


if __name__ == "__main__":
    main()
