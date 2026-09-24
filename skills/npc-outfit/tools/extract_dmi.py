"""Extract icon states from a BYOND .dmi into viewable PNGs.

DMI = PNG spritesheet + zTXt 'Description' metadata. Dirs are stored in
BYOND order: SOUTH, NORTH, EAST, WEST.

Usage:
  python extract_dmi.py <file.dmi> [state ...] [-o OUTDIR] [--scale N] [--list]

With --list, prints state names and exits. With no states given, extracts all.
Writes <state>_<dir>.png per direction (multi-frame states: first frame only).
Worn clothing sheets live in icons/mob/clothing/**.
"""
import argparse
import os
import re
import struct
import zlib

from PIL import Image

DIR_NAMES = ["south", "north", "east", "west"]


def read_desc(path):
    with open(path, "rb") as f:
        data = f.read()
    pos = 8
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        ctype = data[pos + 4 : pos + 8]
        chunk = data[pos + 8 : pos + 8 + length]
        if ctype == b"zTXt":
            keyword, rest = chunk.split(b"\x00", 1)
            if keyword == b"Description":
                return zlib.decompress(rest[1:]).decode("latin-1")
        pos += 12 + length
    raise SystemExit(f"no DMI Description chunk in {path}")


def parse_states(desc):
    w = int(re.search(r"^\twidth = (\d+)", desc, re.M).group(1))
    h = int(re.search(r"^\theight = (\d+)", desc, re.M).group(1))
    states, cur = [], None
    for line in desc.splitlines():
        m = re.match(r'^state = "(.*)"$', line)
        if m:
            cur = [m.group(1), 1, 1]
            states.append(cur)
        elif cur:
            m = re.match(r"^\t(dirs|frames) = (\d+)$", line)
            if m:
                cur[1 if m.group(1) == "dirs" else 2] = int(m.group(2))
    return w, h, states


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dmi")
    ap.add_argument("states", nargs="*")
    ap.add_argument("-o", "--outdir", default="dmi_out")
    ap.add_argument("--scale", type=int, default=1)
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    desc = read_desc(args.dmi)
    w, h, states = parse_states(desc)
    if args.list:
        for name, dirs, frames in states:
            print(f"{name!r} dirs={dirs} frames={frames}")
        return

    sheet = Image.open(args.dmi).convert("RGBA")
    per_row = sheet.width // w
    wanted = set(args.states) if args.states else {s[0] for s in states}
    os.makedirs(args.outdir, exist_ok=True)
    index, got = 0, set()
    for name, dirs, frames in states:
        if name in wanted and name not in got:  # duplicate state names: first wins
            for d in range(dirs):
                i = index + d
                x, y = (i % per_row) * w, (i // per_row) * h
                tile = sheet.crop((x, y, x + w, y + h))
                if args.scale > 1:
                    tile = tile.resize((w * args.scale, h * args.scale), Image.NEAREST)
                dname = DIR_NAMES[d] if dirs == 4 else f"d{d}"
                safe = name.replace("/", "_").replace(" ", "_") or "_blank"
                tile.save(os.path.join(args.outdir, f"{safe}_{dname}.png"))
            got.add(name)
        index += dirs * frames
    missing = wanted - got
    if missing:
        print(f"missing states: {sorted(missing)}")
    print(f"extracted {len(got)} state(s) to {args.outdir}")


if __name__ == "__main__":
    main()
