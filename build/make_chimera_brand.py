"""Draw ChimeraMX's app icon, mark, name logo and splash: the Chimera family's dot mark with its node lit red.

    python3 -I build/make_chimera_brand.py <out_dir> [<font> [<version>]]      (any Python 3 with numpy and Pillow)
    python3 -I build/make_chimera_brand.py --font-from-woff <archivo.woff> <out.ttf>
    python3 -I build/make_chimera_brand.py --wordmark branding/ChimeraMX_logo.png src/mixxer/assets/wordmark.npz

<font> is Archivo, the family's typeface (default: src/mixxer/assets/fonts/Archivo-Variable.ttf, SIL Open Font
License; the second form makes it from the WOFF the chimeraFX site serves). <version> is written on the splash
(default v57). The third form makes the start view's logo from the name logo.

The mark and the icon are drawn the way the user's chimeraFX draws its own (its scripts/icons.mjs, ported): the
Chimera family's 18 x 14 grid of LED dots, three triangles lit from the top left round a 2 x 2 node, on Chimera's
graphite tile with a rim and a field of unlit dots, placed on Apple's icon grid (824/1024) over a soft shadow.
ChimeraLink lights the node ice blue and chimeraFX orange; ChimeraMX lights it red.

Writes into <out_dir>:
    ChimeraMX_1024.png, ChimeraMX_512.png, ChimeraMX_256.png    the app icon as macOS draws it
    ChimeraMX.iconset/                                          every size of the .icns, each drawn at its size
    ChimeraMX_mark.png                                          the mark alone, lit, on transparent
    ChimeraMX_logo.png                                          the mark and the name, on transparent
    ChimeraMX_menu_icon.png (32 px)                             the top bar's icon: copy it to
                                                                src/mixxer/assets/icons/chimeramx_mark.png
    splash_2x.png (1002 x 500), splash.png (501 x 250)          Help > Splash Screen
    ChimeraMX_splash.psd (2004 x 1000)                          the splash in layers, to edit by hand
"""
import math
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

MARK_ROWS = (                       # '#' triangle dot, 'o' node dot, '.' empty (as chimeraFX's MARK_ROWS)
    '......######......',
    '.....########.....',
    '.....########.....',
    '......######......',
    '......######......',
    '.......####.......',
    '.##.....##.....##.',
    '#####........#####',
    '######..oo..######',
    '#######.oo.#######',
    '#######....#######',
    '######......######',
    '#####........#####',
    '.##............##.',
)
MARK_W, MARK_H = 18, 14
GRID = np.array([[{'.': 0, '#': 1, 'o': 2}[k] for k in row] for row in MARK_ROWS], dtype=np.int8)

NODE_HEX = '#fc4646'                # the node's LED (chimeraFX: #fc8c45, the same saturation and lightness)
ACCENT_HEX = '#ff5050'              # the app's one accent colour (chimeraFX: #ff964f)
SILVER_HEX, PEWTER_HEX, LEAD_HEX = '#dadde0', '#8f969d', '#636a71'      # text, secondary text, faint


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)


NODE = rgb(NODE_HEX)
LIT = np.stack([rgb(h) for h in ('#e6e8eb', '#d4d6d9', '#bfc2c5', '#a7abaf', '#898e93')])
G0, G1 = (2.823, 3.481), (13.149, 16.217)          # the light on the triangles, in blocks, from the top left
TILE_TOP, TILE_BOTTOM, RIM, UNLIT, GLASS = (rgb(h) for h in ('#2c3137', '#14171a', '#3f464d', '#30353b', '#6b747d'))


def jsround(x):
    return int(math.floor(x + 0.5))


def lit_color(bx, by):
    """The lit triangles' colour at block coordinates (arrays) -> (..., 3)."""
    dx, dy = G1[0] - G0[0], G1[1] - G0[1]
    t = np.clip(((bx - G0[0]) * dx + (by - G0[1]) * dy) / (dx * dx + dy * dy), 0, 1) * (len(LIT) - 1)
    i = np.minimum(len(LIT) - 2, np.floor(t)).astype(int)
    return LIT[i] + (LIT[i + 1] - LIT[i]) * (t - i)[..., None]


def round_rect(px, py, x0, y0, x1, y1, r):
    """Signed distance to a rounded rectangle (negative inside)."""
    qx = np.abs(px - (x0 + x1) / 2) - ((x1 - x0) / 2 - r)
    qy = np.abs(py - (y0 + y1) / 2) - ((y1 - y0) / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def cell(bx, by):
    """The mark's cell at integer block coordinates: 0 empty, 1 triangle, 2 node."""
    inside = (bx >= 0) & (bx < MARK_W) & (by >= 0) & (by < MARK_H)
    k = np.zeros(bx.shape, np.int8)
    k[inside] = GRID[by[inside], bx[inside]]
    return k


def node_centres(ox, oy, pitch):
    return [(ox + (x + 0.5) * pitch, oy + (y + 0.5) * pitch)
            for y, row in enumerate(MARK_ROWS) for x, k in enumerate(row) if k == 'o']


def over(c, a, src, sa):
    """Straight-alpha "over": src (rgb, alpha) on top of (c, a)."""
    A = sa + a * (1 - sa)
    out = (src * sa[..., None] + c * (a * (1 - sa))[..., None]) / np.maximum(A, 1e-9)[..., None]
    return out, A


def erfc(x):
    """erfc, Abramowitz & Stegun 7.1.26 (error below 1.5e-7), as chimeraFX's drop shadow uses it."""
    z = np.abs(x)
    t = 1 / (1 + 0.3275911 * z)
    r = t * (0.254829592 + t * (-0.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429))))
    r = r * np.exp(-z * z)
    return np.where(x >= 0, r, 2 - r)


def render(w, h, shade, ss=4, band=32):
    """w x h RGBA8 from shade(px, py) -> (rgb, alpha), supersampled ss x ss a pixel."""
    out = np.zeros((h, w, 4), np.float32)
    off = (np.arange(ss) + 0.5) / ss
    xs = (np.arange(w)[:, None] + off[None, :]).ravel()
    for y0 in range(0, h, band):
        rows = min(band, h - y0)
        ys = (np.arange(y0, y0 + rows)[:, None] + off[None, :]).ravel()
        px, py = np.meshgrid(xs, ys)
        c, a = shade(px, py)
        pm = (c * a[..., None]).reshape(rows, ss, w, ss, 3).sum(axis=(1, 3))
        aa = a.reshape(rows, ss, w, ss).sum(axis=(1, 3))
        out[y0:y0 + rows, :, :3] = np.where(aa[..., None] > 0, pm / np.maximum(aa, 1e-9)[..., None], 0)
        out[y0:y0 + rows, :, 3] = aa / (ss * ss) * 255
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def shrink(img, k):
    """An RGBA8 image made k times smaller, each k x k pixels averaged (colours weighted by alpha)."""
    f = img.astype(np.float32)
    n = img.shape[0] // k
    a = f[..., 3]
    pm = (f[..., :3] * a[..., None]).reshape(n, k, n, k, 3).sum(axis=(1, 3))
    A = a.reshape(n, k, n, k).sum(axis=(1, 3))
    rgb_ = np.where(A[..., None] > 0, pm / np.maximum(A, 1e-9)[..., None], 0)
    return np.clip(np.round(np.dstack([rgb_, A / (k * k)])), 0, 255).astype(np.uint8)


def tile_shader(size):
    """Chimera's tile with the mark, in a size x size square: rounded (22.5 %), a graphite gradient, a rim (lit
    along the top from 256 px, the glass edge macOS 26 draws), unlit dots in a field 5.9 % in from the edge."""
    rnd = size >= 96
    pitch = jsround(size / 24)
    ox, oy = (size - MARK_W * pitch) / 2, (size - MARK_H * pitch) / 2
    radius, inset = 0.225 * size, 0.059 * size
    rim = max(0.75, size * 1.5 / 412) if rnd else 0.5
    glass, sigma = size >= 256, 0.45 * pitch
    nodes = node_centres(ox, oy, pitch) if rnd else []

    def shade(px, py):
        d = round_rect(px, py, 0, 0, size, size, radius)
        t = np.clip(py / size, 0, 1)[..., None]
        c = TILE_TOP + (TILE_BOTTOM - TILE_TOP) * t
        rimc = GLASS + (RIM - GLASS) * t if glass else np.broadcast_to(RIM, c.shape)
        c = np.where((d > -rim)[..., None], rimc, c)
        bx, by = np.floor((px - ox) / pitch).astype(int), np.floor((py - oy) / pitch).astype(int)
        x0, y0 = ox + bx * pitch, oy + by * pitch
        cx, cy = x0 + pitch / 2, y0 + pitch / 2
        k = cell(bx, by)
        field = round_rect(cx, cy, inset, inset, size - inset, size - inset, max(0.0, radius - inset)) < 0
        on = np.hypot(px - cx, py - cy) < pitch * 0.25 if rnd else (px - x0 < 1) & (py - y0 < 1)
        c = np.where(((k == 0) & field & on)[..., None], UNLIT, c)
        for nx, ny in nodes:
            g = 0.33 * np.exp(-((px - nx) ** 2 + (py - ny) ** 2) / (2 * sigma * sigma))
            g = np.where(g > 0.002, g, 0)[..., None]
            c = NODE * g + c * (1 - g)
        lit = (k > 0) & (np.hypot(px - cx, py - cy) < pitch * 0.3875) if rnd else k > 0
        col = np.where((k == 2)[..., None], NODE, lit_color(bx + 0.5, by + 0.5))
        c = np.where(lit[..., None], col, c)
        return c, (d < 0).astype(np.float32)
    return shade


def app_icon(size, ss=4):
    """The app icon as macOS draws it: the tile on Apple's grid (824/1024, centred) over a soft drop shadow. Below
    32 px it is drawn four times larger and averaged, the node keeping its own colour on the pixels it falls in."""
    if size < 32:
        big = size * 4
        img = shrink(app_icon(big, ss), 4)
        body = jsround(big * 824 / 1024)
        pitch = jsround(body / 24)
        ox = (big - body) / 2 + (body - MARK_W * pitch) / 2
        oy = (big - body) / 2 + (body - MARK_H * pitch) / 2
        for by, row in enumerate(MARK_ROWS):
            for bx, k in enumerate(row):
                if k != 'o':
                    continue
                for y in range(int((oy + by * pitch) // 4), int((oy + (by + 1) * pitch - 1) // 4) + 1):
                    for x in range(int((ox + bx * pitch) // 4), int((ox + (bx + 1) * pitch - 1) // 4) + 1):
                        img[y, x] = list(NODE.astype(np.uint8)) + [255]
        return img
    body = jsround(size * 824 / 1024)
    o = (size - body) / 2
    radius, dy, sigma = 0.225 * body, size * 12.5 / 1024, size * 14 / 1024
    tile = tile_shader(body)

    def shade(px, py):
        ds = round_rect(px, py - dy, o, o, o + body, o + body, radius)
        sa = 0.45 * 0.5 * erfc(ds / (sigma * math.sqrt(2)))
        c, a = tile(px - o, py - o)
        return over(np.zeros_like(c), sa, c, a)
    return render(size, size, shade, ss)


def mark_shader(ox, oy, pitch, field=None, base=None):
    """The mark lit on an LED panel of the given pitch, its top left block at (ox, oy). field(px, py) -> alpha of
    the unlit dots round it (None: none); base(px, py) -> (rgb, alpha) under it (None: transparent)."""
    nodes, sigma = node_centres(ox, oy, pitch), 0.45 * pitch

    def shade(px, py):
        if base is None:
            c, a = np.zeros(px.shape + (3,), np.float32), np.zeros(px.shape, np.float32)
        else:
            c, a = base(px, py)
        bx, by = np.floor((px - ox) / pitch).astype(int), np.floor((py - oy) / pitch).astype(int)
        cx, cy = ox + (bx + 0.5) * pitch, oy + (by + 0.5) * pitch
        k = cell(bx, by)
        r = np.hypot(px - cx, py - cy)
        if field is not None:
            fa = np.where((k == 0) & (r < pitch * 0.25), field(cx, cy), 0)
            c, a = over(c, a, np.broadcast_to(UNLIT, c.shape), fa)
        for nx, ny in nodes:
            g = 0.33 * np.exp(-((px - nx) ** 2 + (py - ny) ** 2) / (2 * sigma * sigma))
            c, a = over(c, a, np.broadcast_to(NODE, c.shape), np.where(g > 0.002, g, 0))
        lit = (k > 0) & (r < pitch * 0.39)
        col = np.where((k == 2)[..., None], NODE, lit_color(bx + 0.5, by + 0.5))
        return over(c, a, col, lit.astype(np.float32))
    return shade


def archivo(path, px, weight=600, width=125):
    """Archivo at px pixels, its weight and width set (chimeraFX's name: 600, 125 %)."""
    f = ImageFont.truetype(path, px)
    try:
        f.set_variation_by_axes([weight, width])
    except Exception:
        pass
    return f


def draw_name(img, x, baseline, font, ver_font=None, ver=None):
    """Writes "Chimera" in silver and "MX" in the accent from x on a baseline; then the version, smaller."""
    d = ImageDraw.Draw(img)
    asc = font.getmetrics()[0]
    d.text((x, baseline - asc), 'Chimera', font=font, fill=SILVER_HEX)
    x2 = x + font.getlength('Chimera')
    d.text((x2, baseline - asc), 'MX', font=font, fill=ACCENT_HEX)
    end = x2 + font.getlength('MX')
    if ver and ver_font is not None:
        d.text((end + 0.12 * font.size, baseline - ver_font.getmetrics()[0]), ver, font=ver_font, fill=PEWTER_HEX)
    return end


def name_width(font):
    return font.getlength('Chimera') + font.getlength('MX')


def logo(font_path, pitch=24):
    """The mark and the name side by side on transparent (the app's welcome logo)."""
    font = archivo(font_path, int(pitch * 7.2))
    gap, pad = pitch * 2.2, pitch
    mw, mh = MARK_W * pitch, MARK_H * pitch
    w = int(math.ceil(pad + mw + gap + name_width(font) + pad))
    h = int(math.ceil(mh + 2 * pad))
    img = Image.fromarray(render(w, h, mark_shader(pad, pad, pitch), ss=4), 'RGBA')
    asc, desc = font.getmetrics()
    cap = font.getbbox('C')[3] - font.getbbox('C')[1]
    draw_name(img, pad + mw + gap, pad + mh / 2 + cap / 2, font)
    return img


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def text_layer(W, H, xy, text, font, color):
    """Text on a layer of its own: the colour everywhere, the letters in the alpha (no dark fringes)."""
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).text(xy, text, font=font, fill=255)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = rgb(color).astype(np.uint8)
    out[..., 3] = np.asarray(m)
    return out


def splash_layers(font_path, version, s=2):
    """The splash as layers, bottom first (see psdwrite.write_psd), at s times the 1002 x 500 Blender shows: an
    LED panel whose unlit dots a mask fades out at the edges and softly round the name, the mark lit on its grid, the
    node's glow and its LEDs, then each line of text on a layer of its own."""
    W, H, pitch = 1002 * s, 500 * s, 12 * s
    font = archivo(font_path, 66 * s)
    ver_font = archivo(font_path, 22 * s, weight=500, width=100)
    small = archivo(font_path, 21 * s, weight=500, width=100)
    foot = archivo(font_path, 16 * s, weight=400, width=100)
    mw, mh = MARK_W * pitch, MARK_H * pitch
    gap, ver_gap = 2.6 * pitch, 0.12 * font.size
    name_w = name_width(font) + ver_gap + ver_font.getlength(version)
    ox = pitch * round((W - (mw + gap + name_w)) / 2 / pitch)           # on the panel's grid
    oy = pitch * round((H * 0.47 - mh / 2) / pitch)
    tx = ox + mw + gap
    cap = font.getbbox('C')[3] - font.getbbox('C')[1]
    under = 14 * s + (small.getbbox('x')[3] - small.getbbox('x')[1])     # the line under the name
    baseline = oy + mh / 2 - (under - cap) / 2
    nodes, sigma = node_centres(ox, oy, pitch), 0.45 * pitch

    def blocks(px, py):
        bx, by = np.floor((px - ox) / pitch).astype(int), np.floor((py - oy) / pitch).astype(int)
        r = np.hypot(px - (ox + (bx + 0.5) * pitch), py - (oy + (by + 0.5) * pitch))
        return bx, by, cell(bx, by), r

    def field(px, py):
        return np.broadcast_to(UNLIT, px.shape + (3,)), (blocks(px, py)[3] < pitch * 0.25).astype(np.float32)

    def mark(px, py):
        bx, by, k, r = blocks(px, py)
        return lit_color(bx + 0.5, by + 0.5), ((k == 1) & (r < pitch * 0.39)).astype(np.float32)

    def glow(px, py):
        a = np.zeros(px.shape, np.float32)
        for nx, ny in nodes:
            g = 0.33 * np.exp(-((px - nx) ** 2 + (py - ny) ** 2) / (2 * sigma * sigma))
            a = np.where(g > 0.002, g, 0) + a * (1 - np.where(g > 0.002, g, 0))
        return np.broadcast_to(NODE, px.shape + (3,)), a

    def node(px, py):
        _, _, k, r = blocks(px, py)
        return np.broadcast_to(NODE, px.shape + (3,)), ((k == 2) & (r < pitch * 0.39)).astype(np.float32)

    bg = np.empty((H, W, 4), np.uint8)
    t = ((np.arange(H) + 0.5) / H)[:, None, None]
    bg[..., :3] = np.round(rgb('#252a2f') + (rgb('#121417') - rgb('#252a2f')) * t).astype(np.uint8)
    bg[..., 3] = 255
    yy, xx = (np.mgrid[0:H, 0:W].astype(np.float32) + 0.5)
    edge = smoothstep(0, 1, np.minimum(np.minimum(xx, W - xx) / (W * 0.16), np.minimum(yy, H - yy) / (H * 0.2)))
    box = (tx - 6 * s, baseline - cap - 6 * s, tx + name_w + 6 * s, baseline + under + 6 * s)
    clear = smoothstep(0, 95 * s, round_rect(xx, yy, *box, 24 * s))                 # the soft fade round the name
    mask = np.round(edge * clear * 255).astype(np.uint8)
    asc, vasc = font.getmetrics()[0], ver_font.getmetrics()[0]
    msg = 'Built on Blender. Not an official Blender project.'
    spec = lambda f, w, wd, c: ' (Archivo %d, width %d, %d px, %s)' % (w, wd, f.size, c)     # noqa: E731
    return W, H, [
        dict(name='Background', rgba=bg),
        dict(name='LED panel: unlit dots, faded by the mask', rgba=render(W, H, field, ss=3), mask=mask, opacity=230),
        dict(name='Mark', rgba=render(W, H, mark, ss=4)),
        dict(name='Node glow', rgba=render(W, H, glow, ss=2)),
        dict(name='Node', rgba=render(W, H, node, ss=4)),
        dict(name='Chimera' + spec(font, 600, 125, SILVER_HEX),
             rgba=text_layer(W, H, (tx, baseline - asc), 'Chimera', font, SILVER_HEX)),
        dict(name='MX' + spec(font, 600, 125, ACCENT_HEX),
             rgba=text_layer(W, H, (tx + font.getlength('Chimera'), baseline - asc), 'MX', font, ACCENT_HEX)),
        dict(name=version + spec(ver_font, 500, 100, PEWTER_HEX),
             rgba=text_layer(W, H, (tx + name_width(font) + ver_gap, baseline - vasc), version, ver_font, PEWTER_HEX)),
        dict(name='3D audio visualizer' + spec(small, 500, 100, PEWTER_HEX),
             rgba=text_layer(W, H, (tx + 2 * s, baseline + 14 * s), '3D audio visualizer', small, PEWTER_HEX)),
        dict(name=msg + spec(foot, 400, 100, LEAD_HEX),
             rgba=text_layer(W, H, ((W - foot.getlength(msg)) / 2, H - 36 * s), msg, foot, LEAD_HEX)),
    ]


def flatten(layers):
    """The layers composited as Photoshop does in Normal mode (alpha x opacity x mask) -> (H, W, 3) uint8."""
    out = np.zeros(layers[0]['rgba'].shape[:2] + (3,), np.float32)
    for L in layers:
        a = L['rgba'][..., 3].astype(np.float32) / 255 * L.get('opacity', 255) / 255
        if L.get('mask') is not None:
            a = a * L['mask'].astype(np.float32) / 255
        out = out * (1 - a[..., None]) + L['rgba'][..., :3].astype(np.float32) * a[..., None]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def woff_to_ttf(woff, ttf):
    """A WOFF 1.0 font as the TrueType/OpenType file it wraps (its tables unpacked, the file checksum redone)."""
    import zlib
    data = open(woff, 'rb').read()
    sig, flavor, _, num = struct.unpack('>4sIIH', data[:14])
    if sig != b'wOFF':
        sys.exit('%s is not a WOFF 1.0 font' % woff)
    tables = []
    for i in range(num):
        tag, off, clen, olen, csum = struct.unpack('>4sIIII', data[44 + 20 * i:64 + 20 * i])
        raw = data[off:off + clen]
        tables.append([tag, csum, zlib.decompress(raw) if clen < olen else raw])
    tables.sort(key=lambda t: t[0])
    es = int(math.floor(math.log2(num)))
    out = bytearray(struct.pack('>IHHHH', flavor, num, 16 << es, es, num * 16 - (16 << es)))
    offset, body, head_at = 12 + 16 * num, bytearray(), None
    for tag, csum, raw in tables:
        if tag == b'head':
            raw = raw[:8] + b'\0\0\0\0' + raw[12:]
            head_at = offset + len(body)
        out += struct.pack('>4sIII', tag, csum, offset + len(body), len(raw))
        body += raw + b'\0' * ((-len(raw)) % 4)
    out += body
    total = sum(struct.unpack('>%dI' % (len(out) // 4), bytes(out))) & 0xFFFFFFFF
    if head_at is not None:
        out[head_at + 8:head_at + 12] = struct.pack('>I', (0xB1B0AFBA - total) & 0xFFFFFFFF)
    with open(ttf, 'wb') as f:
        f.write(out)


def menu_icon(size=32):
    """ChimeraMX's mark for Blender's top bar (theme.mark_icon): the three triangles and the node in solid blocks,
    as chimeraFX's panel icon draws them, drawn eight times over and averaged (at 32 px a block is under 2 px)."""
    pitch = size / float(MARK_W)
    oy = (size - MARK_H * pitch) / 2

    def shade(px, py):
        bx, by = np.floor(px / pitch).astype(int), np.floor((py - oy) / pitch).astype(int)
        k = cell(bx, by)
        col = np.where((k == 2)[..., None], NODE, lit_color(bx + 0.5, by + 0.5))
        return col, (k > 0).astype(np.float32)
    return render(size, size, shade, ss=8)


def wordmark_npz(png, npz):
    """The name logo as the app's start view draws it (ui.py, _wordmark_levels): cropped to what is visible with a
    12 px margin, premultiplied RGBA rows bottom-up, as build/make_logo_npz.py made the eagle's."""
    logo = Image.open(png).convert('RGBA')
    a = np.asarray(logo)
    ys, xs = np.where(a[..., 3] > 8)
    m = 12
    crop = np.asarray(logo.crop((max(0, xs.min() - m), max(0, ys.min() - m), min(a.shape[1], xs.max() + m + 1),
                                 min(a.shape[0], ys.max() + m + 1)))).astype(np.float32) / 255.0
    pm = np.concatenate([crop[..., :3] * crop[..., 3:4], crop[..., 3:4]], axis=2)
    np.savez_compressed(npz, rgba=np.round(pm[::-1] * 255).astype(np.uint8))


def main():
    if len(sys.argv) == 4 and sys.argv[1] == '--font-from-woff':
        woff_to_ttf(sys.argv[2], sys.argv[3])
        print('font written to', sys.argv[3])
        return
    if len(sys.argv) == 4 and sys.argv[1] == '--wordmark':
        wordmark_npz(sys.argv[2], sys.argv[3])
        print('wordmark written to', sys.argv[3])
        return
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = sys.argv[1]
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    font = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, 'src', 'mixxer', 'assets', 'fonts',
                                                               'Archivo-Variable.ttf')
    version = sys.argv[3] if len(sys.argv) > 3 else 'v57'
    os.makedirs(out, exist_ok=True)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import psdwrite
    W, H, layers = splash_layers(font, version)
    flat = flatten(layers)
    psdwrite.write_psd(os.path.join(out, 'ChimeraMX_splash.psd'), layers, flat)
    sp = Image.fromarray(flat, 'RGB')
    sp.resize((1002, 500), Image.LANCZOS).save(os.path.join(out, 'splash_2x.png'))
    sp.resize((501, 250), Image.LANCZOS).save(os.path.join(out, 'splash.png'))
    for s in (1024, 512, 256):
        Image.fromarray(app_icon(s, ss=2 if s >= 512 else 4), 'RGBA').save(os.path.join(out, 'ChimeraMX_%d.png' % s))
    iconset = os.path.join(out, 'ChimeraMX.iconset')
    os.makedirs(iconset, exist_ok=True)
    for s in (16, 32, 128, 256, 512):
        for scale, name in ((1, 'icon_%dx%d.png' % (s, s)), (2, 'icon_%dx%d@2x.png' % (s, s))):
            px = s * scale
            src = os.path.join(out, 'ChimeraMX_%d.png' % px)
            img = Image.open(src) if os.path.exists(src) else Image.fromarray(app_icon(px), 'RGBA')
            img.save(os.path.join(iconset, name))
    pitch = 40
    m = Image.fromarray(render(MARK_W * pitch + 2 * pitch, MARK_H * pitch + 2 * pitch,
                               mark_shader(pitch, pitch, pitch), ss=4), 'RGBA')
    m.save(os.path.join(out, 'ChimeraMX_mark.png'))
    logo(font).save(os.path.join(out, 'ChimeraMX_logo.png'))
    Image.fromarray(menu_icon(32), 'RGBA').save(os.path.join(out, 'ChimeraMX_menu_icon.png'))
    print('written to', out)


if __name__ == '__main__':
    main()
