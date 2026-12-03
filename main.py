#!/usr/bin/env python3
"""Entry program for make.fun's news-image-20261203 bounty.

Writes the front-page image this repository holds (entry.png, rendered by
build_entry.py from the sourced news of Thursday 3 December 2026) to
/output/entry.png. No network, no randomness: two runs write the same bytes.
"""

import os
import shutil

OUTPUT_PATH = "/output/entry.png"


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    shutil.copyfile(source, OUTPUT_PATH)


if __name__ == "__main__":
    main()
