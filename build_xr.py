#!/usr/bin/env -S uv run --with fonttools python
"""Monomash XR: Monaspace Xenon uprights + Monaspace Radon as the italic.

The Monaspace families are metrics-compatible by design, so nothing is
redrawn or rescaled: each source file is only renamed and re-flagged so the
OS groups Xenon and Radon into one family. Texture healing (`calt`) and all
stylistic sets are untouched and keep working within each style.

Sources are the Nerd Fonts "Monaspice" builds: run fetch_sources.py to get
the pinned release into sources/, or pass --src ~/Library/Fonts to use
installed copies. The output must not use the reserved names
Monaspace / Xenon / Radon (OFL 1.1), hence "Monomash XR".
"""

import argparse
from pathlib import Path

from fontTools.ttLib import TTFont

from monomash.naming import restyle

WEIGHTS = {"ExtraLight": 200, "Light": 300, "Regular": 400, "Medium": 500, "Bold": 700}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", type=Path, default=Path("sources"))
    ap.add_argument("--out", type=Path, default=Path("dist/MonomashXR"))
    ap.add_argument("--family", default="Monomash XR")
    ap.add_argument("--version", default="1.000", help="written into the fonts' unique ID")
    ap.add_argument("--variant", default="NerdFont", help="NerdFont | NerdFontMono | NerdFontPropo")
    ap.add_argument("--slanted-italic", action="store_true",
                    help="use Radon's own slanted cut (11 deg) for the italic instead of upright Radon")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    for weight, cls in WEIGHTS.items():
        upright_src = args.src / f"MonaspiceXe{args.variant}-{weight}.otf"
        radon_cut = weight + "Italic" if args.slanted_italic else weight
        if args.slanted_italic and weight == "Regular":
            radon_cut = "Italic"
        italic_src = args.src / f"MonaspiceRn{args.variant}-{radon_cut}.otf"
        for src, italic in ((upright_src, False), (italic_src, True)):
            font = TTFont(src)
            ps = restyle(font, args.family, weight, cls, italic, version=args.version)
            dest = args.out / f"{ps}.otf"
            font.save(dest)
            print(f"{src.name:44} -> {dest}")


if __name__ == "__main__":
    main()
