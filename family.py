"""Puts one weight of Blaze Sans or Blaze Serif together: glyphs, spacing, kerning, features and files."""
import unicodedata
from array import array
from pathlib import Path
import numpy as np
from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen
import accents, maths, signs, spacing
from accents import MARKS, BELOW, composed
from greek import SAME
from letters import Hand, LETTERS, slashed, X, CAP, ASC, FIG
from pen import SCALE, UPM, draw
from signs import SIGNS, OP
from styles import WEIGHTS, style, small

ASCENT, DESCENT = 1000, -350            # the same line as Blaze Mono
UP = 1.0                                # scale of the advance of the space

class Glyph:
    """advance and dx are in drawing units; dx moves the drawing to its place."""
    def __init__(self, ink=None, advance=None, dx=0, base=None, mark=None, at=(0, 0)):
        self.ink, self.advance, self.dx, self.base, self.mark, self.at = ink, advance, dx, base, mark, at

def name_of(c): n = ord(c) if isinstance(c, str) else c; return f'uni{n:04X}' if n < 0x10000 else f'u{n:X}'

def is_mark(c): return unicodedata.category(c) == 'Mn'

class Family:
    def __init__(self, family, weight):
        self.s, self.family, self.weight = style(family, weight), family, weight
        self.glyphs, self.cmap = {'.notdef': self.notdef()}, {}
        self.italics, self.tops, self.shapes = {}, {}, set()
        self.grown = {True: {}, False: {}}
        self.letters(); self.accented(); self.figures(); self.mathematics()

    def notdef(self):
        p = Hand(self.s); p.box(60, 0, 480, CAP); q = Hand(self.s); q.box(110, 50, 430, CAP - 50); return Glyph(p.cut(q).ink(), 540)

    # ---- Drawing one glyph and giving it its place
    def space(self, ink, c='', slant=0, advance=None, s=None, k=1):
        s = s or self.s
        if advance is not None: return Glyph(ink, advance)
        if c.isupper() or c.isdigit(): side, high = (s.side_caps if c.isupper() else s.side * .92), CAP
        elif c.isalpha(): side, high = s.side, X
        else: side, high = s.side, CAP
        kind = unicodedata.category(c) if c else ''
        if kind in ('Ps', 'Pe', 'Pi', 'Pf'):         # brackets and quotes: more white outside than inside
            x0, _, x1, _ = ink.bounds; out, in_ = s.side * .84, s.side * .58
            l, r = (out, in_) if kind in ('Ps', 'Pi') else (in_, out)
            return Glyph(ink, x1 - x0 + l + r, l - x0)
        low = 0 if c.isalnum() else ink.bounds[1]
        if not c.isalnum(): high = ink.bounds[3]
        x0, l, x1, r = spacing.bearings(ink, side, high * k, slant, low)
        return Glyph(ink, x1 - x0 + l + r, l - x0 - slant * X * .5)

    def drawing(self, f, c='', slant=0, s=None):
        p = Hand(s or self.s, slant, c.isupper()); advance = f(p)
        return self.space(p.ink(), c, slant, advance if isinstance(advance, (int, float)) else None, s)

    def put(self, name, glyph, *codes):
        self.glyphs[name] = glyph
        for c in codes: self.cmap[ord(c) if isinstance(c, str) else c] = name
        return glyph

    def letters(self):
        self.put('space', Glyph(None, self.s.space), ' ', '\u00a0')
        for n, w in ((0x2002, 500), (0x2003, 1000), (0x2009, 170), (0x200a, 80), (0x202f, 170), (0x205f, 222), (0x2007, OP), (0x2061, 0), (0x2062, 0), (0x2063, 0), (0x200b, 0)): self.put(name_of(n), Glyph(None, w), n)
        for c, f in LETTERS.items(): self.put(name_of(c), self.drawing(f, c), c)
        for c, old in SAME.items(): self.cmap[ord(c)] = name_of(old)
        self.cmap[0xb5] = name_of('μ'); self.cmap[0x2126] = name_of('Ω'); self.cmap[0x2206] = name_of('Δ'); self.cmap[0x212a] = name_of('K')
        done = {}
        for c, f in SIGNS.items():
            if f in done: self.cmap[ord(c)] = done[f]; continue
            done[f] = name_of(c); self.put(name_of(c), self.drawing(f, c), c)

    def accented(self):
        for c, f in MARKS.items():
            p = Hand(self.s); f(p); self.put(name_of(c), Glyph(p.ink(), 0), c)
        for c, m in zip('´¨ˆ˜¯˘˙˚˝¸˛ˇ‾', '\u0301\u0308\u0302\u0303\u0304\u0306\u0307\u030a\u030b\u0327\u0328\u030c\u0305'):
            g = self.glyphs[name_of(m)]; x0, _, x1, _ = g.ink.bounds; self.put(name_of(c), Glyph(g.ink, x1 - x0 + 80, 40 - x0), c)
        for c, base, m in composed():
            b = self.glyphs[name_of('ı' if base == 'i' and m not in BELOW else base)]
            x0, y0, x1, y1 = b.ink.bounds; x = (x0 + x1) / 2
            if m == '\u0328': x = x1 - 120 if base not in 'eE' else x1 - 170
            if m == '\u0327' and base in 'Tt': x = x
            y = 0 if m in BELOW or base.islower() else CAP - X - 16
            self.put(name_of(c), Glyph(None, b.advance, base=name_of('ı' if base == 'i' and m not in BELOW else base), mark=name_of(m), at=(x + b.dx, y)), c)

    def figures(self):
        """Digits of one width, the zero with a stroke, and small digits above and below."""
        self.put('zero.slash', self.drawing(slashed, '0'))
        for c in '0123456789':
            g = self.glyphs[name_of(c)]; self.put(name_of(c) + '.tnum', self.narrow(g))
        self.put('zero.slash.tnum', self.narrow(self.glyphs['zero.slash']))
        s = small(self.s); k = .6
        low = dict(zip('0123456789+−=()n', '₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₙ')); high = dict(zip('0123456789+−=()ni', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ'))
        for c, up in high.items():
            p = Hand(s); advance = (LETTERS | SIGNS)[c](p); g = self.space(p.ink(), c, 0, advance, s)
            for code, y in ((up, FIG - FIG*k), (low.get(c), -130)):
                if not code: continue
                q = Hand(self.s).add(g.ink, g.dx * k, y, k); self.put(name_of(code), Glyph(q.ink(), g.advance * k), code)
        for c, a, b in (('½', '1', '2'), ('¼', '1', '4'), ('¾', '3', '4'), ('⅓', '1', '3'), ('⅔', '2', '3')):
            q = Hand(self.s); x, y = self.glyphs[name_of(high[a])], self.glyphs[name_of(low[b])]; bar = self.glyphs[name_of('⁄')]
            w = x.advance - 24; q.add(x.ink); q.add(bar.ink, w); q.add(y.ink, w + bar.advance - 24, 130); self.put(name_of(c), Glyph(q.ink(), w + bar.advance - 24 + y.advance), c)

    def narrow(self, g):
        x0, _, x1, _ = g.ink.bounds; name = next(n for n, h in self.glyphs.items() if h is g)
        return Glyph(g.ink, OP, base=name, at=((OP - (x1 - x0)) / 2 - x0 - g.dx, 0), dx=(OP - (x1 - x0)) / 2 - x0)

    # ---- Mathematics
    def mathematics(self):
        table = LETTERS | maths.ITALIC | {c: LETTERS[o] for c, o in SAME.items()} | {'∇': SIGNS['∇'], '∂': SIGNS['∂'], 'ϰ': maths.ITALIC.get('κ', LETTERS['κ']), 'ν': maths.ITALIC['ν']}
        k = self.s.slant
        for code, c in maths.italics():
            p = Hand(self.s, k, c.isupper()); table[c](p); ink = p.ink(); g = self.put(name_of(code), self.space(ink, c, k), code); n = name_of(code)
            g.advance = max(g.advance, ink.bounds[2] + g.dx - 24)        # a renderer does not kern f and (
            over = ink.bounds[2] + g.dx - g.advance
            self.italics[n] = max(0, over + self.s.side * .45)
            top = ink.bounds[3]; upright = Hand(self.s, 0, c.isupper()); table[c](upright); x0, _, x1, _ = upright.ink().bounds
            self.tops[n] = (x0 + x1) / 2 + g.dx + k * min(top, CAP) * .96
        bold = style(self.family, 'Bold')
        for code, c in maths.bolds():
            if self.weight == 'Bold': self.cmap[code] = name_of(c); continue
            self.put(name_of(code), self.drawing(LETTERS[c], c, s=bold), code)
        for vertical, signs_ in ((True, maths.VERTICAL), (False, maths.HORIZONTAL)):
            for c, (f, sizes, parts) in signs_.items():
                name = self.cmap[ord(c)]
                if name in self.grown[vertical]: continue
                bigger = []
                for i, h in enumerate(sizes, 1):
                    p = Hand(self.s); advance = f(p, h); n = f'{name}.{"vh"[not vertical]}{i}'; ink = p.ink()
                    if vertical: g = self.space(ink, c, 0, advance)
                    else: x0, _, x1, _ = ink.bounds; g = Glyph(ink, x1 - x0, -x0)
                    self.put(n, g); bigger.append(n)
                    if vertical: self.shapes.add(n)
                    if c in '∫∬∭∮': self.italics[n] = .16 * h
                joined = []
                for i, (part, a, b, again) in enumerate(parts or ()):
                    p = Hand(self.s); w = part(p); n = f'{name}.p{i}'
                    twin = next((m for q, m in joined_by if q == part), None) if (joined_by := getattr(self, '_twins', [])) else None
                    if twin: n = twin
                    else: self.put(n, Glyph(p.ink(), w)); self._twins = [*joined_by, (part, n)]
                    joined.append((n, a, b, again))
                self.grown[vertical][name] = bigger, joined
        for c in '∫∬∭∮': self.italics[name_of(c)] = 90
        for n, g in self.glyphs.items():
            if g.ink is not None and n not in self.tops and g.advance: x0, _, x1, _ = g.ink.bounds; self.tops[n] = (x0 + x1) / 2 + g.dx if n[:3] == 'uni' else g.advance / 2

    # ---- Kerning, by classes of letters with the same shape
    def kerning(self):
        groups = {c: [name_of(c)] for c in [*'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz', *'.,:;-–\'"‘’“”()[]{}/!?&*', *'0123456789', *'æøœßłŁØÞþðđ', *'αβγδεζηθικλμπρςστυφχψωΓΔΘΛΣΦΨΩ']}
        for c, base, _ in composed():
            groups.setdefault(base + 'accent', []).append(name_of(c))
        side = {}
        for k, names in groups.items():
            shapes = [self.solid(n) for n in names]
            side[k] = spacing.Side(shapes)
        want = 2 * self.s.side + (2 * self.s.slab * .8 if self.s.serif else 0); least = self.s.least
        rules, pairs = [], 0
        kind = lambda k: 'digit' if k[0].isdigit() else 'upper' if k[0].isupper() else 'lower' if k[0].isalpha() else 'sign'
        for i, a in enumerate(side):
            for j, b in enumerate(side):
                x, y = kind(a), kind(b)
                if x == y == 'sign' or 'digit' in (x, y) and x != y and 'sign' not in (x, y): continue
                move = spacing.kern(side[a], side[b], want, least, strength=.42 if x == y == 'lower' else .5 if x == y == 'digit' else .62)
                if x == y == 'digit': move = min(move, 0) * .6
                move = max(move, -130)
                limit = 14 if x == y == 'lower' else 10
                if abs(move) < limit: continue
                rules.append(f'pos @L{i} @R{j} {round(move * SCALE / 4) * 4};'); pairs += 1
        head = ' '.join(f'@L{i} = [{" ".join(n)}]; @R{i} = [{" ".join(n)}];' for i, n in enumerate(groups.values()))
        self.pairs = pairs
        return head + ' feature kern { ' + ' '.join(rules) + ' } kern;'

    def solid(self, n):
        """The glyph as one shape, marks included."""
        g = self.glyphs[n]
        if g.base is None or g.mark is None: return g
        b = self.glyphs[g.base]; p = Hand(self.s); p.add(b.ink, b.dx); p.add(self.glyphs[g.mark].ink, *g.at)
        return Glyph(p.ink(), g.advance)

    def features(self):
        n = name_of; d = '0123456789'
        sub = lambda pairs: ' '.join(f'sub {a} by {b};' for a, b in pairs)
        up, low = '⁰¹²³⁴⁵⁶⁷⁸⁹', '₀₁₂₃₄₅₆₇₈₉'
        return f"""
        feature zero {{ sub {n('0')} by zero.slash; sub {n('0')}.tnum by zero.slash.tnum; }} zero;
        feature tnum {{ {sub((n(c), n(c) + '.tnum') for c in d)} sub zero.slash by zero.slash.tnum; }} tnum;
        feature sups {{ {sub((n(a), n(b)) for a, b in zip(d, up))} }} sups;
        feature subs {{ {sub((n(a), n(b)) for a, b in zip(d, low))} }} subs;
        feature sinf {{ {sub((n(a), n(b)) for a, b in zip(d, low))} }} sinf;
        feature dtls {{ {sub([(n('i'), n('ı')), (n('j'), n('ȷ')), (n(0x1d456), n(0x1d6a4)), (n(0x1d457), n(0x1d6a5))])} }} dtls;
        """ + self.kerning()

    # ---- The files
    def build(self):
        s, G = self.s, self.glyphs
        order = list(G); font = FontBuilder(UPM, isTTF=True); u = lambda v: round(v * SCALE)
        font.setupGlyphOrder(order); font.setupCharacterMap(self.cmap)
        drawn, metrics = {}, {}
        def outline(n):
            g = G[n]; pen = TTGlyphPen(drawn)
            if g.base:
                if g.base not in drawn: outline(g.base)
                pen.addComponent(g.base, (1, 0, 0, 1, u(g.at[0]) if g.mark is None else 0, 0))
                if g.mark: pen.addComponent(g.mark, (1, 0, 0, 1, u(g.at[0]), u(g.at[1])))
            elif g.ink is not None:
                from shapely.affinity import translate
                draw(translate(g.ink, round(g.dx * SCALE) / SCALE), pen)
            drawn[n] = pen.glyph()
        for n in order:
            if n not in drawn: outline(n)
        font.setupGlyf({n: drawn[n] for n in order})
        glyf = font.font['glyf']
        for n in order:
            glyf[n].recalcBounds(glyf); metrics[n] = u(G[n].advance), getattr(glyf[n], 'xMin', 0) if glyf[n].numberOfContours else 0
        font.setupHorizontalMetrics(metrics)
        font.setupHorizontalHeader(ascent=u(ASCENT), descent=u(DESCENT))
        family, plain, w = f'Blaze {self.family}', self.weight in ('Regular', 'Bold'), self.weight
        ps = f'Blaze{self.family}-{w}'
        names = dict(familyName=family if plain else f'{family} {w}', styleName=w if plain else 'Regular', uniqueFontIdentifier=f'{ps}-1.0', fullName=f'{family} {w}', version='Version 1.000', psName=ps)
        if not plain: names |= dict(typographicFamily=family, typographicSubfamily=w)
        font.setupNameTable(names)
        font.setupOS2(sTypoAscender=u(ASCENT), sTypoDescender=u(DESCENT), sTypoLineGap=0, usWinAscent=u(ASCENT), usWinDescent=-u(DESCENT), version=4, sxHeight=u(X), sCapHeight=u(CAP), usWeightClass=WEIGHTS[w],
            fsSelection=0xC0 if w == 'Regular' else 0xA0 if w == 'Bold' else 0x80, ySuperscriptXSize=u(600), ySuperscriptYSize=u(600), ySuperscriptYOffset=u(280), ySubscriptXSize=u(600), ySubscriptYSize=u(600), ySubscriptYOffset=u(130),
            yStrikeoutSize=u(s.H), yStrikeoutPosition=u(X * .55))
        f = font.font
        font.setupPost(underlinePosition=u(-110), underlineThickness=u(s.H * .9)); font.setupMaxp()
        addOpenTypeFeaturesFromString(f, 'languagesystem DFLT dflt; languagesystem latn dflt; languagesystem grek dflt; languagesystem math dflt;' + self.features())
        maths.add_table(f, s, G, self.grown, self.italics, self.tops, self.shapes)
        f['head'].fontRevision = 1.0; f['head'].macStyle = int(w == 'Bold'); f['head'].flags |= 8
        f['OS/2'].recalcAvgCharWidth(f); f['OS/2'].recalcUnicodeRanges(f)
        f.recalcTimestamp = False; f['head'].created = f['head'].modified = 3849292800
        return f

def save(family, weight, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    f = Family(family, weight).build(); stem = out / f'Blaze{family}-{weight}'
    f.save(f'{stem}.ttf')
    f['post'].formatType = 3.0; f.flavor = 'woff2'; f.save(f'{stem}.woff2')      # a page needs no glyph names
    return f
