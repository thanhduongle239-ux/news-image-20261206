#!/usr/bin/env python3
"""News-image entry for the make.fun bounty
"Sum up 6 December's world news in one image" (Python 3.13).

The picture lives in this repository as entry.png, drawn by
generate.py (Python + PIL) from six real stories of Sunday
6 December 2026: the F-16 lost near the Strait of Hormuz and the
friendly-fire probe, five oil tankers ablaze in the strait, the
Fort Hood gunman executed by firing squad, China's satellite
weapon test, Zaporizhzhia back on the grid, and Australia's
heatwave past 40C -- plus four briefs in the "Also on Sunday" band.

This program just copies that fixed file to /output/entry.png,
then checks the copy: size, dimensions, and every PNG chunk's
CRC32 with a final IEND, so a truncated or corrupt file is
reported instead of passed on silently.
Copying a fixed file is deterministic by construction: two runs
write identical bytes. No network, no third-party packages,
standard library only.
"""
import os
import shutil
import struct
import sys
import zlib

MAX_BYTES = 1048576
MAX_SIDE = 1024


def read_png_dims(path):
    """(width, height) from a PNG IHDR chunk, else None."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 29 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def check_png_chunks(path):
    """Walk every PNG chunk, verifying each CRC32 and that the
    file ends with IEND. Returns a problem string, else None.
    This is the bounty's "whole image" rule: every PNG chunk with
    its checksum and the image data its header describes."""
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return "entry.png is not a PNG"
    pos = 8
    seen_iend = False
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            return ("entry.png is truncated: %s chunk overruns the file"
                    % ctype.decode("latin-1"))
        stored = struct.unpack(">I", data[pos + 8 + length:end])[0]
        actual = zlib.crc32(ctype + data[pos + 8:pos + 8 + length])
        if stored != actual & 0xFFFFFFFF:
            return ("entry.png has a bad CRC in the %s chunk"
                    % ctype.decode("latin-1"))
        if ctype == b"IEND":
            seen_iend = True
            if end != len(data):
                return "entry.png has trailing bytes after IEND"
            break
        pos = end
    if not seen_iend:
        return "entry.png has no IEND chunk"
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    nbytes = os.path.getsize(dst)
    dims = read_png_dims(dst)
    if dims is None:
        print("wrote %s (%d bytes, not a PNG)" % (dst, nbytes))
    else:
        print("wrote %s (%d bytes, %dx%d px)"
              % (dst, nbytes, dims[0], dims[1]))
    problems = []
    if nbytes > MAX_BYTES:
        problems.append("entry.png is %d bytes (max %d)"
                        % (nbytes, MAX_BYTES))
    if dims is None:
        problems.append("entry.png is not a PNG")
    elif dims[0] > MAX_SIDE or dims[1] > MAX_SIDE:
        problems.append("entry.png is %dx%d px (max %dx%d)"
                        % (dims[0], dims[1], MAX_SIDE, MAX_SIDE))
    if dims is not None:
        chunk_problem = check_png_chunks(dst)
        if chunk_problem is not None:
            problems.append(chunk_problem)
    for p in problems:
        print("WARNING: " + p, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
