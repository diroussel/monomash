"""Shared helpers: restyle a font file so it becomes one member of a new family."""

from fontTools.ttLib import TTFont

RIBBI = {"Regular", "Italic", "Bold", "Bold Italic"}


def restyle(font: TTFont, family: str, weight_name: str, weight_class: int,
            italic: bool, version: str = "1.000", italic_angle: float | None = None) -> str:
    """Rewrite names and style bits. Returns the PostScript name.

    weight_name is e.g. "Regular", "Bold", "Light". Styles outside
    Regular/Italic/Bold/Bold Italic get the weight folded into the legacy family
    name (ID 1) and the real family/style in the typographic names (IDs 16/17).
    """
    style = weight_name if not italic else ("Italic" if weight_name == "Regular" else f"{weight_name} Italic")
    if style in RIBBI:
        legacy_family, legacy_style = family, style
        typo_family = typo_style = None
    else:
        legacy_family = f"{family} {weight_name}"
        legacy_style = "Italic" if italic else "Regular"
        typo_family, typo_style = family, style

    full = f"{family} {style}"
    ps = f"{family.replace(' ', '')}-{style.replace(' ', '')}"

    name = font["name"]
    # Drop IDs we regenerate, plus WWS names (21/22) and variation PS prefix (25).
    name.names = [n for n in name.names if n.nameID not in (1, 2, 3, 4, 6, 16, 17, 21, 22, 25)]
    for nid, value in ((1, legacy_family), (2, legacy_style), (3, f"{version};MNMS;{ps}"),
                       (4, full), (6, ps), (16, typo_family), (17, typo_style)):
        if value is not None:
            name.setName(value, nid, 3, 1, 0x409)
            name.setName(value, nid, 1, 0, 0)

    os2 = font["OS/2"]
    os2.usWeightClass = weight_class
    bold = weight_name == "Bold"
    sel = os2.fsSelection & ~0b1100001  # clear ITALIC, BOLD, REGULAR; keep the rest
    if italic:
        sel |= 1
    if bold:
        sel |= 1 << 5
    if not italic and not bold:
        sel |= 1 << 6
    os2.fsSelection = sel
    font["head"].macStyle = (1 if bold else 0) | (2 if italic else 0)
    if italic_angle is not None:
        font["post"].italicAngle = italic_angle

    if "CFF " in font:
        cff = font["CFF "].cff
        cff.fontNames[0] = ps
        top = cff.topDictIndex[0]
        top.FullName = full
        top.FamilyName = family
        top.Weight = weight_name
    return ps
