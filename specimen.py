#!/usr/bin/env -S uv run --with pillow python
"""Render dist/specimen-*.png: each family's upright and italic interleaved at the same size."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SIZE = 30
LINES = [
    ("R", "fn handle(req: &Request) -> Result<Json, Error> {"),
    ("I", "    // quickly: the five boxing wizards jump, lazily"),
    ("R", "    let width = illegal1 + O0o * 0.5; // mm ww ii ll"),
    ("I", "    let width = illegal1 + O0o * 0.5; // mm ww ii ll"),
    ("R", "    ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz"),
    ("I", "    ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz"),
    ("R", "|---------|---------|---------|---------|---------|"),
    ("I", "|---------|---------|---------|---------|---------|"),
]

def find(d: Path, style: str) -> Path:
    return next(p for p in d.iterdir() if p.stem.endswith("-" + style))

for d in sorted(p for p in Path("dist").iterdir() if p.is_dir()):
    fonts = {"R": ImageFont.truetype(find(d, "Regular"), SIZE), "I": ImageFont.truetype(find(d, "Italic"), SIZE)}
    lh = int(SIZE * 1.5)
    img = Image.new("RGB", (1060, lh * (len(LINES) + 1) + 20), "#fdfcf8")
    draw = ImageDraw.Draw(img)
    draw.text((20, 8), d.name, font=ImageFont.truetype(find(d, "Regular"), 18), fill="#a04020")
    for i, (style, text) in enumerate(LINES):
        draw.text((20, 14 + lh * (i + 1)), text, font=fonts[style], fill="#1a1a1a" if style == "R" else "#234a7a")
    img.save(f"dist/specimen-{d.name}.png")
    print(f"dist/specimen-{d.name}.png")
