#!/usr/bin/env python3
"""Post-process Mermaid SVGs: fixed width/height so <img> shows them at natural size.

Mermaid writes width="100%" and a max-width style, which as an <img> makes
every diagram stretch to the column, tall ones included.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT_RE = re.compile(r"<svg\b[^>]*>", re.S)
VIEWBOX_RE = re.compile(r'viewBox="\s*[-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)\s*"')


def fix(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    m = ROOT_RE.search(text)
    if not m:
        raise SystemExit(f"{path}: no <svg> root")
    root = m.group(0)
    vb = VIEWBOX_RE.search(root)
    if not vb:
        raise SystemExit(f"{path}: no viewBox")
    w, h = round(float(vb.group(1))), round(float(vb.group(2)))
    new = re.sub(r'\s(width|height)="[^"]*"', "", root)
    new = re.sub(r"max-width:\s*[\d.]+px;?\s*", "", new)
    new = new.replace("<svg", f'<svg width="{w}" height="{h}"', 1)
    text = text.replace(root, new, 1)
    # With htmlLabels off, Mermaid escapes the "#quot;" entity twice.
    text = text.replace("&amp;quot;", "&quot;")
    path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        fix(Path(arg))
