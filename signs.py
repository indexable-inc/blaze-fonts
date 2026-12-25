"""Punctuation, currency, arrows and the signs of mathematics, for both families.

A drawing that returns a number has that advance, exactly as drawn. The others are spaced by their shape.
Signs between two terms stand around AXIS and are all OP wide, so that they line up under each other.
"""
import math
from letters import Hand, bowl, LETTERS, X, CAP, ASC, FIG, dot
from pen import heading

AXIS = 290
OP = 600                    # advance of + - = < and their relatives
A0, A1 = 66, 534            # their ink runs from A0 to A1
MID = OP / 2
SIGNS = {}

def sign(*names):
    def keep(f):
        for n in names: SIGNS[n] = f
        return f
    return keep

def level(p, *ys, x0=A0, x1=A1, w=None):
    for y in ys: p.bar(y, x0, x1, w or p.style.op)

# ---- Points and quotes
def square(p, x, y, k=1.12):
    s = p.style.dot * k; p.box(x - s/2, y, x + s/2, y + s)
def comma(p, x, y=0):
    s = p.style.dot * 1.12; p.poly((x - s/2, y), (x - s/2, y + s), (x + s/2, y + s), (x + s/2, y + s*.12), (x - s*.02, y - 88), (x - s*.62, y - 88), (x - s*.16, y))
@sign('.')
def _(p): square(p, 60, 0)
@sign(',')
def _(p): comma(p, 60)
@sign(':')
def _(p): square(p, 60, 0); square(p, 60, X - p.style.dot*1.12 - 40)
@sign(';')
def _(p): comma(p, 60); square(p, 60, X - p.style.dot*1.12 - 40)
@sign('…')
def _(p):
    for i in range(3): square(p, 125 + i*250, 0)
    return 750
@sign('·', '⋅')
def _(p): square(p, 140, AXIS - p.style.dot*.56); return 280
@sign('!')
def _(p):
    V = p.V; square(p, V/2, 0); p.poly((V/2 - V*.54, FIG), (V/2 + V*.54, FIG), (V/2 + V*.40, 200), (V/2 - V*.40, 200))
@sign('¡')
def _(p):
    q = Hand(p.style); SIGNS['!'](q); p.turned(q, p.V, X)
@sign('?')
def _(p):
    w = p.w(436); V, H, o = p.V, p.H, p.o; x = w * .47
    p.stroke([(V/2, FIG*.73, 82), (w*.48, FIG + o - H/2, 'r'), (w - V/2, FIG*.735, 'd'), (x + (w - x)*.42, FIG*.50, 226), (x, 200 + 40, 'd', .95), (x, 200, 'd', .95)]); square(p, x, 0)
@sign('¿')
def _(p):
    q = Hand(p.style); SIGNS['?'](q); p.turned(q, p.w(436), X)
@sign("'")
def _(p): p.poly((0, FIG), (p.V*1.02, FIG), (p.V*.88, 478), (p.V*.14, 478))
@sign('"')
def _(p):
    for d in (0, p.V*.98 + 92): p.poly((d, FIG), (d + p.V*1.02, FIG), (d + p.V*.88, 478), (d + p.V*.14, 478))
def quote(p, n, y, up):
    """Curly quotes: leaning wedges. up opens."""
    s = p.style.dot * 1.05; step = s + 78
    for i in range(n):
        d = i * step
        if up: p.poly((d, y - s), (d + s, y - s), (d + s, y - s*.05), (d + s*1.02, y + 92), (d + s*.5, y + 92), (d, y - s*.16))
        else: p.poly((d + s, y + s), (d, y + s), (d, y + s*.05), (d - s*.02, y - 92), (d + s*.5, y - 92), (d + s, y + s*.16))
@sign('‘')
def _(p): quote(p, 1, FIG - 92, True)
@sign('“')
def _(p): quote(p, 2, FIG - 92, True)
@sign('’')
def _(p): quote(p, 1, FIG - p.style.dot*1.05, False)
@sign('”')
def _(p): quote(p, 2, FIG - p.style.dot*1.05, False)
@sign('‚')
def _(p): comma(p, 60)
@sign('„')
def _(p): comma(p, 60); comma(p, 60 + p.style.dot*1.1 + 78)
def guillemet(p, n, q):
    for i in range(n): p.line(*[(q*x + i*150, AXIS - 36 + y) for x, y in ((130, 158), (0, 0), (130, -158))], w=p.style.op*.95)
@sign('‹')
def _(p): guillemet(p, 1, 1)
@sign('›')
def _(p): guillemet(p, 1, -1)
@sign('«')
def _(p): guillemet(p, 2, 1)
@sign('»')
def _(p): guillemet(p, 2, -1)
@sign('-', '‐', '‑')
def _(p): p.bar(X*.49, 58, 312, max(p.H, 46)); return 370
@sign('–')
def _(p): p.bar(X*.49, 40, 500, max(p.H*.92, 42)); return 540
@sign('—')
def _(p): p.bar(X*.49, 40, 900, max(p.H*.92, 42)); return 940
@sign('_')
def _(p): p.bar(-90, 0, 520, max(p.H*.9, 44)); return 520
@sign('•')
def _(p): p.disc(190, AXIS, 112 + p.V*.12); return 380
@sign('°')
def _(p): p.ring(0, FIG - 252, 252, FIG + 4, p.style.op*.86, p.style.op*.82, .6)
@sign('*')
def _(p):
    for a in (90, 210, 330):
        x, y = heading(a); p.line((-x*0, 530), (x*178, 530 + y*178), w=p.V*.86)
        p.line((0, 530), (-x*178, 530 - y*178), w=p.V*.86)
@sign('†')
def _(p): p.stem(180, -120, FIG, p.V*.95); p.bar(480, 0, 360, max(p.H, 50))
@sign('‡')
def _(p): p.stem(180, -120, FIG, p.V*.95); p.bar(500, 0, 360, max(p.H, 50)); p.bar(80, 0, 360, max(p.H, 50))
@sign('§')
def _(p):
    q = Hand(p.style); w = 420; m = FIG/2 - 67
    for turn in (0, 1):
        q.stroke([(w - q.V/2 - 18, 590, 96), (w*.5, FIG + q.o - q.H/2, 'l'), (q.V/2 + 24, 578, 'd'), (w*.52, m + 146, -24), (w - q.V/2, m, 'd'), (w*.62, m - 158, 208, .8)], V=q.V*.92)
    p.add(q); p.turned(q, w, FIG - 134)
@sign('¶')
def _(p):
    p.stroke([(300, FIG - p.H/2, 'l'), (215, FIG - p.H/2, 'l'), (p.V/2, 500, 'd'), (215, 300 + p.H/2, 'r'), (300, 300 + p.H/2, 'r')])
    p.poly((300, 300), (300, FIG), (215, FIG), (60, 640), (30, 500), (60, 360), (215, 300)); p.stem(300, -110, FIG, p.V*.8); p.stem(440, -110, FIG, p.V*.8); p.bar(FIG - p.H/2, 215, 440 + p.V*.4)

# ---- Brackets, for any height, so that mathematics can stretch them
def paren(p, h, side=1, w=None, V=None):
    """A round bracket h high in total, around the axis."""
    V = V or p.V; w = w or 116 + h*.075; t = min(p.H, V*.62) if p.serif else V*.8
    x = lambda v: v if side == 1 else w - v
    b, c = AXIS - h/2, AXIS + h/2; f = t / V
    n = [(x(w - V*.32), c - 6, 232 if side == 1 else 308, f), (x(V/2), AXIS, 'd', 1, .52 + h*.00004), (x(w - V*.32), b + 6, 308 if side == 1 else 232, f)]
    p.stroke(n, V=V, H=V).within(*[(q, r) for q, r in ((-99, b), (w + 99, b), (w + 99, c), (-99, c))])
def square_bracket(p, h, side=1, w=None, V=None, top=True, bottom=True):
    V = V or p.V*.95; w = w or 130 + h*.05; H = min(p.style.op, p.H*1.1)
    x = lambda v: v if side == 1 else w - v
    b, c = AXIS - h/2, AXIS + h/2
    p.stem(x(V/2), b, c, V)
    for on, y in ((top, c - H/2), (bottom, b + H/2)):
        if on: p.bar(y, *sorted((x(0), x(w))), H)
def brace(p, h, side=1, w=None, V=None):
    V = V or p.V*.95; w = w or 178 + h*.055; t = p.H/V if p.serif else .86
    x = lambda v: v if side == 1 else w - v
    m, r = w * .52, min(h*.16, 90 + h*.05); R, L = ('r', 'l') if side == 1 else ('l', 'r')
    for q in (1, -1):
        d = 'd' if q == 1 else 'u'; e = AXIS + q*h/2
        p.stroke([(x(w), e - q*V*t/2, L, 1), (x(m), e - q*r, d), (x(m), AXIS + q*r, d), (x(0), AXIS + q*V*t*.12, L, .72)], V=V, H=V*t)
def angle_bracket(p, h, side=1, w=None):
    w = w or 120 + h*.12; x = lambda v: v if side == 1 else w - v; t = p.style.op
    p.line((x(w), AXIS + h/2 + 60), (x(t*.6), AXIS), (x(w), AXIS - h/2 - 60), w=t).keep(AXIS - h/2, AXIS + h/2)
BH = 900
@sign('(')
def _(p): paren(p, BH)
@sign(')')
def _(p): paren(p, BH, -1)
@sign('[')
def _(p): square_bracket(p, BH - 20)
@sign(']')
def _(p): square_bracket(p, BH - 20, -1)
@sign('{')
def _(p): brace(p, BH)
@sign('}')
def _(p): brace(p, BH, -1)
@sign('⟨')
def _(p): angle_bracket(p, BH - 20)
@sign('⟩')
def _(p): angle_bracket(p, BH - 20, -1)
@sign('|', '∣')
def _(p): p.stem(110, AXIS - BH/2, AXIS + BH/2, p.style.op*.92); return 220
@sign('‖', '∥')
def _(p): p.stem(110, AXIS - BH/2, AXIS + BH/2, p.style.op*.92); p.stem(250, AXIS - BH/2, AXIS + BH/2, p.style.op*.92); return 360
@sign('⌊')
def _(p): square_bracket(p, BH - 20, top=False)
@sign('⌋')
def _(p): square_bracket(p, BH - 20, -1, top=False)
@sign('⌈')
def _(p): square_bracket(p, BH - 20, bottom=False)
@sign('⌉')
def _(p): square_bracket(p, BH - 20, -1, bottom=False)
@sign('/')
def _(p): p.diag(0, -110, 330, 770, p.style.op, 0, 0)
@sign('\\', '∖')
def _(p): p.diag(0, 770, 330, -110, p.style.op, 0, 0)
@sign('⁄', '∕')
def _(p): p.diag(-110, 0, 270, FIG, p.style.op*.9, 0, 0); return 160

# ---- Money and the rest of the keyboard
@sign('#')
def _(p):
    t = p.style.op*.95
    p.diag(150, 0, 240, FIG, t); p.diag(360, 0, 450, FIG, t); p.bar(462, 44, OP - 14, t); p.bar(238, 14, OP - 44, t); return OP
@sign('$')
def _(p):
    w = p.w(484); V, H = p.V*.96, p.H; t, b = FIG - H/2 - 8, H/2 + 8
    p.stroke([(w - V/2 - 12, FIG*.715, 96), (w*.5, t, 'l'), (V/2 + 10, FIG*.725, 'd'), (w*.5, FIG*.512, -14, 1.05), (w - V/2, FIG*.275, 'd'), (w*.49, b, 'l'), (V/2, FIG*.285, 96)], V=V)
    p.stem(w*.5, FIG - 20, FIG + 88, p.V*.86); p.stem(w*.5, -88, 20, p.V*.86)
@sign('¢')
def _(p):
    LETTERS['c'](p); m = p.w(444) * .53; p.stem(m, X - 20, X + 100, p.V*.86); p.stem(m, -100, 20, p.V*.86)
@sign('£')
def _(p):
    w = p.w(500); V, H = p.V, p.H
    p.stroke([(w - V/2 - 14, FIG*.735, 97), (w*.58, FIG + p.o - H/2, 'l'), (w*.25, FIG*.71, 'd'), (w*.25, 230, 'd'), (V*.3, 30, 226, .9)]).keep(0, 900)
    p.bar(H/2, 0, w); p.bar(FIG*.46, 0, w*.76)
@sign('€')
def _(p):
    w = p.w(560); V, H, o = p.V, p.H, p.o; m = w*.62; l = 62
    p.stroke([(w - V/2, FIG*.76, 108), (m, FIG + o - H/2, 'l'), (l + V/2, FIG/2, 'd'), (m, H/2 - o, 'r'), (w - V/2 + 6, FIG*.24, 72)])
    p.bar(FIG*.575, 0, w*.78, H*.88); p.bar(FIG*.425, 0, w*.72, H*.88)
@sign('¥')
def _(p):
    w = p.w(560, .8); m, y, h = w/2, 300, p.V/2
    p.diag(0, FIG, m - h, y, p.V, -1, -1); p.diag(w, FIG, m + h, y, p.V*p.thin, 1, 1)
    p.within((0, FIG), (w, FIG), (m + h, y), (m - h, y)); p.stem(m, 0, y); p.bar(272, 60, w - 60, p.H*.85); p.bar(140, 60, w - 60, p.H*.85)
@sign('%')
def _(p):
    v, h = p.V*.80, p.H*.86; a = 286 + (p.V - 80)*.5
    p.ring(0, FIG - 350, a, FIG + p.o, v, h); p.ring(a + 172, -p.o, 2*a + 172, 350, v, h); p.diag(a*.5 + 48, 0, a*1.5 + 124, FIG, p.style.op*.84)
@sign('‰')
def _(p):
    v, h = p.V*.80, p.H*.86; a = 286 + (p.V - 80)*.5
    SIGNS['%'](p); p.ring(2*a + 214, -p.o, 3*a + 214, 350, v, h)
@sign('&')
def _(p):
    V, H, o = p.V, p.H, p.o; w = p.w(604)
    # One line: from the right foot up to the small bowl, round it, and down round the large one
    x0, y0, x1, y1 = w*.33, FIG*.60, w - V*.1 - 8, -44
    a = math.degrees(math.atan2(y0 - y1, x0 - x1))
    p.stroke([(x1, y1, a), (x0, y0, a), (V/2 + 60, FIG*.82, 'u'), (w*.39, FIG + o - H/2, 'r'), (w*.65, FIG*.80, 'd'), (w*.40, FIG*.525, 208), (V/2, FIG*.255, 'd'), (w*.40, H/2 - o, 'r'), (w - V*.62, FIG*.50, 82, .98)]).keep(-o, FIG + o)
@sign('@')
def _(p):
    V, H = p.V*.86, p.H*.88; W = 872; y0, y1 = -150, 690; m = (y0 + y1)/2
    x = 604; q = Hand(p.style); q.V, q.H = V, H; bowl(q, x, 226, 118, 492); p.add(q)
    p.stroke([(x, 494, 'd'), (x, 218, 'd'), (x + 92, 108 + H/2, 'r'), (W - V/2, m + 30, 'u'), (W*.52, y1 - H/2, 'l'), (V/2, m, 'd'), (W*.52, y0 + H/2, 'r'), (W*.70, y0 + H/2 + 22, 18)], V=V, H=H)
@sign('^')
def _(p):
    # High, since formulas set it over a letter as a hat
    p.line((-40, 480), (170, 760 - p.style.op*.6), (380, 480), w=p.style.op*.95, mitre=9).keep(566, 760); return 340
def wave(p, y, w=None, a=52, x0=A0, x1=A1):
    w = w or p.style.op; d = (x1 - x0) / 4
    p.stroke([(x0 + w*.32, y - a*.86, 76), (x0 + d*1.05, y + a, 'r', 1, .6), (x0 + 2*d, y, -34), (x1 - d*1.05, y - a, 'r', 1, .6), (x1 - w*.32, y + a*.86, 76)], V=w, H=w)
@sign('~', '∼')
def _(p): wave(p, AXIS); return OP
@sign('`')
def _(p): p.diag(0, ASC, 120, ASC - 130, p.V*.9)
@sign('©')
def _(p): badge(p, 'C')
@sign('®')
def _(p): badge(p, 'R')
def badge(p, c):
    from styles import style
    t = p.style.op * .62; p.ring(0, -p.o, 742, FIG + p.o, t, t, .57)
    q = Hand(p.style, caps=True); LETTERS[c](q); x0, y0, x1, y1 = q.ink().bounds; p.add(q, 371 - (x0 + x1)*.27, 161, .54)
@sign('™')
def _(p):
    for c, d in (('T', 0), ('M', 330)):
        q = Hand(p.style, caps=True); LETTERS[c](q); p.add(q, d, FIG - CAP*.5, .5)
@sign('✓')
def _(p): p.line((40, 300), (220, 110), (560, 600), w=p.V); return OP
@sign('✗')
def _(p): p.line((90, 80), (510, 500), w=p.V); p.line((510, 80), (90, 500), w=p.V); return OP

# ---- Arithmetic
def plus(p, y=AXIS, r=(A1 - A0)/2): level(p, y, x0=MID - r, x1=MID + r); p.stem(MID, y - r, y + r, p.style.op)
@sign('+')
def _(p): plus(p); return OP
@sign('−')
def _(p): level(p, AXIS); return OP
@sign('±')
def _(p): plus(p, AXIS + 62, 196); level(p, 34, x0=MID - 196, x1=MID + 196); return OP
@sign('∓')
def _(p): plus(p, AXIS - 62, 196); level(p, 2*AXIS - 34, x0=MID - 196, x1=MID + 196); return OP
@sign('×')
def _(p):
    for q in (1, -1): p.line((MID - 172, AXIS - q*172), (MID + 172, AXIS + q*172), w=p.style.op)
    return OP
@sign('÷')
def _(p):
    level(p, AXIS)
    for y in (AXIS + 158, AXIS - 158): square(p, MID, y - p.style.dot*.56)
    return OP
@sign('∗')
def _(p):
    for a in (90, 210, 330):
        x, y = heading(a); p.line((MID - x*150, AXIS - y*150), (MID + x*150, AXIS + y*150), w=p.style.op)
    return OP
@sign('⋆')
def _(p):
    p.poly(*[(MID + r*heading(90 + i*36)[0], AXIS + r*heading(90 + i*36)[1]) for i, r in enumerate([190, 80]*5)]); return OP
@sign('∘')
def _(p): p.ring(120, AXIS - 116, 352, AXIS + 116, p.style.op*.9, p.style.op*.9, .5523); return 472
@sign('∙')
def _(p): p.disc(140, AXIS, 62); return 280
def around(p, r=270):
    p.ring(330 - r, AXIS - r, 330 + r, AXIS + r, p.style.op*.9, p.style.op*.9, .5523)
def circled(name, f):
    @sign(name)
    def _(p): around(p); f(p, p.style.op*.9); return 660
circled('⊕', lambda p, w: (p.bar(AXIS, 70, 590, w), p.stem(330, AXIS - 260, AXIS + 260, w)))
circled('⊖', lambda p, w: p.bar(AXIS, 70, 590, w))
circled('⊗', lambda p, w: [p.line((330 - 180, AXIS - q*180), (330 + 180, AXIS + q*180), w=w) for q in (1, -1)])
circled('⊙', lambda p, w: p.disc(330, AXIS, 62))
circled('⊘', lambda p, w: p.line((330 - 180, AXIS - 180), (330 + 180, AXIS + 180), w=w))

# ---- Relations
GAP = 84                    # from the axis to each line of =
def slash(p, x=MID, r=330, k=.42): p.line((x - r*k, AXIS - r), (x + r*k, AXIS + r), w=p.style.op*.92)
def negated(new, old, r=330, k=.42):
    @sign(new)
    def _(p): a = SIGNS[old](p); slash(p, a/2, r, k); return a
@sign('=')
def _(p): level(p, AXIS + GAP, AXIS - GAP); return OP
@sign('≡')
def _(p): level(p, AXIS + 150, AXIS, AXIS - 150); return OP
@sign('≈')
def _(p): wave(p, AXIS + 96, a=44); wave(p, AXIS - 96, a=44); return OP
@sign('≃')
def _(p): wave(p, AXIS + 82, a=44); level(p, AXIS - 100); return OP
@sign('≅')
def _(p): wave(p, AXIS + 158, a=42); level(p, AXIS, AXIS - 146); return OP
def less(p, q=1, y=AXIS, h=206):
    e = lambda x: x if q == 1 else OP - x; t = p.style.op
    p.line((e(A1 + 90), y + h + 90*h/(A1 - A0 - 60)), (e(A0 + 34), y), (e(A1 + 90), y - h - 90*h/(A1 - A0 - 60)), w=t, mitre=9)
    p.within((A0, -900), (A1, -900), (A1, 1500), (A0, 1500))
@sign('<')
def _(p): less(p); return OP
@sign('>')
def _(p): less(p, -1); return OP
@sign('≤')
def _(p): less(p, y=AXIS + 76, h=176); level(p, AXIS - 196); return OP
@sign('≥')
def _(p): less(p, -1, AXIS + 76, 176); level(p, AXIS - 196); return OP
def much(p, q):
    for d in (0, 210):
        pts = [(320, 190), (50, 0), (320, -190)]
        p.line(*[((x if q == 1 else 370 - x) + d + 60, AXIS + y) for x, y in pts], w=p.style.op, mitre=9)
    return 700
@sign('≪')
def _(p): return much(p, 1)
@sign('≫')
def _(p): return much(p, -1)
@sign('∝')
def _(p):
    t = p.style.op*1.03; y, r, c = AXIS, 146, 372
    p.stroke([(A1 + 10, y + r - t/2, 'l'), (c, y, 226), (210, y - r + t/2, 'l'), (A0 + t/2 - 12, y, 'u'), (210, y + r - t/2, 'r'), (c, y, -46), (A1 + 10, y - r + t/2, 'r')], V=t, H=t); return OP
@sign('≺')
def _(p): prec(p, 1); return OP
@sign('≻')
def _(p): prec(p, -1); return OP
def prec(p, s, y=AXIS):
    e = lambda x: x if s == 1 else OP - x; t = p.style.op
    for q in (1, -1): p.stroke([(e(A0), y, 'r' if s == 1 else 'l'), (e(A1 - 40), y + q*200, q*62 if s == 1 else 180 - q*62)], t, t)
@sign('⪯')
def _(p): prec(p, 1, AXIS + 60); level(p, AXIS - 210); return OP
@sign('⪰')
def _(p): prec(p, -1, AXIS + 60); level(p, AXIS - 210); return OP

# ---- Sets
def horseshoe(p, turn, mid=False, h=210, y=AXIS, x0=A0, x1=A1):
    """The round of a set sign: open to the right for turn = 1, to the left for -1."""
    t = p.style.op; e = lambda x: x if turn == 1 else x0 + x1 - x; l = 'l' if turn == 1 else 'r'; r = 'r' if turn == 1 else 'l'
    p.stroke([(e(x1), y + h - t/2, l), (e(x0 + 210), y + h - t/2, l), (e(x0 + t/2), y, 'd'), (e(x0 + 210), y - h + t/2, r), (e(x1), y - h + t/2, r)], V=t, H=t, )
    if mid: p.bar(y, *sorted((e(x0 + t/2), e(x1))), t)
@sign('∈')
def _(p): horseshoe(p, 1, True, 236, x0=A0 + 16, x1=A1 - 16); return OP
@sign('∋')
def _(p): horseshoe(p, -1, True, 236, x0=A0 + 16, x1=A1 - 16); return OP
@sign('⊂')
def _(p): horseshoe(p, 1); return OP
@sign('⊃')
def _(p): horseshoe(p, -1); return OP
@sign('⊆')
def _(p): horseshoe(p, 1, h=184, y=AXIS + 76); level(p, AXIS - 210); return OP
@sign('⊇')
def _(p): horseshoe(p, -1, h=184, y=AXIS + 76); level(p, AXIS - 210); return OP
def cup(p, q, x=MID, y0=0, h=560, r=218, t=None):
    """∪ and, upside down, ∩, standing on y0."""
    t = t or p.style.op; f = lambda y: y0 + (y if q == 1 else h - y); u, d = ('u', 'd') if q == 1 else ('d', 'u')
    p.stroke([(x - r + t/2, f(h), d), (x - r + t/2, f(r*.98), d), (x, f(t/2), 'r'), (x + r - t/2, f(r*.98), u), (x + r - t/2, f(h), u)], V=t, H=t, )
@sign('∪')
def _(p): cup(p, 1); return OP
@sign('∩')
def _(p): cup(p, -1); return OP
def wedge(p, q, x=MID, y0=0, h=560, r=228, t=None):
    t = t or p.style.op; f = lambda y: y0 + (y if q == 1 else h - y); k = r / h
    p.line((x - r - 60*k + t*.5, f(-60)), (x, f(h - t*.55)), (x + r + 60*k - t*.5, f(-60)), w=t, mitre=9).keep(y0, y0 + h)
@sign('∧')
def _(p): wedge(p, 1); return OP
@sign('∨')
def _(p): wedge(p, -1); return OP
@sign('⊎')
def _(p): cup(p, 1); p.bar(300, MID - 104, MID + 104, p.style.op*.85); p.stem(MID, 196, 404, p.style.op*.85); return OP
@sign('∅')
def _(p):
    p.ring(60, AXIS - 264, 588, AXIS + 264, p.style.op, p.style.op, .5523); p.line((78, AXIS - 300), (570, AXIS + 300), w=p.style.op*.9); return 648

# ---- Logic
@sign('¬')
def _(p): level(p, AXIS + 60); p.stem(A1 - p.style.op/2, AXIS - 116, AXIS + 60); return OP
@sign('∀')
def _(p):
    q = Hand(p.style, caps=True); q.V = q.H = p.style.op*1.06; q.thin = 1; w = 590
    from letters import vee
    vee(q, w, CAP, 0); q.bar(CAP*.62, w*.2, w*.8, p.style.op); p.add(q, 20); return 630
@sign('∃')
def _(p):
    t = p.style.op*1.06; p.stem(440 - t/2, 0, CAP, t)
    for y in (t/2, CAP*.5, CAP - t/2): p.bar(y, 40, 440, t)
    return 510
negated('∄', '∃', 420, .36)
@sign('⊢')
def _(p): t = p.style.op; p.stem(80 + t/2, 0, 580, t); p.bar(AXIS, 80, 540, t); return OP
@sign('⊣')
def _(p): t = p.style.op; p.stem(520 - t/2, 0, 580, t); p.bar(AXIS, 60, 520, t); return OP
@sign('⊨')
def _(p):
    t = p.style.op; p.stem(80 + t/2, 0, 580, t)
    for y in (AXIS + GAP, AXIS - GAP): p.bar(y, 80, 540, t)
    return OP
@sign('⊤')
def _(p): t = p.style.op; p.bar(580 - t/2, 60, 540, t); p.stem(MID, 0, 580, t); return OP
@sign('⊥', '⟂')
def _(p): t = p.style.op; p.bar(t/2, 60, 540, t); p.stem(MID, 0, 580, t); return OP
negated('≠', '=', 300); negated('≢', '≡', 330); negated('≉', '≈', 330); negated('≮', '<', 330); negated('≯', '>', 330)
negated('∉', '∈', 330); negated('⊄', '⊂', 330); negated('⊅', '⊃', 330); negated('⊈', '⊆', 380); negated('⊬', '⊢'); negated('⊭', '⊨'); negated('∤', '∣', 260, .5); negated('≁', '∼', 260)
@sign('∴')
def _(p):
    for x, y in ((120, 60), (430, 60), (275, 330)): square(p, x, y)
    return 550
@sign('∵')
def _(p):
    for x, y in ((120, 330), (430, 330), (275, 60)): square(p, x, y)
    return 550
@sign('∎')
def _(p): p.box(80, 0, 480, 520); return 560
@sign('□', '◻')
def _(p): t = p.style.op; p.box(80, 0, 580, 500); p.cut(Hand(p.style).box(80 + t, t, 580 - t, 500 - t)); return 660
@sign('∠')
def _(p): t = p.style.op; p.line((A1 - 50, 480), (A0 + 20, t/2), (A1, t/2), w=t, mitre=9); return OP
@sign('△')
def _(p): t = p.style.op; p.line((70 + t*.8, t/2), (330, 446), (590 - t*.8, t/2), (70 + t*.8, t/2), w=t, close=True, mitre=9); return 660
# ---- Arrows
AH = 176                    # half height of an arrow head
def head(p, x, y, a, r=AH, t=None):
    """An open head with its tip at x, y, pointing along a."""
    t = t or p.style.op; c, s = heading(a); back = r * .98
    at = lambda u, v: (x + u*c - v*s, y + u*s + v*c)
    p.line(at(-back - t*.7, r), at(-t*.7, 0), at(-back - t*.7, -r), w=t, mitre=9)
def arrow(p, x0, x1, y=AXIS, left=False, right=True, r=AH, t=None):
    t = t or p.style.op
    p.bar(y, x0 + (t if left else 0), x1 - (t if right else 0), t)
    if right: head(p, x1, y, 0, r, t)
    if left: head(p, x0, y, 180, r, t)
AR = 860                    # advance of a level arrow
@sign('→')
def _(p): arrow(p, 60, AR - 60); return AR
@sign('←')
def _(p): arrow(p, 60, AR - 60, left=True, right=False); return AR
@sign('↔')
def _(p): arrow(p, 60, AR - 60, left=True); return AR
@sign('⟶')
def _(p): arrow(p, 60, 1300); return 1360
@sign('⟵')
def _(p): arrow(p, 60, 1300, left=True, right=False); return 1360
@sign('⟷')
def _(p): arrow(p, 60, 1300, left=True); return 1360
@sign('↦')
def _(p): arrow(p, 60, AR - 60); p.stem(60 + p.style.op/2, AXIS - 130, AXIS + 130, p.style.op); return AR
@sign('⟼')
def _(p): arrow(p, 60, 1300); p.stem(60 + p.style.op/2, AXIS - 130, AXIS + 130, p.style.op); return 1360
def double_arrow(p, x0, x1, left=False, right=True, g=GAP*.86):
    t = p.style.op; r = AH + 44; far = g + t*.5
    for y in (AXIS + g, AXIS - g): p.bar(y, x0 + (far + t*.2 if left else 0), x1 - (far + t*.2 if right else 0), t)
    if right: head(p, x1, AXIS, 0, r)
    if left: head(p, x0, AXIS, 180, r)
@sign('⇒')
def _(p): double_arrow(p, 60, AR - 60); return AR
@sign('⇐')
def _(p): double_arrow(p, 60, AR - 60, True, False); return AR
@sign('⇔')
def _(p): double_arrow(p, 50, AR - 50, True); return AR
@sign('⟹')
def _(p): double_arrow(p, 60, 1300); return 1360
@sign('⟸')
def _(p): double_arrow(p, 60, 1300, True, False); return 1360
@sign('⟺')
def _(p): double_arrow(p, 60, 1300, True); return 1360
@sign('↪')
def _(p):
    t = p.style.op; arrow(p, 190, AR - 60); p.stroke([(190, AXIS, 'l'), (90, AXIS + 82, 'u', 1, .5523), (190, AXIS + 164, 'r')], t, t, ); return AR
@sign('↠')
def _(p): arrow(p, 60, AR - 60); head(p, AR - 200, AXIS, 0); return AR
@sign('⇀')
def _(p):
    arrow(p, 60, AR - 60); p.within((0, AXIS - p.style.op/2), (AR, AXIS - p.style.op/2), (AR, 900), (0, 900)); return AR
@sign('⇌')
def _(p):
    q = Hand(p.style); arrow(q, 60, AR - 60); q.within((0, AXIS - p.style.op/2), (AR, AXIS - p.style.op/2), (AR, 900), (0, 900))
    p.add(q, dy=62); p.turned(q, AR, 2*AXIS - 62); return AR
negated('↛', '→', 260); negated('⇏', '⇒', 300); negated('↮', '↔', 260)
def upright_arrow(p, up, down):
    x, t = 300, p.style.op; y0, y1 = -60, 640
    p.stem(x, y0 + (t if down else 0), y1 - (t if up else 0), t)
    if up: head(p, x, y1, 90)
    if down: head(p, x, y0, 270)
    return 600
@sign('↑')
def _(p): return upright_arrow(p, True, False)
@sign('↓')
def _(p): return upright_arrow(p, False, True)
@sign('↕')
def _(p): return upright_arrow(p, True, True)
def slant_arrow(name, a):
    @sign(name)
    def _(p):
        c, s = heading(a); r = 300; t = p.style.op
        p.line((320 - c*r, AXIS - s*r), (320 + c*(r - t), AXIS + s*(r - t)), w=t); head(p, 320 + c*r, AXIS + s*r, a); return 640
for n, a in zip('↗↖↙↘', (45, 135, 225, 315)): slant_arrow(n, a)
@sign('↵')
def _(p):
    t = p.style.op; arrow(p, 60, 640, 200, True, False); p.stem(640 - t/2, 200 - t/2, 600, t); return 700

# ---- Calculus
@sign('∞')
def _(p):
    t = p.style.op; r, y = 150, AXIS
    # One line that crosses itself in the middle
    p.stroke([(400, y, 46), (560, y + r - t/2, 'r'), (740 - t/2, y, 'd'), (560, y - r + t/2, 'l'), (400, y, 134), (240, y + r - t/2, 'l'), (60 + t/2, y, 'd'), (240, y - r + t/2, 'r'), (400, y, 46)], V=t*1.06, H=t); return 800
@sign('∂')
def _(p):
    w = p.w(486); V, H, o = p.V, p.H, p.o; t = X*.86
    p.stroke([(48, FIG*.90, 34, .85), (w*.42, FIG + 14 - H/2, 'r'), (w - V/2, FIG*.44, 'd'), (w*.47, H/2 - o, 'l'), (V/2, t*.48, 'u'), (w*.47, t + o - H/2, 'r'), (w - V*.7, t*.62, -62, .7)])
@sign('∇')
def _(p): nabla(p); 
def nabla(p):
    w = p.w(620, .8); a = p.V*p.thin; b = p.V
    p.poly((0, CAP), (w, CAP), (w/2 + p.V*.56, 0), (w/2 - p.V*.56, 0)); q = Hand(p.style, p.slant, True)
    inner(q, w, a if p.serif else b, b, p.H, True); p.cut(q)
def inner(q, w, a, b, H, down):
    """The hole of a triangle whose left side is a and whose right side is b thick."""
    h = p_half = q.V*.56; k = (w/2 - h) / CAP; s = math.hypot(k, 1)
    # left edge x = k*y (up) ; with thickness a -> x = k*y + a*s
    def left(y): return k*y + a*s
    def right(y): return w - k*y - b*s
    y0 = H; y1 = (w - (a + b)*s) / (2*k)
    pts = [(left(y0), y0), (right(y0), y0), (left(y1), y1)]
    q.poly(*[(x, CAP - y) if down else (x, y) for x, y in pts])
def summation(p, h=CAP, w=560, V=None, H=None, y0=0):
    V, H = V or p.V, H or p.H; t = V*.95; m = w*.56; f = lambda y: y0 + y*h
    y = h/2; s = math.hypot(m, y)/y
    p.poly((0, y0 + h), (0, y0 + h - H*.7), (m - t*s*.62, y0 + y), (0, y0 + H*.7), (0, y0), (t*s*.9, y0), (t*s*.9, y0 + H*.7), (m + t*s*.38, y0 + y), (t*s*.9, y0 + h - H*.7), (t*s*.9, y0 + h))
    p.bar(y0 + h - H/2, 0, w - 12, H); p.bar(y0 + H/2, 0, w, H)
    if p.serif:
        for q, u in ((1, y0), (-1, y0 + h)): p.poly((w - 6, u), (w - 6, u + q*h*.2), (w - 6 - H*.8, u + q*h*.2), (w - 6 - V*1.2, u + q*H), (w - 6 - V*1.2, u))
@sign('∑')
def _(p): summation(p, 860, 640, y0=AXIS - 430)
def product(p, h=CAP, w=640, y0=0, V=None, H=None, up=False):
    V, H = V or p.V, H or p.H
    for x in (V/2 + (60 if p.serif else 30), w - V/2 - (60 if p.serif else 30)):
        p.stem(x, y0, y0 + h, V)
        if p.serif: p.bar(y0 + (h - H/2 if up else H/2), x - V/2 - 60, x + V/2 + 60, H)
    p.bar(y0 + (H/2 if up else h - H/2), 0, w, H)
@sign('∏')
def _(p): product(p, 860, 700, AXIS - 430)
@sign('∐')
def _(p): product(p, 860, 700, AXIS - 430, up=True)
def integral(p, h=1000, y=AXIS, n=1, loop=False, V=None, H=None):
    """∫ and its relatives. The hooks grow with the height, the stroke hardly does."""
    V = V or p.V; H = H or (p.H if p.serif else p.V*.88)
    lean, r = .047*h, 40 + h*.035; w = 2 * (lean + 2*r + 20); b, c = y - h/2, y + h/2; step = 190 + h*.07
    for i in range(n):
        d = i * step; m = d + w/2; e = m + lean + r; end = 1 if not p.serif else 1.25
        side = [(e + r, c - r*.9 - H*.5, 126, end), (e - 4, c - H/2, 'l'), (m, y, 264.6, 1.05, .8)]
        p.stroke(side + [(2*m - x, 2*y - v, *q) for x, v, *q in side[1::-1]], V=V, H=H)
    if loop:
        R, W = 100 + h*.045, w + (n - 1)*step; a = R + (n - 1)*step/2
        p.ring(W/2 - a, y - R, W/2 + a, y + R, p.style.op*.8, p.style.op*.8, .5523)
@sign('∫')
def _(p): integral(p)
@sign('∬')
def _(p): integral(p, n=2)
@sign('∭')
def _(p): integral(p, n=3)
@sign('∮')
def _(p): integral(p, loop=True)
RULE = .92                  # rules of fractions and roots, parts of the thickness of +
def radical(p, h, w=None, y0=None, t=None):
    """A root sign h high; the rule that continues it is drawn by the renderer at its top right."""
    t = t or p.style.op*RULE; w = w or 430 + h*.10; y1 = y0 + h; V = p.V*1.05; y = y0 + min(h*.52, 700)
    m = w*.44
    p.diag(w*.12, y, m, y0, V, -1, 1); p.bar(y - t/2, 0, w*.12 + V*.6, t); p.diag(m, y0, w, y1, t, 1, 1)
@sign('√')
def _(p): radical(p, 860, y0=-90); return p.ink().bounds[2]

# ---- Letters for sets of numbers
def hollow(name, base, f):
    @sign(name)
    def _(p):
        q = Hand(p.style, caps=True); q.V = p.style.op*1.0; q.H = p.style.op*.96; q.serif = False; q.k = .64; q.o = 9; f(q, q.V); p.add(q)
def second(q, x, y0=0, y1=CAP): q.stem(x, y0, y1, q.V*.92)
G = 128                     # between the two lines of a double stroke
hollow('ℝ', 'R', lambda q, V: (second(q, V/2), second(q, V/2 + G), q.stroke([(V/2, CAP - q.H/2, 'r'), (330, CAP - q.H/2, 'r'), (530 - V/2, CAP*.72, 'd'), (330, CAP*.44, 'l'), (V/2, CAP*.44, 'l')]), q.diag(250, CAP*.44, 460, 0, V*.92, 0, 0), q.diag(250 + G*1.0, CAP*.44, 460 + G*1.0, 0, V*.92, 0, 0), q.bar(q.H/2, 460 - V*.52, 460 + G + V*.52)))
hollow('ℕ', 'N', lambda q, V: (second(q, V/2), second(q, 590 - V/2), q.diag(0, CAP, 590 - G, 0, V*.92, -1, 0), q.diag(G, CAP, 590, 0, V*.92, 0, 1), q.bar(CAP - q.H/2, 0, G), q.bar(q.H/2, 590 - G, 590)))
hollow('ℤ', 'Z', lambda q, V: (q.bar(CAP - q.H/2, 10, 560), q.bar(q.H/2, 0, 570), q.diag(0, q.H*.5, 560 - G*1.3, CAP - q.H*.5, V*.92, -1, 1), q.diag(G*1.3, q.H*.5, 560, CAP - q.H*.5, V*.92, -1, 1)))
def round_c(q, V):
    w = 590; q.stroke([(w - V/2, CAP*.74, 104), (w*.54, CAP + 9 - q.H/2, 'l'), (V/2, CAP/2, 'd'), (w*.54, q.H/2 - 9, 'r'), (w - V/2, CAP*.26, 76)]); q.stem(V/2 + G, 92, CAP - 92, V*.92)
hollow('ℂ', 'C', round_c)
def round_q(q, V):
    w = 650; q.ring(0, -9, w, CAP + 9); q.stem(V/2 + G, 92, CAP - 92, V*.92); q.line((w*.56, 150), (w*.93, -90), w=V*.92)
hollow('ℚ', 'Q', round_q)
hollow('ℙ', 'P', lambda q, V: (second(q, V/2), second(q, V/2 + G), q.stroke([(V/2, CAP - q.H/2, 'r'), (330, CAP - q.H/2, 'r'), (530 - V/2, CAP*.70, 'd'), (330, CAP*.40, 'l'), (V/2, CAP*.40, 'l')]), q.bar(q.H/2, 0, V + G)))
hollow('ℍ', 'H', lambda q, V: ([second(q, x) for x in (V/2, V/2 + G, 640 - V/2, 640 - V/2 - G)], q.bar(CAP*.515, 0, 640), [q.bar(y, a, a + V + G) for y in (q.H/2, CAP - q.H/2) for a in (0, 640 - V - G)]))
hollow('𝔽', 'F', lambda q, V: (second(q, V/2), second(q, V/2 + G), q.bar(CAP - q.H/2, 0, 500), q.bar(CAP*.485, V/2, 450), q.bar(q.H/2, 0, V + G)))
@sign('ℏ')
def _(p):
    LETTERS['h'](p); y = X + 122; p.line((-66, y - 36), (190, y + 36), w=max(p.H*.85, 44))
@sign('ℓ')
def _(p):
    V, H = p.V, p.H
    p.stroke([(0, 170, 34, .8), (250, FIG*.79, 72, .9), (196, FIG + p.o - H/2, 'l', 1), (110, FIG*.60, 'd'), (110, 160, 'd'), (222, H/2 - p.o, 'r'), (322, 110, 58, .8)])
@sign('′')
def _(p): p.diag(0, 440, 92, FIG + 20, p.V*.94)
@sign('″')
def _(p): [p.diag(d, 440, d + 92, FIG + 20, p.V*.94) for d in (0, 150)]
@sign('‴')
def _(p): [p.diag(d, 440, d + 92, FIG + 20, p.V*.94) for d in (0, 150, 300)]
