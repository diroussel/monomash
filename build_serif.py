#!/usr/bin/env -S uv run --with fonttools python
"""Monomash Serif: Verily Serif Mono uprights + a cursive monospace italic.

Verily Serif Mono ships a single upright style. This pairs it with the italic
of another *monospace* font, refitted to Verily's cell:

  1. variable sources are pinned to one weight (--wght) to match Verily's colour
  2. every outline, advance and kerning value is scaled so the advance width
     equals Verily's exactly (fontTools scale_upem does the whole font at once)
  3. Verily's vertical metrics are copied over, so lines don't jump when an
     editor switches to the italic
  4. both are renamed into one family

Usage: build_serif.py --italic /path/to/SomeMono-Italic.ttf --tag cascadia
"""

import argparse
from collections import Counter
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.varLib import instancer

from monomash.naming import restyle

FONTS = Path.home() / "Library/Fonts"


def cell_width(font: TTFont) -> int:
    """Most common non-zero advance width."""
    return Counter(a for a, _ in font["hmtx"].metrics.values() if a).most_common(1)[0][0]


def copy_vertical_metrics(src: TTFont, dst: TTFont) -> None:
    for attr in ("sTypoAscender", "sTypoDescender", "sTypoLineGap", "usWinAscent", "usWinDescent"):
        setattr(dst["OS/2"], attr, getattr(src["OS/2"], attr))
    for attr in ("ascent", "descent", "lineGap"):
        setattr(dst["hhea"], attr, getattr(src["hhea"], attr))
    # Same USE_TYPO_METRICS choice as the upright, or apps disagree on line height.
    bit7 = 1 << 7
    dst["OS/2"].fsSelection = (dst["OS/2"].fsSelection & ~bit7) | (src["OS/2"].fsSelection & bit7)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--upright", type=Path, default=FONTS / "VerilySerifMono.otf")
    ap.add_argument("--italic", type=Path, required=True)
    ap.add_argument("--wght", type=float, default=None, help="weight to pin a variable italic to")
    ap.add_argument("--family", default="Monomash Serif")
    ap.add_argument("--tag", default="", help="suffix for family + output dir, to compare candidates side by side")
    ap.add_argument("--out", type=Path, default=Path("dist"))
    args = ap.parse_args()

    family = f"{args.family} {args.tag}".strip()
    out = args.out / family.replace(" ", "")
    out.mkdir(parents=True, exist_ok=True)

    upright = TTFont(args.upright)
    target_upm = upright["head"].unitsPerEm
    target_adv = cell_width(upright)

    italic = TTFont(args.italic)
    if "fvar" in italic:
        axes = {a.axisTag: a.defaultValue for a in italic["fvar"].axes}
        if args.wght is not None:
            axes["wght"] = args.wght
        italic = instancer.instantiateVariableFont(italic, axes, inplace=False)
        print(f"pinned variable italic to {axes}")

    src_upm, src_adv = italic["head"].unitsPerEm, cell_width(italic)
    # scale_upem multiplies everything by new/old; choose "new" so the cell lands on
    # target_adv, then simply declare the result to be target_upm units per em.
    scale_upem(italic, round(src_upm * target_adv / src_adv))
    italic["head"].unitsPerEm = target_upm
    # TrueType hinting programs are written for the original unit grid and are not
    # rescaled; left in, they stretch glyphs vertically wherever hinting is applied.
    for tag in ("fpgm", "prep", "cvt ", "hdmx", "VDMX", "LTSH"):
        if tag in italic:
            del italic[tag]
    if "glyf" in italic:
        for g in italic["glyf"].glyphs.values():
            g.expand(italic["glyf"])
            g.removeHinting()
    hmtx = italic["hmtx"].metrics
    scaled_adv = cell_width(italic)
    for g, (adv, lsb) in hmtx.items():  # absorb rounding so the cell is exact
        if adv and adv % scaled_adv == 0:
            hmtx[g] = (adv // scaled_adv * target_adv, lsb)
    italic["OS/2"].xAvgCharWidth = target_adv
    italic["post"].isFixedPitch = 1
    italic["OS/2"].panose.bProportion = 9
    upright["OS/2"].panose.bProportion = 9  # Verily forgets to say it is monospaced
    copy_vertical_metrics(upright, italic)

    for font, is_italic in ((upright, False), (italic, True)):
        ps = restyle(font, family, "Regular", 400, is_italic)
        ext = "otf" if "CFF " in font or "CFF2" in font else "ttf"
        font.save(out / f"{ps}.{ext}")
        o = font["OS/2"]
        print(f"{out / ps}.{ext}: upm {font['head'].unitsPerEm} cell {cell_width(font)} "
              f"x-height {getattr(o, 'sxHeight', '?')} cap {getattr(o, 'sCapHeight', '?')}")


if __name__ == "__main__":
    main()
