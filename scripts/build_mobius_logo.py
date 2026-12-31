"""Generate an Antigravity-grade, transparent-background, full-bleed Bel'Veth Void-palette
Infinity (∞) icon for 「虚空监视者 · VOID WATCHER」.

Matches Antigravity.exe's exact taskbar clarity architecture:
1. 100% transparent background (NO dark box / NO squircle frame eating taskbar pixels,
   NO fuzzy outer glow haze muddying edges).
2. Full-bleed symmetric geometric ∞ filling ~95% width with crisp, mathematically tangent-
   continuous circular loops + 45° diagonal crossover + subtle sculpted 3D weave shadow.
3. Exact native Windows 11 multi-DPI ICO binary packer:
   - 256×256 32bpp PNG
   - 128, 96, 64, 48, 40, 36 (150% DPI taskbar exact!), 32, 24, 20, 16 ALL as native
     uncompressed 32-bit BGRA BMP DIBs + 1-bit AND masks (never relies on Pillow's
     lossy PNG-only ICO saver that drops 20/36/40/96px slots!).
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


def _stroke_polyline_mask(size: int, pts: list[tuple[float, float]], width: float) -> Image.Image:
    """Seam-free round-joined stroke alpha mask along `pts`."""
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    rad = width / 2.0
    w_int = max(1, int(round(width)))
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        draw.line([(x0, y0), (x1, y1)], fill=255, width=w_int)
        draw.ellipse([x0 - rad, y0 - rad, x0 + rad, y0 + rad], fill=255)
    if pts:
        xe, ye = pts[-1]
        draw.ellipse([xe - rad, ye - rad, xe + rad, ye + rad], fill=255)
    return mask


def _make_belveth_ribbon_texture(size: int) -> Image.Image:
    """Rich, high-contrast Bel'Veth (虚空女皇) gradient:
    Deep Royal Void Indigo -> Electric Amethyst -> Vivid Orchid-Magenta -> Pale Champagne Void-Gold.
    Tuned for vivid pop and razor-sharp contrast on BOTH dark and light Windows 11 taskbars.
    """
    img = Image.new("RGBA", (size, size), (0, 0, 0, 255))
    px = img.load()
    inv = 1.0 / max(1, size - 1)
    stops = [
        (0.00, (91, 46, 226)),    # Deep Void Indigo (#5B2EE2)
        (0.28, (142, 62, 246)),   # Electric Void Amethyst (#8E3EF6)
        (0.58, (204, 62, 224)),   # Bel'Veth Vivid Orchid (#CC3EE0)
        (0.84, (234, 152, 236)),  # Luminous Void Lavender (#EA98EC)
        (1.00, (242, 220, 184)),  # Pale Champagne Bone-Gold (#F2DCB8)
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
            t = 0.72 * nx + 0.28 * (1.0 - ny)
            r, g, b = sample(t)
            # Subtle sculptural upper-ridge sheen (zero outer halo)
            ridge = max(0.0, 1.0 - abs(ny - 0.34) * 2.8) * 0.08
            px[x, y] = (
                int(min(255, r + 255 * ridge)),
                int(min(255, g + 238 * ridge)),
                int(min(255, b + 248 * ridge)),
                255,
            )
    return img


def render_icon(target_size: int) -> Image.Image:
    """Render one transparent-background, edge-to-edge full-bleed crisp ∞ icon at `target_size`."""
    # High supersampling for razor-sharp anti-aliased vector curves at every single DPI slot
    scale = 8 if target_size <= 48 else (4 if target_size <= 128 else 2)
    s = target_size * scale
    cx, cy = s * 0.5, s * 0.5

    # Full-bleed edge-to-edge width (~95%, matching Antigravity's visual weight on taskbar!)
    # Slightly bolder stroke at small taskbar sizes (16–40px) for unmistakable clarity
    if target_size <= 24:
        stroke_ratio = 0.205
    elif target_size <= 48:
        stroke_ratio = 0.188
    else:
        stroke_ratio = 0.172

    stroke_w = s * stroke_ratio
    max_width = s * 0.95
    radius = (max_width - stroke_w) / (2.0 * (1.0 + math.sqrt(2.0)))
    loop_offset = radius * math.sqrt(2.0)

    def arc_pts(ox: float, oy: float, a0: float, a1: float, n: int = 180) -> list[tuple[float, float]]:
        return [
            (
                ox + radius * math.cos(math.radians(a0 + (a1 - a0) * (i / n))),
                oy + radius * math.sin(math.radians(a0 + (a1 - a0) * (i / n))),
            )
            for i in range(n + 1)
        ]

    right_arc = arc_pts(cx + loop_offset, cy, -135.0, 135.0, 180)
    left_arc = arc_pts(cx - loop_offset, cy, 45.0, 315.0, 180)
    p_ul, p_lr = left_arc[-1], right_arc[-1]
    p_ll, p_ur = left_arc[0], right_arc[0]

    under_diag = [
        (p_ul[0] + (p_lr[0] - p_ul[0]) * (i / 60), p_ul[1] + (p_lr[1] - p_ul[1]) * (i / 60))
        for i in range(61)
    ]
    over_diag = [
        (p_ll[0] + (p_ur[0] - p_ll[0]) * (i / 60), p_ll[1] + (p_ur[1] - p_ll[1]) * (i / 60))
        for i in range(61)
    ]

    base_mask = _stroke_polyline_mask(s, left_arc, stroke_w)
    base_mask = ImageChops.lighter(base_mask, _stroke_polyline_mask(s, right_arc, stroke_w))
    base_mask = ImageChops.lighter(base_mask, _stroke_polyline_mask(s, under_diag, stroke_w))
    over_mask = _stroke_polyline_mask(s, over_diag, stroke_w)

    # Crisp clean diagonal gap at the center weave so the ∞ crossover stays tack-sharp even at 16–36px!
    gap_w = stroke_w * (1.42 if target_size <= 40 else 1.34)
    cut_mask = _stroke_polyline_mask(s, over_diag[11:50], gap_w)
    base_carved = ImageChops.subtract(base_mask, cut_mask)

    ribbon_tex = _make_belveth_ribbon_texture(s)

    # Composite seamless under-ribbon + crisp depth shadow strictly on recessed `\` diagonal
    canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    under_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    under_layer.paste(ribbon_tex, (0, 0), base_carved)

    under_only_mask = ImageChops.subtract(_stroke_polyline_mask(s, under_diag, stroke_w), cut_mask)
    shadow_mask = cut_mask.filter(ImageFilter.GaussianBlur(radius=stroke_w * 0.24))
    shadow_mask = ImageChops.multiply(shadow_mask, under_only_mask)
    shadow_layer = Image.new("RGBA", (s, s), (18, 6, 38, 0))
    shadow_layer.putalpha(shadow_mask.point(lambda a: int(a * 0.78)))
    under_layer = Image.alpha_composite(under_layer, shadow_layer)
    canvas = Image.alpha_composite(canvas, under_layer)

    # Composite over-bridge with the exact same continuous gradient (100% seamless with loops)
    over_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    over_layer.paste(ribbon_tex, (0, 0), over_mask)
    canvas = Image.alpha_composite(canvas, over_layer)

    # Subtle pale champagne-gold inner highlight along the center over-bridge (only >= 32px)
    if target_size >= 32:
        fil_w = max(scale * 0.9, stroke_w * 0.15)
        fil_mask = _stroke_polyline_mask(s, over_diag[8:53], fil_w).filter(ImageFilter.GaussianBlur(radius=scale * 0.7))
        fil_layer = Image.new("RGBA", (s, s), (250, 238, 214, 0))
        fil_layer.putalpha(fil_mask.point(lambda a: int(a * 0.34)))
        canvas = Image.alpha_composite(canvas, fil_layer)

    # Downsample cleanly with LANCZOS — crisp hard transparent silhouette, zero outer blur!
    return canvas.resize((target_size, target_size), Image.Resampling.LANCZOS)


def _encode_bmp_dib_frame(im: Image.Image) -> bytes:
    """Encode an RGBA PIL Image as a native Windows ICO 32-bit BGRA BMP DIB + 1-bit AND mask."""
    rgba = im.convert("RGBA")
    w, h = rgba.size
    # BITMAPINFOHEADER (40 bytes): biHeight is doubled (XOR + AND masks)
    header = struct.pack(
        "<IIIHHIIIIII",
        40,      # biSize
        w,       # biWidth
        h * 2,   # biHeight (XOR + AND)
        1,       # biPlanes
        32,      # biBitCount (32bpp BGRA)
        0,       # biCompression (BI_RGB uncompressed!)
        w * h * 4,
        0,
        0,
        0,
        0,
    )
    px = rgba.load()
    xor_buf = bytearray()
    # Bottom-up row order for BMP DIB
    for y in range(h - 1, -1, -1):
        for x in range(w):
            r, g, b, a = px[x, y]
            xor_buf.extend((b, g, r, a))

    # 1-bit AND mask (bottom-up, rows padded to 4-byte boundary)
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
    """Pack an exact Windows 11 native ICO matching Antigravity's frame encoding:
    256px as PNG, all <=128px frames as uncompressed 32-bit BGRA BMP DIBs.
    """
    # Order largest-first just like Antigravity's icon.ico
    ordered = sorted(frames_by_size, key=lambda kv: kv[0], reverse=True)
    encoded: list[tuple[int, bytes]] = []
    for sz, im in ordered:
        payload = _encode_png_frame(im) if sz >= 256 else _encode_bmp_dib_frame(im)
        encoded.append((sz, payload))

    count = len(encoded)
    dir_size = 6 + count * 16
    offset = dir_size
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
    # Remove any temporary reference file
    ref = ASSETS_DIR / "_ref_agy_icon.png"
    if ref.exists():
        ref.unlink()

    png_512 = render_icon(512)
    png_path = ASSETS_DIR / "void_watcher_logo.png"
    png_512.save(png_path, format="PNG")

    # Exact native multi-DPI slots (including 36px for 150% DPI Windows 11 taskbar!)
    sizes = [256, 128, 96, 64, 48, 40, 36, 32, 24, 20, 16]
    rendered = [(sz, render_icon(sz)) for sz in sizes]
    by_sz = dict(rendered)

    # Save exact pixel-matched PNGs for browser/Edge --app favicon tags (zero browser downscaling!)
    for exact_sz in (16, 32, 36, 48, 64, 128):
        by_sz[exact_sz].save(ASSETS_DIR / f"void_watcher_{exact_sz}.png", format="PNG")

    # Save visual inspection preview of 36px on dark & light taskbar swatches
    preview = Image.new("RGBA", (220, 96), (24, 24, 28, 255))
    ImageDraw.Draw(preview).rectangle([110, 0, 220, 96], fill=(243, 243, 243, 255))
    p36_2x = by_sz[36].resize((72, 72), Image.Resampling.NEAREST)
    preview.alpha_composite(p36_2x, (19, 12))
    preview.alpha_composite(p36_2x, (129, 12))
    preview.save(ASSETS_DIR / "void_watcher_36px_taskbar_preview.png", format="PNG")

    ico_path = ASSETS_DIR / "void_watcher_logo.ico"
    write_native_windows_ico(ico_path, rendered)
    print(f"LOGO_V6_BUILT png={png_path.stat().st_size}B ico={ico_path.stat().st_size}B frames={len(rendered)}")


if __name__ == "__main__":
    main()
