"""What has to hold for every weight: one width, every character a terminal needs, joined operators, and letters that never touch."""
from fontTools.ttLib import TTFont
from pathlib import Path
import uharfbuzz as hb
from shapely.geometry import Polygon
from shapely.affinity import translate
from string import ascii_letters, digits

HEIGHTS = {}
GAP = {'Light': 72, 'Regular': 72, 'Medium': 62, 'SemiBold': 52, 'Bold': 42}

def check(path):
    width, style = 532, path.stem.split('-')[1]
    font = TTFont(path)
    cmap = font.getBestCmap()
    assert all(cp in cmap for cp in [*range(32, 127), *range(0x2500, 0x25a0), *range(0xe0b0, 0xe0b4), *map(ord, 'éñüçßøµ€')])
    assert all(font['hmtx'][name][0] == width for name in cmap.values())
    face = hb.Font(hb.Face(path.read_bytes()))
    def shape(s, opts={}):
        b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(face, b, opts)
        assert sum(p.x_advance for p in b.glyph_positions) == width * len(s), s
        return [font.getGlyphName(g.codepoint) for g in b.glyph_infos]
    for op in ['->', '<-', '=>', '==', '!=', '<=', '>=', '::', '..', '...', '..=', '||', '//', '==>', '<->'] + [c * i for c in '─━═' for i in range(2, 17)]:
        assert len(shape(op)) == 1, op
        assert len(shape(op, {'liga': False})) == len(op)
    assert shape('0') != shape('0', {'zero': True})
    assert shape('mi') != shape('mi', {'calt': False})
    def poly(name):
        g = font['glyf'][name]
        k, s = 0, Polygon()
        for i in g.endPtsOfContours:
            s = s.symmetric_difference(Polygon(g.coordinates[k:i + 1]).buffer(0))
            k = i + 1
        return s
    letters = ascii_letters + digits
    forms = {c: poly(cmap[ord(c)]) for c in letters}
    # Every hole is still open: a bold e or 8 must not fill in
    def holes(p): return sum(len(q.interiors) for q in getattr(p, 'geoms', [p]))
    for c, n in dict(a=1, e=1, g=1, o=1, b=1, B=2, R=1, A=1).items(): assert holes(forms[c]) == n, (c, holes(forms[c]))
    assert holes(forms['8']) == 2 and holes(forms['0']) >= 1
    # Every weight stands on the same line and ends at the same height as Regular
    for c in letters:
        _, y0, _, y1 = forms[c].bounds
        low, high = HEIGHTS.setdefault(c, (y0, y1))
        assert abs(y0 - low) <= 9 and abs(y1 - high) <= 9, (style, c, (y0, y1), (low, high))
    gaps = sorted((round(forms[a].distance(translate(forms[b], width))), a + b) for a in letters for b in letters)
    stem = forms['l'].intersection(Polygon([(0, 300), (532, 300), (532, 301), (0, 301)])).area
    print(f'{style:9} {len(cmap)} characters, stem {stem:.0f}, narrowest pair {gaps[0]}')
    assert gaps[0][0] >= GAP[style], gaps[0]
    return stem

want = ['Regular', 'Light', 'Medium', 'SemiBold', 'Bold']
stems = [check(Path(__file__).parent / 'fonts' / f'BlazeMono-{w}.ttf') for w in want]
stems[:2] = stems[1::-1]
assert stems == sorted(stems) and len({round(s) for s in stems}) == 5, stems
