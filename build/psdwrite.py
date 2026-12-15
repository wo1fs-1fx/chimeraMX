"""Write a layered 8-bit RGB Photoshop file (.psd): pixel layers with transparency, opacity and an optional layer
mask each, over the flattened picture, all RLE (PackBits) compressed as Photoshop writes them.

    write_psd(path, layers, composite)
        layers     bottom first: dicts with name, rgba ((H, W, 4) uint8, straight alpha, the whole canvas),
                   and optionally mask ((H, W) uint8, white shows), opacity (0-255), visible (bool)
        composite  (H, W, 3) uint8: what the layers make, shown by apps that read no layers (Finder, Preview)

No dependencies beyond numpy. Text is written as pixels: Photoshop's type layers can't be made without Photoshop.
"""
import struct

import numpy as np


def _literal(out, data, a, b):
    while a < b:
        c = min(b - a, 128)
        out.append(c - 1)
        out += data[a:a + c]
        a += c


def packbits(row):
    """One row (1-D uint8) in PackBits: runs of 3 or more as repeats, the rest as literals."""
    n = row.size
    data = row.tobytes()
    out = bytearray()
    change = np.flatnonzero(row[1:] != row[:-1]) + 1
    starts = [0] + change.tolist()
    ends = change.tolist() + [n]
    lit = None
    for s, e in zip(starts, ends):
        run = e - s
        if run >= 3:
            if lit is not None:
                _literal(out, data, lit, s)
                lit = None
            v = data[s]
            while run > 0:
                c = min(run, 128)
                out += bytes((257 - c, v)) if c >= 2 else bytes((0, v))
                run -= c
        elif lit is None:
            lit = s
    if lit is not None:
        _literal(out, data, lit, n)
    return bytes(out)


def _rle(plane):
    """A channel's rows in PackBits -> (the rows' byte counts, the rows)."""
    rows = [packbits(plane[y]) for y in range(plane.shape[0])]
    return b''.join(struct.pack('>H', len(r)) for r in rows), b''.join(rows)


def _pascal(name, pad):
    b = name.encode('latin-1', 'replace')[:255]
    s = bytes([len(b)]) + b
    return s + b'\0' * ((-len(s)) % pad)


def write_psd(path, layers, composite):
    H, W = composite.shape[:2]
    records, channels = bytearray(), bytearray()
    for L in layers:
        rgba, mask = L['rgba'], L.get('mask')
        ys, xs = np.nonzero(rgba[..., 3])
        if ys.size:
            top, left, bottom, right = int(ys.min()), int(xs.min()), int(ys.max()) + 1, int(xs.max()) + 1
        else:
            top = left = bottom = right = 0
        crop = rgba[top:bottom, left:right]
        planes = [(-1, crop[..., 3]), (0, crop[..., 0]), (1, crop[..., 1]), (2, crop[..., 2])]
        if mask is not None:
            planes.append((-2, mask))
        data = []
        for cid, plane in planes:
            counts, rows = _rle(np.ascontiguousarray(plane))
            data.append((cid, struct.pack('>H', 1) + counts + rows))
        rec = bytearray(struct.pack('>4iH', top, left, bottom, right, len(data)))
        for cid, d in data:
            rec += struct.pack('>hI', cid, len(d))
        flags = 0 if L.get('visible', True) else 2
        rec += b'8BIMnorm' + struct.pack('>4B', int(L.get('opacity', 255)), 0, flags, 0)
        extra = bytearray()
        if mask is not None:                    # the mask covers the canvas; black outside it
            extra += struct.pack('>I4i4B', 20, 0, 0, H, W, 0, 0, 0, 0)
        else:
            extra += struct.pack('>I', 0)
        extra += struct.pack('>I', 0)           # no blending ranges
        extra += _pascal(L['name'], 4)
        uni = L['name'].encode('utf-16-be')
        extra += b'8BIMluni' + struct.pack('>II', 4 + len(uni), len(uni) // 2) + uni
        rec += struct.pack('>I', len(extra)) + extra
        records += rec
        for _, d in data:
            channels += d
    info = struct.pack('>h', len(layers)) + records + channels
    info += b'\0' * (len(info) % 2)
    lmi = struct.pack('>I', len(info)) + info + struct.pack('>I', 0)        # no global layer mask
    res = b'8BIM' + struct.pack('>H', 1005) + b'\0\0' + struct.pack('>I', 16)
    res += struct.pack('>IHHIHH', 72 << 16, 1, 1, 72 << 16, 1, 1)          # 72 pixels per inch
    counts, rows = b'', b''
    for c in range(3):
        cc, rr = _rle(np.ascontiguousarray(composite[..., c]))
        counts += cc
        rows += rr
    with open(path, 'wb') as f:
        f.write(b'8BPS' + struct.pack('>H', 1) + b'\0' * 6 + struct.pack('>HIIHH', 3, H, W, 8, 3))
        f.write(struct.pack('>I', 0))                                       # no colour mode data
        f.write(struct.pack('>I', len(res)) + res)
        f.write(struct.pack('>I', len(lmi)) + lmi)
        f.write(struct.pack('>H', 1) + counts + rows)
