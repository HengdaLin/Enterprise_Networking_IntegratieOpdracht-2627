#!/usr/bin/env python3
"""Genereert een statische hoogtekaart (PNG + index.html) uit de regionbestanden van de Minecraft-wereld.

Alleen standaardbibliotheek. Leest de wereld READ-ONLY; schrijft enkel naar de uitvoermap.
Gebruik: generate.py <wereldmap> <uitvoermap>
"""
import glob, os, struct, sys, zlib, datetime

MAX_CHUNKS = 64          # maximaal 64x64 chunks (1024x1024 blokken) in de kaart
SCALE = 2                # pixels per blok


def read_nbt(buf):
    pos = 0

    def u(fmt, n):
        nonlocal pos
        v = struct.unpack_from(fmt, buf, pos)[0]
        pos += n
        return v

    def payload(t):
        nonlocal pos
        if t == 1: return u(">b", 1)
        if t == 2: return u(">h", 2)
        if t == 3: return u(">i", 4)
        if t == 4: return u(">q", 8)
        if t == 5: return u(">f", 4)
        if t == 6: return u(">d", 8)
        if t == 7:
            n = u(">i", 4); pos += n; return None
        if t == 8:
            n = u(">H", 2); s = buf[pos:pos + n].decode("utf-8", "replace"); pos += n; return s
        if t == 9:
            it = u(">b", 1); n = u(">i", 4)
            return [payload(it) for _ in range(n)]
        if t == 10:
            d = {}
            while True:
                tt = u(">b", 1)
                if tt == 0: return d
                n = u(">H", 2); name = buf[pos:pos + n].decode("utf-8", "replace"); pos += n
                d[name] = payload(tt)
        if t == 11:
            n = u(">i", 4); pos += 4 * n; return None
        if t == 12:
            n = u(">i", 4)
            arr = list(struct.unpack_from(">%dQ" % n, buf, pos)); pos += 8 * n; return arr
        raise ValueError("onbekend NBT-type %d" % t)

    t = u(">b", 1)
    n = u(">H", 2); pos += n          # naam van de root
    return payload(t)


def unpack_heights(longs):
    for b in range(8, 13):
        per = 64 // b
        if (256 + per - 1) // per == len(longs):
            mask = (1 << b) - 1
            return [(longs[i // per] >> ((i % per) * b)) & mask for i in range(256)]
    return None


def chunks_of_region(path):
    with open(path, "rb") as f:
        data = f.read()
    for i in range(1024):
        ent = struct.unpack_from(">I", data, i * 4)[0]
        off, cnt = ent >> 8, ent & 0xFF
        if not off or not cnt:
            continue
        length, comp = struct.unpack_from(">IB", data, off * 4096)
        raw = data[off * 4096 + 5: off * 4096 + 4 + length]
        if comp == 2: raw = zlib.decompress(raw)
        elif comp == 1: raw = zlib.decompress(raw, 31)
        elif comp != 3: continue          # lz4 e.d.: overslaan
        try:
            root = read_nbt(raw)
        except Exception:
            continue
        yield i & 31, i >> 5, root


def surface(root):
    lvl = root.get("Level", root)
    hm = lvl.get("Heightmaps") or {}
    longs = hm.get("WORLD_SURFACE") or hm.get("MOTION_BLOCKING")
    if not longs:
        return None
    vals = unpack_heights(longs)
    if vals is None:
        return None
    min_y = root.get("yPos", lvl.get("yPos", -4)) * 16
    return [v + min_y - 1 for v in vals]      # y van het bovenste blok


def colour(h, shade):
    if h <= 62:
        d = min(1.0, (63 - h) / 24.0)
        base = (int(70 - 40 * d), int(120 - 60 * d), int(200 - 90 * d))
    elif h <= 64:
        base = (218, 205, 150)
    elif h <= 90:
        t = (h - 65) / 25.0
        base = (int(90 - 30 * t), int(160 - 50 * t), int(70 - 20 * t))
    elif h <= 130:
        t = (h - 90) / 40.0
        base = (int(110 + 40 * t), int(100 + 30 * t), int(80 + 30 * t))
    else:
        base = (235, 235, 240)
    k = 1.0 + max(-0.35, min(0.35, shade * 0.07))
    return tuple(max(0, min(255, int(c * k))) for c in base)


def write_png(path, w, h, rows):
    def chunk(tag, body):
        c = struct.pack(">I", len(body)) + tag + body
        return c + struct.pack(">I", zlib.crc32(tag + body) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def find_region_dir(world):
    for p in (os.path.join(world, "region"),
              os.path.join(world, "dimensions", "minecraft", "overworld", "region")):
        if os.path.isdir(p):
            return p
    raise SystemExit("Geen region-map gevonden onder %s" % world)


def main(world, out):
    region_dir = find_region_dir(world)
    grid = {}                                   # (chunkx, chunkz) -> 256 hoogtes
    for path in sorted(glob.glob(os.path.join(region_dir, "r.*.*.mca"))):
        _, rx, rz, _ = os.path.basename(path).split(".")
        rx, rz = int(rx), int(rz)
        for lx, lz, root in chunks_of_region(path):
            hs = surface(root)
            if hs:
                grid[(rx * 32 + lx, rz * 32 + lz)] = hs
    if not grid:
        raise SystemExit("Geen bruikbare chunks gevonden in %s" % region_dir)
    cxs = [c[0] for c in grid]; czs = [c[1] for c in grid]
    cx0, cz0 = min(cxs), min(czs)
    cx1, cz1 = min(max(cxs), cx0 + MAX_CHUNKS - 1), min(max(czs), cz0 + MAX_CHUNKS - 1)
    wb, hb = (cx1 - cx0 + 1) * 16, (cz1 - cz0 + 1) * 16

    def height(x, z):
        ch = grid.get((cx0 + x // 16, cz0 + z // 16))
        return None if ch is None else ch[(z % 16) * 16 + (x % 16)]

    rows = []
    for z in range(hb):
        row = []
        for x in range(wb):
            h = height(x, z)
            if h is None:
                px = (22, 24, 30)
            else:
                nw = height(x - 1, z - 1)
                px = colour(h, 0 if nw is None else h - nw)
            row.extend(px * SCALE)
        for _ in range(SCALE):
            rows.append(row)
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "map.png"), wb * SCALE, hb * SCALE, rows)
    n = len([1 for x in range(cx0, cx1 + 1) for z in range(cz0, cz1 + 1) if (x, z) in grid])
    stamp = datetime.datetime.now().strftime("%d-%m-%Y %H:%M")
    html = ("<!doctype html><html lang=\"nl\"><head><meta charset=\"utf-8\"><title>PixelPeak wereldkaart</title>"
            "<style>body{font-family:sans-serif;background:#111;color:#eee;margin:2rem}img{max-width:100%%;image-rendering:pixelated;border:1px solid #444}</style></head><body>"
            "<h1>PixelPeak wereldkaart</h1>"
            "<p>Momentopname van de labowereld (hoogtekaart van het oppervlak), gegenereerd op %s uit %d chunks "
            "(blokken x %d..%d, z %d..%d). Geen live rendering.</p><img src=\"map.png\" alt=\"Hoogtekaart van de labowereld\">"
            "</body></html>") % (stamp, n, cx0 * 16, (cx1 + 1) * 16 - 1, cz0 * 16, (cz1 + 1) * 16 - 1)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("Kaart geschreven: %dx%d px, %d chunks, %s" % (wb * SCALE, hb * SCALE, n, out))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])