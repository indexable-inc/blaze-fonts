"""python same.py A B: the fonts in two folders draw the same. Bytes may differ, since processors round the last digit differently."""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from shapely.geometry import Polygon

def ink(font, name):
    g, k, s = font['glyf'][name], 0, Polygon()
    if g.numberOfContours < 1: return s
    for i in g.endPtsOfContours:
        s = s.symmetric_difference(Polygon(g.coordinates[k:i + 1]).buffer(0)); k = i + 1
    return s

a, b = map(Path, sys.argv[1:3])
names = sorted(p.name for p in a.glob('*.*'))
assert names and names == sorted(p.name for p in b.glob('*.*')), 'not the same files'
for name in names:
    x, y = TTFont(a / name), TTFont(b / name)
    assert x.getBestCmap() == y.getBestCmap() and x.getGlyphOrder() == y.getGlyphOrder(), name
    assert x['GSUB'].compile(x) == y['GSUB'].compile(y), name
    worst = max((ink(x, g).symmetric_difference(ink(y, g)).area, g) for g in x.getGlyphOrder())
    assert all(x['hmtx'][g][0] == y['hmtx'][g][0] for g in x.getGlyphOrder()), name
    print(name, 'largest difference', round(worst[0]), 'square units of 718200, in', worst[1])
    assert worst[0] < 700, (name, worst)
