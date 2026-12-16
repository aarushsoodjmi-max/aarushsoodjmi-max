"""Turn text into SVG outlines so it renders identically everywhere.

GitHub serves README images through a proxy that blocks web fonts, so any <text>
falls back to whatever the viewer has installed. Outlined text never does.
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT_DIR = Path(__file__).parent / "fonts"


def _n(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


class Face:
    def __init__(self, filename):
        self.font = TTFont(FONT_DIR / filename)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm
        self.hmtx = self.font["hmtx"]

    def _glyph(self, ch):
        name = self.cmap.get(ord(ch)) or self.cmap.get(ord("?"))
        return name

    def width(self, text, size, ls=0.0):
        sc = size / self.upm
        return sum(self.hmtx[self._glyph(c)][0] * sc + ls for c in text) - (ls if text else 0)

    def path(self, text, size, x, y, ls=0.0, anchor="start"):
        """SVG path data for `text` with baseline at y."""
        if anchor == "middle":
            x -= self.width(text, size, ls) / 2
        elif anchor == "end":
            x -= self.width(text, size, ls)
        sc = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=_n)
        cx = x
        for ch in text:
            name = self._glyph(ch)
            self.glyphs[name].draw(TransformPen(pen, (sc, 0, 0, -sc, cx, y)))
            cx += self.hmtx[name][0] * sc + ls
        return pen.getCommands()


INTER = Face("inter-latin-400-normal.woff")
INTER_BOLD = Face("inter-latin-800-normal.woff")
MONO = Face("jetbrains-mono-latin-400-normal.woff")


def text(face, s, size, x, y, fill, ls=0.0, anchor="start", extra=""):
    d = face.path(s, size, x, y, ls, anchor)
    return f'<path d="{d}" fill="{fill}" {extra}/>'
