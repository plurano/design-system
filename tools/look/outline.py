"""Text as outlines: a picture never depends on a font being installed."""

from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS = Path(__file__).resolve().parent / "fonts"


def n(v):
    """number with at most one decimal place"""
    s = f"{v:.1f}"
    s = s[:-2] if s.endswith(".0") else s
    return "0" if s == "-0" else s


def pair_tables(font):
    """all pair adjustment tables of the kern feature"""
    if "GPOS" not in font:
        return []
    table = font["GPOS"].table
    features = [f.Feature for f in table.FeatureList.FeatureRecord if f.FeatureTag == "kern"]
    lookups = sorted({i for f in features for i in f.LookupListIndex})
    subs = [getattr(s, "ExtSubTable", s) for i in lookups for s in table.LookupList.Lookup[i].SubTable]
    return [s for s in subs if s.LookupType == 2]


def pair_value(sub, a, b):
    """advance change of the pair in one table, None when the table has no value for it"""
    if sub.Format == 1:
        records = sub.PairSet[sub.Coverage.glyphs.index(a)].PairValueRecord
        values = [r.Value1 for r in records if r.SecondGlyph == b]
        return getattr(values[0], "XAdvance", 0) if values else None
    row = sub.Class1Record[sub.ClassDef1.classDefs.get(a, 0)]
    value = row.Class2Record[sub.ClassDef2.classDefs.get(b, 0)].Value1
    return getattr(value, "XAdvance", 0) or None


class Font:
    """glyph outlines of a font file, so that no picture needs the font installed"""

    def __init__(self, name):
        """open the file and collect its pair adjustment tables"""
        self.font = TTFont(FONTS / name)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm
        self.pairs = pair_tables(self.font)

    def kern(self, a, b):
        """space between two glyphs, in font units"""
        found = (pair_value(s, a, b) for s in self.pairs if a in s.Coverage.glyphs)
        return next((v for v in found if v is not None), 0)

    def bounds(self, glyph):
        """the box a glyph covers, in font units"""
        pen = BoundsPen(self.glyphs)
        self.glyphs[glyph].draw(pen)
        return pen.bounds

    def text(self, text, x, y, size, track=0.0):
        """Path of the text and its right edge; x is where the ink starts, y the base line."""
        k = size / self.upm
        names = [self.cmap[ord(c)] for c in text]
        at, places = 0, []
        for i, g in enumerate(names):
            if i:
                at += self.kern(names[i - 1], g) + track / k
            places.append(at)
            at += self.glyphs[g].width
        left = self.bounds(names[0])[0]
        right = places[-1] + self.bounds(names[-1])[2]
        pen = SVGPathPen(self.glyphs, ntos=n)
        for g, p in zip(names, places, strict=True):
            self.glyphs[g].draw(TransformPen(pen, (k, 0, 0, -k, x + (p - left) * k, y)))
        return pen.getCommands(), x + (right - left) * k

    def depth(self, text, size):
        """how far the ink of the text reaches below its base line"""
        return max(0.0, -min(self.bounds(self.cmap[ord(c)])[1] for c in text if c != " ")) * size / self.upm

    def fit(self, text, width, largest, track=0.0):
        """largest size that keeps the ink inside the width"""
        _, right = self.text(text, 0, 0, 100, track)
        return min(largest, 100 * width / right)
