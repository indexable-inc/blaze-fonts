"""The ink of a finished font: its outlines as polygons, for the tests."""
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon

class Flat(BasePen):
    """Follows an outline and turns each curve into short lines."""
    def __init__(self, glyphs): super().__init__(glyphs); self.rings = []
    def _moveTo(self, p): self.rings.append([p])
    def _lineTo(self, p): self.rings[-1].append(p)
    def _qCurveToOne(self, c, p, n=8):
        a = self.rings[-1][-1]
        for t in (i / n for i in range(1, n + 1)): self.rings[-1].append(tuple((1-t)**2 * a[j] + 2*t*(1-t) * c[j] + t*t * p[j] for j in (0, 1)))

def ink(font, name):
    """Where the rings overlap an even number of times there is no ink: that is how a hole is made."""
    pen = Flat(font.getGlyphSet()); font.getGlyphSet()[name].draw(pen); area = Polygon()
    for ring in pen.rings:
        if len(ring) > 2: area = area.symmetric_difference(Polygon(ring).buffer(0))
    return area
