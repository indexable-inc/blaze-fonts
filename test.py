"""What has to hold for every weight. Mono: one width, joined operators, all signs of a terminal.
Sans and Serif: heights as in Mono, open holes, smooth curves, no letters that touch, and everything that mathematics needs."""
import json, os, re, shutil, tempfile
from math import atan2, degrees
from pathlib import Path
from string import ascii_letters, digits
from subprocess import run
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from shapely.affinity import translate
from shapely.geometry import Polygon
from ink import ink

FONTS = Path(__file__).resolve().parent / 'fonts'
WEIGHTS = ['Light', 'Regular', 'Medium', 'SemiBold', 'Bold']

HEIGHTS = {}
GAP = {'Light': 72, 'Regular': 72, 'Medium': 62, 'SemiBold': 52, 'Bold': 42}

def holes(p): return sum(len(q.interiors) for q in getattr(p, 'geoms', [p]))

def mono(path):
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
    letters = ascii_letters + digits
    forms = {c: ink(font, cmap[ord(c)]) for c in letters}
    # Every hole is still open: a bold e or 8 must not fill in
    for c, n in dict(a=1, e=1, g=1, o=1, b=1, B=2, R=1, A=1).items(): assert holes(forms[c]) == n, (c, holes(forms[c]))
    assert holes(forms['8']) == 2 and holes(forms['0']) >= 1
    # Every weight stands on the same line and ends at the same height as Regular
    for c in letters:
        _, y0, _, y1 = forms[c].bounds
        low, high = HEIGHTS.setdefault(c, (y0, y1))
        assert abs(y0 - low) <= 9 and abs(y1 - high) <= 9, (style, c, (y0, y1), (low, high))
    gaps = sorted((round(forms[a].distance(translate(forms[b], width))), a + b) for a in letters for b in letters)
    stem = forms['l'].intersection(Polygon([(0, 300), (532, 300), (532, 301), (0, 301)])).area
    print(f'Mono {style:9} {len(cmap)} characters, stem {stem:.0f}, narrowest pair {gaps[0]}')
    assert gaps[0][0] >= GAP[style], gaps[0]
    return stem

# ---- Sans and Serif

GREEK = 'αβγδεζηθικλμνξοπρςστυφχψωΓΔΘΛΞΠΣΦΨΩϑϕϵ'
SIGNS = '+−×·÷±=≠≈≡≤≥<>∈∉⊂⊆∪∩∧∨¬∀∃→←↔⇒⇔↦⟶∞∂∇∑∏∫∮√⊗⊕∘⋅⊢⊨⊤⊥ℝℕℤℚℂℎ⟨⟩‖|()[]{}⏞⏟⌊⌋⌈⌉′″‴ℓℏ∅∝∓∣∥≪≫≺≻⇐⟹⟺↪↑↓∖∴‰…–—€£¥§¶†™©®°'
SMALL = '⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉'
ITALIC = [c for c in [*range(0x1d434, 0x1d468), *range(0x1d6e2, 0x1d71c)] if c != 0x1d455]      # the italic h is U+210E
HOLES = dict(a=1, b=1, d=1, e=1, g=1, o=1, p=1, q=1, A=1, B=2, D=1, O=1, P=1, Q=1, R=1) | {'0': 1, '4': 1, '6': 1, '8': 2, '9': 1, 'θ': 2, 'φ': 1, 'β': 1, 'ϑ': 1, 'Φ': 2, 'Θ': 1, '&': 2, '@': 1, 'æ': 2, 'ø': 2, '%': 2, 'ℓ': 1}
MONO = {}
def height(font, c): _, y0, _, y1 = ink(font, font.getBestCmap()[ord(c)]).bounds; em = font['head'].unitsPerEm; return y0 * 1000 / em, y1 * 1000 / em

def corners(font, name):
    """The angles by which an outline turns at the points where two curves meet."""
    g = font['glyf'][name]; k = 0
    for end in g.endPtsOfContours:
        P, on = g.coordinates[k:end + 1], g.flags[k:end + 1]; k = end + 1
        for i in range(len(P)):
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
            if on[i] & 1: t = atan2(c[1] - b[1], c[0] - b[0]) - atan2(b[1] - a[1], b[0] - a[0]); yield abs((degrees(t) + 180) % 360 - 180)

def text(path):
    family, style = path.stem[5:].split('-'); font = TTFont(path); cmap = font.getBestCmap(); em = font['head'].unitsPerEm
    if not MONO:
        m = TTFont(FONTS / 'BlazeMono-Regular.ttf')
        MONO.update({c: height(m, c) for c in 'zuHE'}); MONO['all'] = [c for c in m.getBestCmap() if not (0x2500 <= c < 0x25a0 or 0xe000 <= c < 0xf000)]
    missing = [chr(c) for c in {*MONO['all'], *map(ord, GREEK + SIGNS + SMALL), *ITALIC, *range(0x1d400, 0x1d434)} if c not in cmap]
    assert not missing, missing
    for c in 'zuHE': assert all(abs(a - b) <= 6 for a, b in zip(height(font, c), MONO[c])), (c, height(font, c), MONO[c])
    letters = ascii_letters + digits
    forms = {c: ink(font, cmap[ord(c)]) for c in {*letters, *HOLES}}
    for c in letters:            # the dots of i and j and the tail of Q grow with the weight
        _, y0, _, y1 = forms[c].bounds; low, high = HEIGHTS.setdefault(family + c, (y0, y1))
        assert (c == 'Q' or abs(y0 - low) <= .009 * em) and (c in 'ij' or abs(y1 - high) <= .009 * em), (family, style, c, (y0, y1), (low, high))
    for c, n in HOLES.items(): assert holes(forms[c]) == n, (family, style, c, holes(forms[c]))
    # An o has no corner anywhere, and is made of curves
    for c in 'oO0': assert max(corners(font, cmap[ord(c)])) < 4, (style, c, max(corners(font, cmap[ord(c)])))
    for c in 'abcdeghmnopqrstuOCGSQDBPRJU': assert any(not f & 1 for f in font['glyf'][cmap[ord(c)]].flags), c
    # No two letters touch, with the kerning that a program applies
    face = hb.Font(hb.Face(path.read_bytes()))
    def shape(s, opts={}):
        b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(face, b, opts)
        return [(font.getGlyphName(i.codepoint), p.x_advance) for i, p in zip(b.glyph_infos, b.glyph_positions)]
    gaps = sorted((round(forms[a].distance(translate(forms[b], shape(a + b)[0][1])) * 1000 / em), a + b) for a in letters for b in letters)
    assert gaps[0][0] >= NARROW[family], gaps[:9]
    assert shape('AV')[0][1] < shape('AH')[0][1] and shape('To')[0][1] < shape('Th')[0][1]
    assert len({a for _, a in shape(digits, {'tnum': True})}) == 1 and shape('0') != shape('0', {'zero': True})
    assert shape('2', {'sups': True})[0][0] == cmap[ord('²')] and shape('2', {'subs': True})[0][0] == cmap[ord('₂')]
    assert path.with_suffix('.woff2').stat().st_size < 60_000
    mathematics(font, cmap)
    stem = forms['l'].intersection(Polygon([(-99, 600), (999, 600), (999, 601), (-99, 601)])).area
    print(f'{family} {style:9} {len(cmap)} characters, stem {stem * 1000 / em:.0f}, narrowest pair {gaps[0]}')
    return stem
NARROW = {'Sans': 28, 'Serif': 20}        # thousandths of the size

def mathematics(font, cmap):
    m = font['MATH'].table; k = m.MathConstants
    zero = [n for n, v in vars(k).items() if (v.Value if hasattr(v, 'Value') else v) == 0]
    assert not zero, ('these constants are 0', zero)
    info = m.MathGlyphInfo; slanted = dict(zip(info.MathItalicsCorrectionInfo.Coverage.glyphs, info.MathItalicsCorrectionInfo.ItalicsCorrection))
    assert slanted[cmap[0x1d453]].Value > 0 and slanted[cmap[ord('∫')]].Value > 0
    tops = set(info.MathTopAccentAttachment.TopAccentCoverage.glyphs); assert all(cmap[c] in tops for c in ITALIC)
    v = m.MathVariants
    for signs, cover, builds, side in (('()[]{}|‖⟨⟩√∑∏∫⌊⌋⌈⌉', v.VertGlyphCoverage, v.VertGlyphConstruction, 1), ('→←⟶⏞⏟', v.HorizGlyphCoverage, v.HorizGlyphConstruction, 0)):
        table = dict(zip(cover.glyphs, builds))
        for c in signs:
            b = table[cmap[ord(c)]]; sizes = [r.AdvanceMeasurement for r in b.MathGlyphVariantRecord]
            assert len(sizes) > side and sizes == sorted(sizes), (c, sizes)
            if c in '()[]{}|‖√→⟶⏞⏟': assert any(p.PartFlags & 1 for p in b.GlyphAssembly.PartRecords), (c, 'cannot grow without end')

# ---- The browser: it has to stretch a bracket and put the limits of a sum above and below

PAGE = """<!doctype html><meta charset="utf-8"><style>@font-face{font-family:T;src:url(%s)}math{font:40px T}</style>
<math display="block"><mrow id="r"><mo id="b">(</mo><mspace height="150px" depth="150px" width="9px"/><mo>)</mo></mrow>
<munderover><mo id="s">∑</mo><mi id="u">k</mi><mi id="o">n</mi></munderover><mi id="x">x</mi></math><math><mo id="t">∑</mo><mo id="p" stretchy="false">(</mo></math>
<script>document.fonts.load('40px T').then(f=>{const r={font:f.length};for(const e of document.querySelectorAll('[id]')){const q=e.getBoundingClientRect();r[e.id]=[q.left,q.top,q.right,q.bottom]}
document.body.append('RESULT'+JSON.stringify(r)+'END')})</script>"""

def chrome(path):
    program = next(filter(None, [*map(shutil.which, ('google-chrome', 'chromium', 'chrome')), *(p for p in ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'] if os.path.exists(p))]), None)
    if not program:
        assert not os.environ.get('CI'), 'no Chrome here'
        return print('No Chrome here: the test of mathematics in a browser did not run')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        page = Path(d, 'page.html'); page.write_text(PAGE % path.as_uri())
        out = run([program, '--headless=new', '--no-sandbox', '--disable-gpu', '--no-first-run', '--allow-file-access-from-files', f'--user-data-dir={d}/user', '--virtual-time-budget=5000', '--dump-dom', page.as_uri()], capture_output=True, text=True, timeout=90).stdout
    assert 'RESULT{' in out, out
    r = json.loads(re.search(r'RESULT(\{.*?\})END', out)[1])
    tall = lambda q: q[3] - q[1]
    middle = lambda q: (q[0] + q[2]) / 2
    assert r['font'] == 1
    assert tall(r['b']) >= 280 and tall(r['p']) < 80, ('the bracket did not grow', r)
    assert r['b'][2] - r['b'][0] < 40, ('the bracket got wide', r)
    assert r['o'][3] <= r['s'][1] + 9 and r['u'][1] >= r['s'][3] - 9 and all(abs(middle(r[q]) - middle(r['s'])) < 9 for q in 'uo'), ('the limits are not above and below the sum', r)
    print(path.stem, 'in Chrome: the bracket is', round(tall(r['b'])), 'px high, the limits stand above and below the sum')

if __name__ == '__main__':
    for family, check in (('Mono', mono), ('Sans', text), ('Serif', text)):
        # Regular comes first, since the others are compared with it
        stems = {w: check(FONTS / f'Blaze{family}-{w}.ttf') for w in ['Regular', *(w for w in WEIGHTS if w != 'Regular')]}
        stems = [stems[w] for w in WEIGHTS]; assert stems == sorted(stems) and len({round(s) for s in stems}) == 5, stems
    for family in ('Sans', 'Serif'): chrome(FONTS / f'Blaze{family}-Regular.woff2')
