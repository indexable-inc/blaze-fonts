"""The letters and digits, drawn once for Blaze Sans and Blaze Serif.

Every function draws on a Hand: a pen that also knows the heights, the widths and the serifs of its style.
x = 0 is the left edge of the letter; the white around it is measured later, from the shape (see spacing.py).
Widths are those of the outside in Regular. p.w adds what a heavier stroke needs.
"""
import math
from pen import Pen

X, CAP, ASC, DESC, FIG = 509, 700, 744, -203, 700     # the heights of Blaze Mono
LETTERS = {}

def letter(*names):
    def keep(f):
        for n in names: LETTERS[n] = f
        return f
    return keep

class Hand(Pen):
    def __init__(self, style, slant=0, caps=False, k=None):
        V, H = (style.CV, style.CH) if caps else (style.V, style.H)
        super().__init__(V, H, k or style.k, slant)
        self.style, self.serif, self.caps = style, style.serif, caps
        self.cursive = bool(slant) and not caps      # the small letters of the italic
        self.o = style.o
        self.thin = style.thin          # the thinner strokes of A V W, M, N
        self.join = style.join          # what is left of a curve where it leaves a stem
        self.tail = style.tail          # the thin end of c, e and t

    def fine(self):
        """Letters with three level strokes: in heavy weights these get thinner, and their holes stay open."""
        self.H *= 1 - max(0, self.V - 80) * .0024; return self.V, self.H, self.o

    def w(self, base, grow=.5):
        return base * (self.style.wide_caps if self.caps else self.style.wide) + grow * (self.V - 80)

    # ---- Serifs: flat, thin at the tip, with a straight wedge into the stem. In Sans they are nothing.
    def slab(self, x0, x1, y, up=1, k0=0, k1=0, l=1, r=1):
        """A serif under a stroke that ends level at y from x0 to x1. k0 and k1 say how its sides lean on the way in."""
        s = self.style; e = s.slab_caps if self.caps else s.slab
        t, c = s.tip * up, s.wedge * up; k0, k1 = k0 * s.wedge, k1 * s.wedge
        a, b = x0 - e * l, x1 + e * r
        pts = [(a, y), (b, y)]
        pts += [(b, y + t), (x1 + k1, y + c)] if r else [(x1 + k1, y + c)]
        pts += [(x0 + k0, y + c), (a, y + t)] if l else [(x0 + k0, y + c)]
        return self.poly(*pts)

    def foot(self, x, y=0, l=1, r=1, up=1, w=None, last=False):
        """The serif of an upright stem. An italic small letter has only half of one, at its last stem."""
        if not self.serif: return self
        h = (w or self.V) / 2
        if self.cursive: return self.slab(x - h, x + h, y, up, l=0) if last else self
        return self.slab(x - h, x + h, y, up, l=l, r=r)

    def flag(self, x, y, w=None):
        """The head of a small stem: a wedge to the left with a sloping top."""
        s, h = self.style, (w or self.V) / 2; e = s.slab * 1.06
        return self.poly((x + h, y + 4), (x + h, y - 120), (x - h, y - 120), (x - h, y - s.flag - s.wedge*.72), (x - h - e, y - s.flag - s.tip*.55), (x - h - e, y - s.flag + s.tip*.3))

    def beak(self, x, y, up, left=False, size=1):
        """The upright tip at the end of a thin level stroke whose outer edge is at y. up = 1 points upwards."""
        if not self.serif: return self
        q = -1 if left else 1; n = (118 if self.caps else 86) * size; t = self.style.tip * .8
        return self.poly((x, y), (x + q*n*.08, y + up*n), (x + q*n*.08 - q*t, y + up*n), (x - q*n*.52, y + up*self.H*.96), (x - q*n*.52, y))

    def upright(self, x, y0, y1, top='flag', bottom='foot', l=1, r=1, w=None, tr=1, last=False):
        """A stem with what belongs to its ends. l, r and tr leave out one half of a serif."""
        if not self.serif: return self.stem(x, y0, y1, w)
        self.stem(x, y0, y1 - (60 if top == 'flag' else 0), w)
        if top == 'flag': self.flag(x, y1, w)
        elif top == 'foot': self.foot(x, y1, l, tr, -1, w)
        if bottom == 'foot': self.foot(x, y0, l, r, 1, w, last)
        return self

    def diag(self, x0, y0, x1, y1, w=None, e0=0, e1=0, left=None, feet=(0, 0)):
        """As the pen does it, with serifs at the ends that feet names."""
        c0, c1, h = self.ends(x0, y0, x1, y1, w or self.V, e0, e1)
        super().diag(x0, y0, x1, y1, w, e0, e1, left)
        if self.serif and not self.cursive:
            k = (c1 - c0) / abs(y1 - y0); up = 1 if y1 > y0 else -1
            if feet[0]: self.slab(c0 - h, c0 + h, y0, up, k, k)
            if feet[1]: self.slab(c1 - h, c1 + h, y1, -up, -k, -k)
        return self

    def arch(self, x0, x1, top=None, end=0, f=1):
        """From inside the stem at x0 over to the stem at x1, thin where it leaves."""
        t = (X if top is None else top) + self.o - self.H * f / 2
        j = self.join
        self.stroke([(x0 + self.V * .12, t - 128 - self.V * .25, 74, j), (x0 + (x1 - x0) * .56, t, 'r', f), (x1, t - 172, 'd'), (x1, end, 'd')])
        return self

def bowl(p, x0, x1, y0=0, y1=X, side='r'):
    """An open oval that starts and ends inside a stem at x0 and reaches the edge x1."""
    o, V, H, j = p.o, p.V, p.H, p.join
    q = -1 if x1 < x0 else 1
    x = x1 - q * V / 2
    t, b, m = y1 + o - H / 2, y0 - o + H / 2, x0 + (x - x0) * .54
    turn = (lambda a: a) if q == 1 else (lambda a: 180 - a)
    p.stroke([(x0 + q * V * .12, t - 128 - V * .25, turn(74), j), (m, t, 'r' if q == 1 else 'l'), (x, (y0 + y1) / 2, 'd'), (m, b, 'l' if q == 1 else 'r'), (x0 + q * V * .12, b + 128 + V * .25, turn(106), j)])

# ---- Lowercase

@letter('o')
def _(p): p.ring(0, -p.o, p.w(488), X + p.o)

@letter('b')
def _(p): p.upright(p.V/2, 0, ASC, bottom=None); bowl(p, p.V/2, p.w(478))
@letter('p')
def _(p): p.upright(p.V/2, DESC, X); bowl(p, p.V/2, p.w(478))
@letter('d')
def _(p):
    w = p.w(478); bowl(p, w - p.V/2, 0); p.upright(w - p.V/2, 0, ASC, l=0, last=True)
@letter('q')
def _(p):
    w = p.w(478); bowl(p, w - p.V/2, 0); p.upright(w - p.V/2, DESC, X, top=None)

@letter('n')
def _(p):
    x = p.w(440) - p.V/2
    p.upright(p.V/2, 0, X); p.arch(p.V/2, x); p.foot(x, last=True)
@letter('h')
def _(p):
    x = p.w(440) - p.V/2
    p.upright(p.V/2, 0, ASC); p.arch(p.V/2, x); p.foot(x, last=True)
@letter('m')
def _(p):
    w = p.w(712, .95); a, c = p.V/2, w - p.V/2; b = (a + c) / 2
    p.upright(a, 0, X); p.arch(a, b); p.arch(b, c); p.foot(b); p.foot(c, last=True)
@letter('r')
def _(p):
    p.upright(p.V/2, 0, X)
    t = X + p.o - p.H/2
    if p.serif: p.stroke([(p.V*.62, t - 150, 72, p.join), (p.w(262), t, 'r'), (p.w(292), t, 'r')]); p.beak(p.w(292), X + p.o, -1, size=1.05)
    else: p.stroke([(p.V*.62, t - 128 - p.V*.25, 74, p.join), (p.w(236), t, 'r'), (p.w(284), t, 'r')])
@letter('u')
def _(p):
    w = p.w(440); a, b, h = p.V/2, w - p.V/2, p.H/2 - p.o
    p.stroke([(a, X, 'd'), (a, h + 172, 'd'), (a + (b - a) * .44, h, 'r'), (b - p.V*.12, h + 128 + p.V*.25, 74, p.join)], clip=(-99, X - 60 if p.serif else X))
    p.upright(b, 0, X, l=0, last=True)
    if p.serif: p.flag(a, X)
@letter('a')
def _(p):
    w = p.w(430, .62); V, H, o = p.fine(); x = w - V/2
    p.stroke([(V*.5 + 22, X*.735, 80), (w*.5, X + o - H/2, 'r'), (x, X*.62, 'd'), (x, 0, 'd')]); p.foot(x, l=0, last=True)
    p.stroke([(x, X*.57, 'l', .95), (w*.52, X*.57, 'l', .95), (V/2, X*.285, 'd'), (w*.41, H/2 - o, 'r'), (x - V*.1, X*.30, 70, p.join)])
@letter('c')
def _(p):
    w = p.w(444); V, H, o = p.V, p.H, p.o; m = w * .53
    p.stroke([(w - V*.5 - 2, X*.70, 100), (m, X + o - H/2, 'l'), (V/2, X/2, 'd'), (m, H/2 - o, 'r', p.tail**.5), (w - V*.5 + 6, X*.29, 80, p.tail)])
@letter('e')
def _(p):
    w = p.w(474, .55); V, H, o = p.fine(); m, y = w * .505, X * .49
    p.stroke([(w - V/2, y - H*.46, 'u'), (w - V/2, y + 24, 'u'), (m, X + o - H/2, 'l'), (V/2, X/2, 'd'), (m + 8, H/2 - o, 'r', p.tail**.5), (w - V*.5 - 4, X*.245, 74, p.tail)])
    p.bar(y, V*.6, w - V*.5, H*.92)
@letter('f')
def _(p):
    V, H = p.V, p.H; x = 86 + V/2
    p.stroke([(x, 0, 'u'), (x, ASC - 170, 'u'), (x + 148, ASC + p.o - H/2, 'r'), (x + 188 + V*.1, ASC + p.o - H/2, 'r')]); p.beak(x + 188 + V*.1, ASC + p.o, -1, size=1.05)
    p.bar(X - H*.47, 0, x + V/2 + 118, H*.94); p.foot(x)
@letter('t')
def _(p):
    V, H = p.V, p.H; x = 86 + V/2
    if p.serif: p.poly((0, X - H*.9), (0, X - 4), (x - V/2 + 6, X + 40), (x + V/2, X + 126), (x + V/2, X - H*.9))
    p.stroke([(x, X + (142 if not p.serif else 10), 'd'), (x, 160, 'd'), (x + 128, H/2 - p.o + 4, 'r'), (x + 178 + V*.1, H/2 - p.o + 4, 'r')])
    p.bar(X - H*.47, 0, x + V/2 + 122, H*.94)
def dot(p, x, y=X + 126):
    s = p.style.dot / 2; p.box(x - s, y, x + s, y + 2*s)
@letter('ı')
def _(p): p.upright(p.V/2, 0, X, last=True)
@letter('i')
def _(p): p.upright(p.V/2, 0, X, last=True); dot(p, p.V/2)
def jay(p):
    V, H = p.V, p.H; x = 80 + V/2
    p.stroke([(x, X - (60 if p.serif else 0), 'd'), (x, DESC + 150, 'd'), (x - 126, DESC + H/2 - p.o, 'l'), (x - 136 - V*.1, DESC + H/2 - p.o, 'l')])
    if p.serif: p.flag(x, X); p.beak(x - 136 - V*.1, DESC - p.o, 1, True, .9)
    return x
@letter('ȷ')
def _(p): jay(p)
@letter('j')
def _(p): dot(p, jay(p))
@letter('l')
def _(p): p.upright(p.V/2, 0, ASC, last=True)
@letter('k')
def _(p): kay(p, p.w(442, .75), ASC, X, 150, 292)
def kay(p, w, top, y, y0, y1):
    """The leg grows out of the middle of the arm."""
    V = p.V; b = p.thin*V*.97; c0 = V * .62
    c1 = w - 12 - b * math.hypot(w - V, y - y0) / (y - y0) / 2; k = (c1 - c0) / (y - y0)
    a0, a1, _ = p.ends(c0 + k*(y1 - y0), y1, w, 0, V, 0, 1); m = (a1 - a0) / y1
    leg = Hand(p.style, p.slant, p.caps); leg.diag(a0 - 80*m, y1 + 80, w, 0, V, 0, 1, feet=(0, 1))
    leg.within((c0 - k*y0, 0), (c0 + k*(y - y0), y), (w + 99, y), (w + 99, 0)); p.add(leg)
    p.upright(V/2, 0, top, 'foot' if p.caps else 'flag'); p.diag(c0 - 200*k, y0 - 200, c1, y, b, left=V*.5, feet=(0, 1))
@letter('g')
def _(p):
    w = p.w(476); V, H, o = p.V, p.H, p.o; x = w - V/2
    bowl(p, x, 0, 8)
    p.stroke([(x, X, 'd'), (x, DESC + 190, 'd'), (w*.49, DESC + H/2 - o, 'l'), (V*.5 + 12, DESC + 122, 104)]); p.serif and p.box(x, X - p.H*.95, x + V/2 + p.style.slab*.95, X)
@letter('s')
def _(p):
    w = p.w(410); V, H, o = p.V*.97, p.H, p.o; t, b = X + o - H/2, H/2 - o
    p.stroke([(w - V/2 - 12, X*.725, 96), (w*.5, t, 'l'), (V/2 + 8, X*.735, 'd'), (w*.5, X*.512, -13, 1.05), (w - V/2, X*.27, 'd'), (w*.49, b, 'l'), (V/2, X*.275, 96)], V=V)
@letter('v')
def _(p): vee(p, p.w(450, .8), X)
def vee(p, w, y, end=0):
    """Two strokes that meet in a flat point at the height end. V and v; A stands on its head."""
    a, b = (p.V, p.V*p.thin) if y > end else (p.V*p.thin, p.V)
    m, h = w/2 + (a - b) * .2, p.style.point * p.V / 2
    p.diag(0, y, m - h, end, a, -1, -1, feet=(1, 0)); p.diag(w, y, m + h, end, b, 1, 1, feet=(1, 0))
    if p.serif: p.within((-99, y), (w + 99, y), (w + 99, (y + end)/2), (m + h, end), (m - h, end), (-99, (y + end)/2))
@letter('w')
def _(p): double(p, p.w(690, 1.4), X, .93)
def double(p, w, y, f):
    a, b = p.V*f, p.V*p.thin*f; h = p.style.point * a / 2; q = w * .27; m = w / 2
    p.diag(0, y, q - h, 0, a, -1, -1, feet=(1, 0)); p.diag(m - h, y, q + h, 0, b, -1, 1)
    p.diag(m + h, y, w - q - h, 0, a, 1, -1); p.diag(w, y, w - q + h, 0, b, 1, 1, feet=(1, 0))
@letter('x')
def _(p):
    w = p.w(442, .8)
    p.diag(w - 4, X, 0, 0, p.V*p.thin*.97, 1, -1, feet=(1, 1)); p.diag(4, X, w, 0, p.V, -1, 1, feet=(1, 1))
@letter('y')
def _(p):
    w = p.w(450, .8); a, b = p.V, p.V*p.thin
    m, h = w/2 + (a - b) * .2, p.style.point * p.V / 2
    k = (w/2 - h) / X; s = b * math.hypot(k, 1) / 2
    y1 = 2*(s - h) / (k + (m - h)/X)       # here the short stroke has gone into the long one
    y0 = min(-40, y1)                       # and only below that may the long one bend
    p.diag(0, X, (m - h)*(1 - y1/X), y1, a, -1, -1).within((0, X), (w, X), (m + h + k*y1, y1), (0, y1))
    # The long stroke runs through the point and bends to the left
    def at(y): return m + h - s + k * y
    p.stroke([(at(X + 80), X + 80, None), (at(y0), y0, None)], b, b, clip=(-400, X))
    e = p.H/b; p.stroke([(at(y0), y0, 180 + math.degrees(math.atan2(1, k))), (w*.16, DESC - p.o + p.H/2, 'l', e), (w*.16 - 42, DESC - p.o + p.H/2, 'l', e)], b, b)
    if p.serif and not p.cursive: p.slab(0, a*math.hypot(1, k), X, -1, k, k); p.slab(w - b*math.hypot(1, k), w, X, -1, -k, -k)
    p.beak(w*.16 - 42, DESC - p.o, 1, True, .9)
@letter('z')
def _(p): zed(p, p.w(406), X)
def zed(p, w, y, short=10):
    p.diag(0, p.H, w - short, y - p.H, p.V, -1, 1); p.bar(y - p.H/2, short + 4, w - short); p.bar(p.H/2, 0, w); p.beak(short + 4, y, -1, True); p.beak(w, 0, 1)

# ---- Capitals

@letter('O')
def _(p): p.ring(0, -p.o, p.w(646), CAP + p.o)
@letter('Q')
def _(p):
    w = p.w(646); p.ring(0, -p.o, w, CAP + p.o); 
    if p.serif: p.diag(w*.47, 14, w*1.01, -128, p.V*.86, 0, 1)
    else: p.line((w*.57, 196), (w*.92, -58), w=p.V*.96)
@letter('C')
def _(p):
    w = p.w(602); V, H, o = p.V, p.H, p.o; m = w * .53
    p.stroke([(w - V/2 - 4, CAP*.70, 100), (m, CAP + o - H/2, 'l'), (V/2, CAP/2, 'd'), (m, H/2 - o, 'r'), (w - V/2 + 6, CAP*.305, 80)])
@letter('G')
def _(p):
    w = p.w(626); V, H, o = p.V, p.H, p.o; m = w * .51
    p.stroke([(w - V/2 - 10, CAP*.71, 100), (m, CAP + o - H/2, 'l'), (V/2, CAP/2, 'd'), (m, H/2 - o, 'r'), (w - V/2, CAP*.34, 'u'), (w - V/2, CAP*.5, 'u')])
    p.bar(CAP*.5 - H/2, w*.53, w - V*.4)
@letter('D')
def _(p):
    w = p.w(604); V, H = p.V, p.H
    p.upright(V/2, 0, CAP, 'foot', r=0, tr=0)
    p.stroke([(V*.5, CAP - H/2, 'r'), (w*.42, CAP - H/2, 'r'), (w - V/2, CAP/2, 'd'), (w*.42, H/2, 'l'), (V*.5, H/2, 'l')])
def lobes(p, w, y0, y1, x=None):
    """A round side for B, P and R."""
    V, H = p.V, p.H; x = w * .5 if x is None else x
    p.stroke([(V*.5, y1 - H/2, 'r'), (x, y1 - H/2, 'r'), (w - V/2, (y0 + y1)/2, 'd'), (x, y0 + H/2, 'l'), (V*.5, y0 + H/2, 'l')])
@letter('B')
def _(p):
    w = p.w(540); H = p.H; m = CAP * .53
    p.upright(p.V/2, 0, CAP, 'foot', r=0, tr=0)
    lobes(p, w - 26, m - H*.46, CAP, w*.52); lobes(p, w, 0, m + H*.46, w*.52)
@letter('P')
def _(p):
    p.upright(p.V/2, 0, CAP, 'foot', tr=0); lobes(p, p.w(528), CAP*.42, CAP)
@letter('R')
def _(p):
    w = p.w(536); V, H = p.V, p.H; y = CAP * .435
    p.upright(V/2, 0, CAP, 'foot', tr=0); lobes(p, w - 6, y, CAP)
    p.diag(w*.50, y + H*.5, w + 12 - V*.58, 0, V*1.0, feet=(0, 1))
@letter('E')
def _(p):
    w = p.w(480); H = p.H
    p.upright(p.V/2, 0, CAP, 'foot', r=0, tr=0); p.bar(CAP - H/2, 0, w - 8); p.bar(CAP*.515, 0, w - 34 - 50*p.serif); p.bar(H/2, 0, w)
    p.beak(w - 8, CAP, -1); p.beak(w, 0, 1, size=1.1); tongue(p, w - 84, CAP*.515)
def tongue(p, x, y):
    """The small upright end of the middle arm of E and F."""
    if p.serif: h = p.H/2; p.poly((x, y - 62), (x, y + 62), (x - 16, y + 62), (x - 46, y + h), (x - 46, y - h), (x - 16, y - 62))
@letter('F')
def _(p):
    w = p.w(462); H = p.H
    p.upright(p.V/2, 0, CAP, 'foot', tr=0); p.bar(CAP - H/2, 0, w); p.bar(CAP*.485, 0, w - 30 - 50*p.serif); p.beak(w, CAP, -1); tongue(p, w - 80, CAP*.485)
@letter('H')
def _(p):
    w = p.w(568); p.upright(p.V/2, 0, CAP, 'foot'); p.upright(w - p.V/2, 0, CAP, 'foot'); p.bar(CAP*.515, p.V/2, w - p.V/2)
@letter('I')
def _(p): p.upright(p.V/2, 0, CAP, 'foot')
@letter('J')
def _(p):
    w = p.w(424); V, H, o = p.V, p.H, p.o
    p.stroke([(w - V/2, CAP, 'd'), (w - V/2, 210, 'd'), (w*.5, H/2 - o, 'l'), (V/2, 208, 94)]); p.foot(w - V/2, CAP, up=-1)
@letter('K')
def _(p): kay(p, p.w(574, .8), CAP, CAP, 196, 372)
@letter('L')
def _(p): p.upright(p.V/2, 0, CAP, 'foot', r=0); p.bar(p.H/2, 0, p.w(448)); p.beak(p.w(448), 0, 1, size=1.1)
@letter('M')
def _(p):
    w = p.w(724, .9); b = p.V * .97; m, h = w/2, p.V * p.style.point / 2
    a = b * (p.thin*1.1 if p.serif else 1); c = a if p.serif else b*.96      # in Serif the first and third strokes are thin
    p.diag(0, CAP, m - h, 0, b*.96, -1, -1); p.diag(w, CAP, m + h, 0, c, 1, 1)
    p.upright(a/2, 0, CAP, 'foot', w=a, tr=0); p.upright(w - b/2, 0, CAP, 'foot', w=b); 
@letter('N')
def _(p):
    w = p.w(582, .7); b = p.V * (.97 if not p.serif else p.thin*1.1)
    p.diag(0, CAP, w, 0, p.V, -1, 1)
    p.upright(b/2, 0, CAP, 'foot', w=b, tr=0); p.upright(w - b/2, 0, CAP, 'foot', None, w=b)
@letter('S')
def _(p):
    w = p.w(540); V, H, o = p.V*.98, p.H, p.o; t, b = CAP + o - H/2, H/2 - o
    p.stroke([(w - V/2 - 12, CAP*.725, 96), (w*.5, t, 'l'), (V/2 + 10, CAP*.735, 'd'), (w*.5, CAP*.512, -14, 1.05), (w - V/2, CAP*.265, 'd'), (w*.49, b, 'l'), (V/2, CAP*.275, 96)], V=V)
@letter('T')
def _(p):
    w = p.w(548); p.bar(CAP - p.H/2, 0, w); p.upright(w/2, 0, CAP, None); p.beak(0, CAP, -1, True); p.beak(w, CAP, -1)
@letter('U')
def _(p):
    w = p.w(558); V, H, o = p.V, p.H, p.o
    p.stroke([(V/2, CAP, 'd'), (V/2, 232, 'd'), (w/2, H/2 - o, 'r'), (w - V/2, 232, 'u'), (w - V/2, CAP, 'u')]); p.foot(V/2, CAP, up=-1); p.foot(w - V/2, CAP, up=-1)
@letter('V')
def _(p): vee(p, p.w(608, .8), CAP)
@letter('W')
def _(p): double(p, p.w(916, 1.4), CAP, .95)
@letter('X')
def _(p):
    w = p.w(594, .8)
    p.diag(w - 8, CAP, 0, 0, p.V*p.thin, 1, -1, feet=(1, 1)); p.diag(8, CAP, w, 0, p.V, -1, 1, feet=(1, 1))
@letter('Y')
def _(p):
    w = p.w(590, .8); m, y, h = w/2, CAP*.385, p.V/2
    p.diag(0, CAP, m - h, y, p.V, -1, -1, feet=(1, 0)); p.diag(w, CAP, m + h, y, p.V*p.thin, 1, 1, feet=(1, 0))
    p.within((-99, CAP), (w + 99, CAP), (w + 99, CAP - 99), (m + h, y), (m - h, y), (-99, CAP - 99)); p.upright(m, 0, y, None)
@letter('Z')
def _(p): zed(p, p.w(536), CAP, 12)
@letter('A')
def _(p):
    w = p.w(620, .8); vee(p, w, 0, CAP); p.bar(CAP*.235 + p.H/2, w*.17, w*.83, p.H*.94)

# ---- Digits. FW is the width that all of them share

FW = 512

@letter('0')
def _(p): p.ring(0, -p.o, p.w(FW + 14), FIG + p.o)
def slashed(p):
    """The zero of the feature 'zero'."""
    w = p.w(FW + 14); LETTERS['0'](p); p.line((w*.30, FIG*.27), (w*.70, FIG*.73), w=p.H*.92)
@letter('1')
def _(p):
    x = p.w(252, .8) - p.V/2
    p.stroke([(0, 536, None), (x, 536 + x*.70, None)], p.H*1.08, p.H*1.08, clip=(0, FIG)); p.within((-99, 0), (x, 0), (x, FIG), (-99, FIG))
    p.upright(x, 0, FIG, None)
@letter('2')
def _(p):
    w = p.w(FW - 16); V, H, o = p.V, p.H, p.o
    p.stroke([(V/2 + 2, FIG*.705, 84), (w*.49, FIG + o - H/2, 'r'), (w - V/2 - 8, FIG*.725, 'd', 1, .6), (V*.6 + (FIG*.33 - H*.5)*.94, FIG*.33, 226.8), (V*.6 - 40, H*.5 - 42.6, 226.8)])
    p.within((0, 0), (w, 0), (w, 900), (0, 900)); p.bar(H/2, 0, w); p.beak(w, 0, 1, size=.9)
@letter('3')
def _(p):
    w = p.w(FW - 6); V, H, o = p.V, p.H, p.o; m = FIG*.53
    p.stroke([(V/2 + 10, FIG*.745, 82), (w*.48, FIG + o - H/2, 'r'), (w - V/2 - 18, FIG*.752, 'd'), (w*.53, m, 'l'), (w*.34, m, 'l')])
    p.stroke([(w*.34, m, 'r'), (w*.53, m, 'r'), (w - V/2, FIG*.272, 'd'), (w*.49, H/2 - o, 'l'), (V/2, FIG*.272, 98)])
@letter('4')
def _(p):
    w = p.w(FW + 18); V, H = p.V, p.H; x = w - 112 - V/2; y = 152
    p.stem(x, 0, FIG); p.bar(y + H/2, 0, w); p.diag(0, y + H, x + V/2, FIG, V*p.thin, -1, 1); p.foot(x)
@letter('5')
def _(p):
    w = p.w(FW - 6); V, H, o = p.V, p.H, p.o; t = FIG*.635
    y = t - H - 56
    p.bar(FIG - H/2, 62, w - 34); v = V*(.98 if not p.serif else .66); p.diag(38, y, 62, FIG, v, -1, -1)
    p.stroke([(38 + v*.62, 356, 52, .7 if not p.serif else .4), (w*.52, t - H/2 + o, 'r'), (w - V/2, FIG*.325, 'd'), (w*.49, H/2 - o, 'l'), (V/2, FIG*.262, 98)])
@letter('6')
def _(p): six(p)
def six(p):
    w = p.w(FW + 4); V, H, o = p.V, p.H, p.o
    p.stroke([(w - V/2 - 26, FIG*.755, 98), (w*.54, FIG + o - H/2, 'l'), (V/2, FIG*.42, 'd'), (V/2, FIG*.32, 'd')]); p.ring(0, -o, w, FIG*.635)
@letter('7')
def _(p):
    w = p.w(FW - 26); H = p.H
    p.diag(w*.235, 0, w, FIG - H, p.V, 0, 1); p.bar(FIG - H/2, 0, w); p.beak(0, FIG, -1, True, .95)
@letter('8')
def _(p):
    w = p.w(FW + 4); m, h = FIG*.53, p.H*.48
    p.ring(18, m - h, w - 18, FIG + p.o, H=p.H*.96); p.ring(0, -p.o, w, m + h, H=p.H*.98)
@letter('9')
def _(p):
    q = Hand(p.style, 0, p.caps); six(q); w = q.w(FW + 4)
    p.turned(q, w, FIG)
