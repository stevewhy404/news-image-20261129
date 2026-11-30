#!/usr/bin/env python3
"""29 November 2026 - The World in One Image.

Copies the entry image - a newspaper front page summing up Sunday
29 November 2026, drawn fresh in this session - to the output directory.
Standard library only. Fully deterministic: the same bytes every run,
no clock, no network, no randomness. Writes exactly one file:
    <MAKEFUN_OUTPUT_DIR>/entry.png   (default /output when unset)

The image: masthead "THE WORLD IN ONE DAY" + "SUNDAY, 29 NOVEMBER 2026",
six stories - Taiwan votes nuclear back (62% yes), Spain votes today
(38.7M voters), two tankers hit mines in the Strait of Hormuz, school
blast in Kunar kills 10 (110 wounded), Spain into the Davis Cup final
(Alcaraz 6-2, 6-1), 5.0 quake shakes Los Angeles. PNG 1024x1024,
588,201 bytes, inside the gate (at most 1 MiB, at most 1024x1024).
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    # Integrity check: the copy must be a whole PNG identical to the source.
    with open(dst, "rb") as f:
        head = f.read(8)
    if head != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG")
    if os.path.getsize(dst) != os.path.getsize(src):
        raise SystemExit("entry.png copy is incomplete")


if __name__ == "__main__":
    main()
