"""python same.py A B: the fonts in two folders draw the same. Bytes may differ, since processors round the last digit differently."""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from ink import ink

a, b = map(Path, sys.argv[1:3])
names = sorted(p.name for p in a.glob('*.ttf'))
assert names and names == sorted(p.name for p in b.glob('*.ttf')), 'not the same files'
assert all((d / n).with_suffix('.woff2').exists() for d in (a, b) for n in names), 'a woff2 file is missing'
for name in names:
    x, y = TTFont(a / name), TTFont(b / name)
    em, one = x['head'].unitsPerEm, 0 if 'Mono' in name else 1       # the spacing of Sans and Serif is measured, so it may round differently
    assert x.getBestCmap() == y.getBestCmap() and x.getGlyphOrder() == y.getGlyphOrder(), name
    assert x['GSUB'].compile(x) == y['GSUB'].compile(y), name
    assert all(abs(x['hmtx'][g][0] - y['hmtx'][g][0]) <= one for g in x.getGlyphOrder()), name
    worst = max((ink(x, g).symmetric_difference(ink(y, g)).area * 1e6 / em**2, g) for g in x.getGlyphOrder())
    print(name, 'largest difference', round(worst[0]), 'millionths of a square em, in', worst[1])
    assert worst[0] < 700, (name, worst)
