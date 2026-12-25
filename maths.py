"""Mathematics: the italic letters, signs that grow, and the MATH table that tells a renderer how to use them."""
import math
from fontTools.otlLib.builder import buildMathTable
from letters import Hand, LETTERS, bowl, X, CAP, ASC, DESC
from greek import tail
from accents import roof, swing, LOW, HIGH
import signs
from signs import AXIS, SIGNS, head, arrow, double_arrow
from pen import SCALE, UPM

# ---- Italic letters: the upright drawings, leaned before they get their thickness, and a few of their own
ITALIC = {}
def italic(c):
    def keep(f): ITALIC[c] = f; return f
    return keep
@italic('a')
def _(p):
    w = p.w(470); x = w - p.V/2; bowl(p, x, 0); p.stem(x, 0, X)
@italic('f')
def _(p):
    V, H = p.V, p.H; x = 150 + V/2; r = 128
    p.stroke([(x - r - 40, DESC - p.o + H/2, 'r'), (x - r + 8, DESC - p.o + H/2, 'r'), (x, DESC + 176, 'u'), (x, ASC - 170, 'u'), (x + r, ASC + p.o - H/2, 'r'), (x + r + 46, ASC + p.o - H/2, 'r')])
    p.bar(X - H*.47, x - V/2 - 88, x + V/2 + 118, H*.94)
@italic('l')
def _(p): tail(p, p.V/2, ASC, 84, 30)
@italic('ν')
def _(p):
    w = p.w(420); V = p.V
    p.stem(V/2, 0, X); p.stroke([(V*.4, V*.36, 32, .8), (w - V/2, X*.72, 'u'), (w - V/2, X, 'u')], clip=(0, X))

LATIN = [chr(c) for c in (*range(65, 91), *range(97, 123))]
GREEK = 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡϴΣΤΥΦΧΨΩ∇αβγδεζηθικλμνξοπρςστυφχψω∂ϵϑϰϕϱϖ'
def italics():
    """(code point, letter) for Mathematical Italic."""
    for i, c in enumerate(LATIN): yield (0x210e if c == 'h' else 0x1d434 + i), c
    for i, c in enumerate(GREEK): yield 0x1d6e2 + i, c
    yield 0x1d6a4, 'ı'; yield 0x1d6a5, 'ȷ'
def bolds():
    """(code point, letter) for Mathematical Bold: letters and digits."""
    for i, c in enumerate(LATIN): yield 0x1d400 + i, c
    for i in range(10): yield 0x1d7ce + i, str(i)

# ---- Signs that grow. Each gives the bigger drawings and, where parts can be joined, the parts from bottom to top or left to right
SIZES = (1200, 1600, 2100, 2700)
VERTICAL, HORIZONTAL = {}, {}

def grow(*names, sizes=SIZES):
    def keep(f):
        for n in names: VERTICAL[n] = f(n), sizes
        return f
    return keep

class Parts(list):
    """Drawings (function, connector at the start, connector at the end, may repeat)."""

PIECE, LINK = 700, 260
def stem_part(x): return lambda p: p.stem(x(p), 0, PIECE, None)

def bracket_parts(side, top, bottom):
    W = 260
    def end(up):
        def f(p):
            V = p.V*.95; H = min(p.style.op, p.H*1.1); x = lambda v: v if side == 1 else W - v
            p.stem(x(V/2), 0, PIECE, V); p.bar(PIECE - H/2 if up else H/2, *sorted((x(0), x(W))), H); return W
        return f
    def middle(p): p.stem(p.V*.95/2 if side == 1 else W - p.V*.95/2, 0, PIECE, p.V*.95); return W
    return [(end(False) if bottom else middle, 0, LINK, False), (middle, LINK, LINK, True), (end(True) if top else middle, LINK, 0, False)]

def paren_parts(side):
    W = 330
    x = lambda v: v if side == 1 else W - v
    def end(up):
        def f(p):
            V = p.V*1.04; t = p.H/V if p.serif else .82; y = (lambda v: v) if up else (lambda v: PIECE*1.5 - v); T = PIECE*1.5
            turn = lambda a: a if side == 1 else 180 - a
            a = turn(232) if up else -turn(232)
            p.stroke([(x(W - V*.3), y(T - 4), a, t), (x(V/2), y(LINK + 60), 'd' if up else 'u', 1, .56), (x(V/2), y(0), 'd' if up else 'u')], V=V, H=V).within((-99, 0), (999, 0), (999, T), (-99, T)); return W
        return f
    def middle(p): p.stem(x(p.V*.52), 0, PIECE, p.V*1.04); return W
    return [(end(False), 0, LINK, False), (middle, LINK, LINK, True), (end(True), LINK, 0, False)]

def brace_parts(side):
    W = 330; x = lambda v: v if side == 1 else W - v; R, L = ('r', 'l') if side == 1 else ('l', 'r'); r = 210; m = W*.52
    def end(up):
        def f(p):
            V = p.V; t = p.H/V if p.serif else .86; y = (lambda v: v) if up else (lambda v: PIECE - v); d = 'd' if up else 'u'
            p.stroke([(x(W), y(PIECE - V*t/2), L), (x(m), y(PIECE - r), d), (x(m), y(0), d)], V=V, H=V*t); return W
        return f
    def point(p):
        V = p.V; t = p.H/V if p.serif else .86; T = 2*PIECE
        for q, d in ((1, 'd'), (-1, 'u')): p.stroke([(x(m), PIECE + q*PIECE, d), (x(m), PIECE + q*r, d), (x(0), PIECE + q*V*t*.12, L, .72)], V=V, H=V*t)
        return W
    def middle(p): p.stem(x(m), 0, PIECE); return W
    return [(end(False), 0, LINK, False), (middle, LINK, LINK, True), (point, LINK, LINK, False), (middle, LINK, LINK, True), (end(True), LINK, 0, False)]

def bar_parts(xs, W):
    def f(p):
        for v in xs: p.stem(v, 0, PIECE, p.style.op*.92)
        return W
    return [(f, LINK, LINK, False), (f, LINK, LINK, True)]

def bars(xs, W):
    def f(p, h):
        for v in xs: p.stem(v, AXIS - h/2, AXIS + h/2, p.style.op*.92)
        return W
    return f

for c, side in (('(', 1), (')', -1)):
    VERTICAL[c] = (lambda p, h, s=side: signs.paren(p, h, s, V=p.V*(1 + h*.000015))), SIZES, paren_parts(side)
for c, side in (('{', 1), ('}', -1)):
    VERTICAL[c] = (lambda p, h, s=side: signs.brace(p, h, s)), SIZES, brace_parts(side)
for c, side, top, bottom in (('[', 1, 1, 1), (']', -1, 1, 1), ('⌊', 1, 0, 1), ('⌋', -1, 0, 1), ('⌈', 1, 1, 0), ('⌉', -1, 1, 0)):
    VERTICAL[c] = (lambda p, h, s=side, a=top, b=bottom: signs.square_bracket(p, h, s, top=a, bottom=b)), SIZES, bracket_parts(side, top, bottom)
for c, side in (('⟨', 1), ('⟩', -1)):
    VERTICAL[c] = (lambda p, h, s=side: signs.angle_bracket(p, h, s)), (*SIZES, 3400), None
VERTICAL['|'] = VERTICAL['∣'] = bars((110,), 220), SIZES, bar_parts((110,), 220)
VERTICAL['‖'] = VERTICAL['∥'] = bars((110, 250), 360), SIZES, bar_parts((110, 250), 360)
def long_slash(q): return lambda p, h: p.diag(0, AXIS - q*h/2, h*.36, AXIS + q*h/2, p.style.op, 0, 0) and None
VERTICAL['/'] = long_slash(1), SIZES[:3], None

def root(p, h):
    signs.radical(p, h, y0=AXIS - h/2 - 20); return p.ink().bounds[2]
def root_parts():
    W, x = 600, 530                    # the stem ends at x, and the rule reaches back to it
    def foot(p):
        t = p.style.op*signs.RULE; V = p.V*1.05; m = x*.64
        p.diag(x*.14, 760, m, 0, V, -1, 1); p.bar(760 - t/2, 0, x*.14 + V*.6, t)
        p.poly((m - V, 0), (m, 0), (x, 420), (x, 1100), (x - t, 1100), (x - t, 440)); return W
    def middle(p): t = p.style.op*signs.RULE; p.stem(x - t/2, 0, PIECE, t); return W
    def top(p): t = p.style.op*signs.RULE; middle(p); p.bar(PIECE - t/2, x - t, W, t); return W
    return [(foot, 0, LINK, False), (middle, LINK, LINK, True), (top, LINK, 0, False)]
VERTICAL['√'] = root, (1200, 1700, 2300, 2900), root_parts()

def big(f): return f, (1400,), None
VERTICAL['∑'] = big(lambda p, h: signs.summation(p, h, h*.80, p.V*1.16, p.H*1.12, AXIS - h/2))
VERTICAL['∏'] = big(lambda p, h: signs.product(p, h, h*.84, AXIS - h/2, p.V*1.16, p.H*1.12))
VERTICAL['∐'] = big(lambda p, h: signs.product(p, h, h*.84, AXIS - h/2, p.V*1.16, p.H*1.12, up=True))
for c, k in (('∫', {}), ('∬', dict(n=2)), ('∭', dict(n=3)), ('∮', dict(loop=True))):
    VERTICAL[c] = (lambda p, h, k=k: signs.integral(p, h, V=p.V*1.14, H=(p.H if p.serif else p.V*.88)*1.14, **k)), (2100,), None

# Big operators that are small signs, enlarged
BIG = {'⋃': '∪', '⋂': '∩', '⋁': '∨', '⋀': '∧', '⨆': '⊔', '⨁': '⊕', '⨂': '⊗', '⨀': '⊙'}
def enlarged(c, h):
    def f(p, h=h):
        t = p.style.op*(1 + (h - 860)*.0003); y = AXIS - h/2
        if c in '∪∩': signs.cup(p, 1 if c == '∪' else -1, h*.40, y, h, h*.38, t); return h*.80
        if c in '∨∧': signs.wedge(p, -1 if c == '∨' else 1, h*.42, y, h, h*.38, t); return h*.84
        r = h*.46; m = r + 60; k = t*.92; d = r*.68
        p.ring(60, AXIS - r, 60 + 2*r, AXIS + r, k, k, .5523)
        if c == '⊕': p.bar(AXIS, 70, 2*m - 70, k); p.stem(m, AXIS - r + 9, AXIS + r - 9, k)
        elif c == '⊗':
            for q in (1, -1): p.line((m - d, AXIS - q*d), (m + d, AXIS + q*d), w=k)
        else: p.disc(m, AXIS, 62 + h*.05)
        return 2*m
    return f
for c, old in BIG.items():
    if old in '∪∩∨∧⊕⊗⊙': SIGNS[c] = enlarged(old, 860); VERTICAL[c] = big(enlarged(old, 1400))

# Horizontal
SPAN, JOIN = 600, 240
def shaft(two=False):
    def f(p):
        t = p.style.op
        for y in ((AXIS + signs.GAP*.86, AXIS - signs.GAP*.86) if two else (AXIS,)): p.bar(y, 0, SPAN, t)
        return SPAN
    return f
def tip(side, two=False, stop=False):
    def f(p):
        t = p.style.op
        if side == 1: (double_arrow if two else arrow)(p, 0, SPAN)
        else: (double_arrow if two else arrow)(p, 0, SPAN, left=True, right=False)
        return SPAN
    return f
def arrow_parts(left, right, two=False, stop=False):
    def start(p): shaft()(p); p.stem(p.style.op/2, AXIS - 130, AXIS + 130, p.style.op); return SPAN
    a = [(tip(-1, two), 0, JOIN, False)] if left else [(start, 0, JOIN, False)] if stop else [(shaft(two), 0, JOIN, False)]
    return a + [(shaft(two), JOIN, JOIN, True)] + ([(tip(1, two), JOIN, 0, False)] if right else [(shaft(two), JOIN, 0, False)])
for c, k in {'→': (0, 1), '←': (1, 0), '↔': (1, 1), '⇒': (0, 1, 1), '⇐': (1, 0, 1), '⇔': (1, 1, 1), '↦': (0, 1, 0, 1)}.items(): HORIZONTAL[c] = None, (), arrow_parts(*k)
for a, b in zip('⟶⟵⟷⟹⟸⟺⟼', '→←↔⇒⇐⇔↦'): HORIZONTAL[a] = HORIZONTAL[b]

def curly(p, w, up=1, y0=ASC, ends=(1, 1), point=True, r=130):
    """A brace that lies on its side, w wide. up = 1 points upwards."""
    V, H = p.V*.9, (p.H*.9 if p.serif else p.V*.78); f = (lambda y: y0 + y) if up == 1 else (lambda y: y0 + 2*r - y); U, D = ('u', 'd') if up == 1 else ('d', 'u')
    if not p.serif: H = V*.9
    m = w/2
    if ends[0]: p.stroke([(H/2, f(0), U), (r, f(r), 'r'), (m if not point else m - r, f(r), 'r')], V=H, H=V)
    if ends[1]: p.stroke([(w - H/2, f(0), U), (w - r, f(r), 'l'), (m if not point else m + r, f(r), 'l')], V=H, H=V)
    if point:
        for q, d in ((1, 'l'), (-1, 'r')): p.stroke([(m + q*r, f(r), d), (m + q*H*.12, f(2*r), U, .8)], V=H, H=V)
def curly_parts(up):
    W = 700
    def left(p): curly(p, 2*W, up, ends=(1, 0), point=False); return W
    def right(p): q = Hand(p.style); curly(q, 2*W, up, ends=(0, 1), point=False); p.add(q, -W); return W
    def flat(p): q = Hand(p.style); curly(q, 4*W, up, ends=(1, 0), point=False); p.add(q, -W); p.within((0, 0), (W, 0), (W, 1500), (0, 1500)); return W
    def middle(p):
        curly(p, 2*W, up, ends=(0, 0)); r = 130; q = Hand(p.style); curly(q, 6*W, up, ends=(1, 0), point=False); q.within((400, 0), (400 + W - r + 1, 0), (400 + W - r + 1, 1500), (400, 1500))
        p.add(q, -400); p.add(q, W + r - 1 - 400); return 2*W
    return [(left, 0, JOIN, False), (flat, JOIN, JOIN, True), (middle, JOIN, JOIN, False), (flat, JOIN, JOIN, True), (right, JOIN, 0, False)]
def curly_sign(up):
    def f(p, w=700): curly(p, w, up); return w
    return f
SIGNS['⏞'], SIGNS['⏟'] = curly_sign(1), curly_sign(-1)
HORIZONTAL['⏞'], HORIZONTAL['⏟'] = [(curly_sign(q), (1000, 1500), curly_parts(q)) for q in (1, -1)]

WIDE = (560, 900, 1300, 1800, 2400)
def wide_roof(q): return lambda p, w: roof(p, q, w/2, LOW, HIGH + w*.035, p.V*.8) or None
def wide_swing(p, w): swing(p, w/2, (LOW + HIGH)/2 + 10, 34 + w*.018, p.V*.8)
for c in '^ˆ\u0302': HORIZONTAL[c] = wide_roof(1), WIDE, None
for c in 'ˇ\u030c': HORIZONTAL[c] = wide_roof(-1), WIDE, None
for c in '~˜\u0303': HORIZONTAL[c] = wide_swing, WIDE, None
def rule(y):
    def f(p): p.bar(y, 0, SPAN, p.style.op*signs.RULE); return SPAN
    return [(f, JOIN, JOIN, False), (f, JOIN, JOIN, True)]
for c in '¯‾\u0304\u0305': HORIZONTAL[c] = None, (), rule(LOW + 52)
HORIZONTAL['_'] = None, (), rule(-90)
def small_arrow(ends):
    def piece(l, r):
        def f(p): arrow(p, 0, SPAN*.6, LOW + 70, l, r, 86, p.style.op*.8); return SPAN*.6
        return f
    return [(piece(0, 0), 0, 160, False), (piece(0, 0), 160, 160, True), (piece(0, 1), 160, 0, False)]
HORIZONTAL['\u20d7'] = None, (), small_arrow(1)

def constants(s):
    r = s.op * signs.RULE
    c = dict(DelimitedSubFormulaMinHeight=1200, DisplayOperatorMinHeight=1300, MathLeading=150, AxisHeight=AXIS, AccentBaseHeight=X, FlattenedAccentBaseHeight=CAP,
        SubscriptShiftDown=170, SubscriptTopMax=400, SubscriptBaselineDropMin=130, SuperscriptShiftUp=350, SuperscriptShiftUpCramped=290, SuperscriptBottomMin=125,
        SuperscriptBaselineDropMax=260, SubSuperscriptGapMin=4*r, SuperscriptBottomMaxWithSubscript=400, SpaceAfterScript=42,
        UpperLimitGapMin=110, UpperLimitBaselineRiseMin=180, LowerLimitGapMin=110, LowerLimitBaselineDropMin=600,
        StackTopShiftUp=450, StackTopDisplayStyleShiftUp=690, StackBottomShiftDown=350, StackBottomDisplayStyleShiftDown=690, StackGapMin=3*r, StackDisplayStyleGapMin=7*r,
        StretchStackTopShiftUp=280, StretchStackBottomShiftDown=600, StretchStackGapAboveMin=90, StretchStackGapBelowMin=90,
        FractionNumeratorShiftUp=430, FractionNumeratorDisplayStyleShiftUp=690, FractionDenominatorShiftDown=350, FractionDenominatorDisplayStyleShiftDown=690,
        FractionNumeratorGapMin=1.3*r, FractionNumDisplayStyleGapMin=2.6*r, FractionRuleThickness=r, FractionDenominatorGapMin=1.3*r, FractionDenomDisplayStyleGapMin=2.6*r,
        SkewedFractionHorizontalGap=350, SkewedFractionVerticalGap=96, OverbarVerticalGap=2.6*r, OverbarRuleThickness=r, OverbarExtraAscender=r,
        UnderbarVerticalGap=2.6*r, UnderbarRuleThickness=r, UnderbarExtraDescender=r,
        RadicalVerticalGap=1.4*r, RadicalDisplayStyleVerticalGap=2.4*r, RadicalRuleThickness=r, RadicalExtraAscender=r, RadicalKernBeforeDegree=80, RadicalKernAfterDegree=-300)
    return {k: round(v * SCALE) for k, v in c.items()} | dict(ScriptPercentScaleDown=72, ScriptScriptPercentScaleDown=58, RadicalDegreeBottomRaisePercent=62)

def add_table(font, s, glyphs, grown, corrections, tops, shapes):
    """grown maps a direction to {glyph name: ([variant names], [(part name, start, end, repeats)])}."""
    units = lambda v: round(v * SCALE)
    def size(name, vertical):
        g = font['glyf'][name]; g.recalcBounds(font['glyf'])
        return g.yMax - g.yMin if vertical else (max(g.xMax - g.xMin, 1) if glyphs[name].advance is None else units(glyphs[name].advance))
    sets = {}
    for vertical in (True, False):
        variants, assembly = {}, {}
        for name, (bigger, parts) in grown[vertical].items():
            variants[name] = [(n, size(n, vertical)) for n in [name, *bigger]]
            if parts: assembly[name] = [[(n, int(again), units(a), units(b), size(n, vertical)) for n, a, b, again in parts], 0]
        sets[vertical] = variants, assembly
    buildMathTable(font, constants(s), italicsCorrections={k: units(v) for k, v in corrections.items()}, topAccentAttachments={k: units(v) for k, v in tops.items()}, extendedShapes=shapes,
        minConnectorOverlap=units(40), vertGlyphVariants=sets[True][0], vertGlyphAssembly=sets[True][1], horizGlyphVariants=sets[False][0], horizGlyphAssembly=sets[False][1])
