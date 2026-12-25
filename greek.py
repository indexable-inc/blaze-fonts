"""Greek. Letters that look like Latin ones are the Latin drawings."""
import math
from letters import LETTERS, letter, vee, bowl, kay, zed, double, X, CAP, ASC, DESC, FIG
from signs import nabla, inner

SAME = dict(zip('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧ', 'ABEZHIKMNOPTYX')) | {'ο': 'o', 'ν': 'v'}

def tail(p, x, y0=X, r=96, end=22):
    """A stem that turns to the right at its foot."""
    t = p.H/2 - p.o
    p.stroke([(x, y0, 'd'), (x, r + 34, 'd'), (x + r, t, 'r'), (x + r + end, t, 'r')])

@letter('α')
def _(p):
    w = p.w(462); V = p.V; x = w - V/2; bowl(p, x, 0); tail(p, x, X, 78, 34)
@letter('β')
def _(p):
    w = p.w(476); V, H, o = p.V, p.H, p.o; m = 398; T = ASC + 6 - H/2
    p.stroke([(V/2, DESC, 'u'), (V/2, 540, 'u'), (w*.47, T, 'r'), (w - V/2 - 34, (T + m)/2 + 12, 'd'), (w*.50, m, 'l'), (w*.36, m, 'l')])
    p.stroke([(w*.36, m, 'r'), (w*.50, m, 'r'), (w - V/2, m/2 + 8, 'd'), (w*.50, H/2 - o, 'l'), (V*.62, 118, 112, p.join)])
@letter('γ')
def _(p):
    w = p.w(462, .8); m, y, h = w/2, 30, p.V*.48
    p.diag(0, X, m - h, y, p.V, -1, -1); p.diag(w, X, m + h, y, p.V*p.thin, 1, 1)
    p.within((0, X), (w, X), (m + h, y), (m - h, y)); p.stem(m, DESC, y, 2*h)
@letter('δ')
def _(p):
    w = p.w(478); V, H, o = p.V, p.H, p.o; t = X*.90
    p.ring(0, -o, w, t + o)
    p.stroke([(w - V*.5 - 44, ASC - 84, 128), (w*.54, ASC + 6 - H/2, 'l'), (w*.27, ASC*.845, 'd'), (w*.52, X*.93, -34), (w - V/2, X*.44, 'd')])
@letter('ε')
def _(p):
    w = p.w(410); V, H, o = p.V, p.H, p.o; m = X*.525
    p.stroke([(w - V*.5, X*.76, 98), (w*.54, X + o - H/2, 'l'), (V/2 + 16, X*.765, 'd'), (w*.54, m, 'r'), (w*.74, m, 'r')])
    p.stroke([(w*.74, m, 'l'), (w*.54, m, 'l'), (V/2, X*.262, 'd'), (w*.54, H/2 - o, 'r'), (w - V*.5 + 8, X*.25, 82)])
@letter('ϵ')
def _(p):
    w = p.w(410); V, H, o = p.V, p.H, p.o
    p.stroke([(w, X + o - H/2, 'l'), (w*.62, X + o - H/2, 'l'), (V/2, X/2, 'd'), (w*.62, H/2 - o, 'r'), (w, H/2 - o, 'r')]); p.bar(X/2, V*.6, w*.92, H*.94)
def hook(p, x, y, r=58):
    """The small tail under ζ, ξ and ς, from the baseline round to the left."""
    V, H = p.V, p.H
    p.stroke([(x - 96, y, 'r'), (x - 60, y, 'r'), (x - V*.46, y - 88, 'd', .92), (x - 112, DESC + 38, 218, .8)])
@letter('ζ')
def _(p):
    w = p.w(410); V, H, o = p.V, p.H, p.o; t = ASC - H/2; y = H/2 - 6
    p.bar(t, 34, w - 18)
    p.stroke([(w - 18 - V*.62, t, 222, .96), (V/2, 236, 'd'), (w*.50, y, 'r'), (w - 60, y, 'r')]).keep(-400, ASC); p.within((0, -400), (w, -400), (w, ASC), (0, ASC)); hook(p, w, y)
@letter('ξ')
def _(p):
    w = p.w(410); V, H, o = p.V, p.H, p.o; t = ASC - H/2; m = 408; y = H/2 - 6
    p.bar(t, w*.5, w - 24)
    p.stroke([(w*.62, t, 'l'), (w*.55, t, 'l'), (V/2 + 28, (t + m)/2, 'd'), (w*.56, m, 'r'), (w*.80, m, 'r')])
    p.stroke([(w*.80, m, 'l'), (w*.54, m, 'l'), (V/2, 214, 'd'), (w*.52, y, 'r'), (w - 60, y, 'r')]); hook(p, w, y)
@letter('η')
def _(p):
    x = p.w(440) - p.V/2; p.upright(p.V/2, 0, X, bottom=None); p.arch(p.V/2, x, end=DESC)
@letter('θ')
def _(p):
    w = p.w(474); p.ring(0, -p.o, w, ASC - 14 + p.o); p.bar((ASC - 14)/2, p.V*.6, w - p.V*.6, p.H*.95)
@letter('ϑ')
def _(p):
    w = p.w(530); V, H, o = p.V, p.H, p.o; x = w*.80
    p.stroke([(0, X*.60, 40, .9), (68, X*.67, 'r', .9), (110, X*.40, 'd'), (w*.44, H/2 - o, 'r'), (x - V/2, 330, 'u'), (w*.46, ASC - 14 + o - H/2, 'l'), (w*.20 + V/2, 552, 'd'), (w*.52, 398, 'r'), (w, 440, 24, .9)])
@letter('ι')
def _(p): tail(p, p.V/2, X, 78, 34)
@letter('κ')
def _(p):
    w = p.w(436, .75); V = p.V; p.upright(V/2, 0, X)
    LETTERS['k'](p)
    p.keep(-400, X)
@letter('λ')
def _(p):
    w = p.w(464, .8); V = p.V; k = (w - V*1.1) / (ASC + 0) 
    p.diag(40, ASC, w, 0, V, -1, 1); c = 40 + V*.54 + (w - V*1.08 - 40)*.435 + 4
    p.diag(0, 0, c, ASC*.565, V*p.thin, -1, 0)
    p.within((0, 0), (w, 0), (40 + V*1.2, ASC), (0, ASC))
@letter('μ')
def _(p):
    LETTERS['u'](p) if not p.serif else mu_bowl(p); p.stem(p.V/2, DESC, X)
def mu_bowl(p):
    w = p.w(440); a, b, h = p.V/2, w - p.V/2, p.H/2 - p.o
    p.stroke([(a, 172 + h, 'd'), (a + (b - a)*.44, h, 'r'), (b - p.V*.12, h + 128 + p.V*.25, 74, p.join)]); p.upright(b, 0, X, None, 'foot', l=0)
@letter('π')
def _(p):
    w = p.w(530); H = p.H; t = X - H/2
    p.bar(t, 0, w); p.stem(w*.21, 0, t); x = w*.70
    p.stroke([(x, t, 'd'), (x, 112, 'd'), (x + 74, H/2 - p.o, 'r'), (x + 98, H/2 - p.o, 'r')])
@letter('ϖ')
def _(p):
    LETTERS['ω'](p); w = p.w(650, .9); p.bar(X - p.H/2, -14, w + 14)
@letter('ρ')
def _(p):
    w = p.w(484); V, H, o = p.V, p.H, p.o
    p.stroke([(V/2, DESC, 'u'), (V/2, X*.5, 'u'), (w*.51, X + o - H/2, 'r'), (w - V/2, X/2, 'd'), (w*.51, H/2 - o, 'l'), (V*.62, 118, 112, p.join)])
@letter('ϱ')
def _(p):
    w = p.w(484); V, H, o = p.V, p.H, p.o
    p.stroke([(V*.62, 130, 68, p.join), (w*.51, H/2 - o, 'r'), (w - V/2, X/2, 'u'), (w*.51, X + o - H/2, 'l'), (V/2, X*.5, 'd'), (V/2, -40, 'd'), (V/2 + 118, DESC + H/2, 'r'), (w*.78, DESC + H/2, 'r')])
@letter('ς')
def _(p):
    w = p.w(432); V, H, o = p.V, p.H, p.o; y = H/2 - 6
    p.stroke([(w - V*.5, X*.71, 100), (w*.53, X + o - H/2, 'l'), (V/2, X*.52, 'd'), (w*.53, y, 'r'), (w - 60, y, 'r')]); hook(p, w, y)
@letter('σ')
def _(p):
    w = p.w(486); V, H, o = p.V, p.H, p.o; p.ring(0, -o, w, X); p.bar(X - H/2, w*.5, w + 74)
@letter('τ')
def _(p):
    w = p.w(420); H = p.H; t = X - H/2; x = w*.42
    p.bar(t, 0, w); p.stroke([(x, t, 'd'), (x, 128, 'd'), (x + 88, H/2 - p.o, 'r'), (x + 118, H/2 - p.o, 'r')])
@letter('υ')
def _(p):
    w = p.w(454); V, H, o = p.V, p.H, p.o
    p.stroke([(V/2, X, 'd'), (V/2, 200, 'd'), (w*.49, H/2 - o, 'r'), (w - V/2, X*.52, 'u'), (w - V/2 - 38, X + 14, 104)], clip=(-99, X))
@letter('φ')
def _(p):
    w = p.w(616, .9); V, H, o = p.V, p.H, p.o; m = w/2
    p.stroke([(w*.29, X - 6, 208, .9), (V/2, X*.46, 'd'), (w*.38, H/2 - o, 'r'), (w*.62, H/2 - o, 'r'), (w - V/2, X*.52, 'u'), (w*.70, X + o - H/2, 'l'), (m, X*.70, 'd'), (m, DESC, 'd')])
@letter('ϕ')
def _(p):
    w = p.w(600, .9); p.ring(0, -p.o, w, X + p.o); p.stem(w/2, DESC, ASC, p.V*.96)
@letter('χ')
def _(p):
    w = p.w(470, .8); p.diag(w - 6, X, 0, DESC, p.V*p.thin*.97, 1, -1); p.diag(6, X, w, DESC, p.V, -1, 1)
@letter('ψ')
def _(p):
    w = p.w(630, .9); V, H, o = p.V, p.H, p.o
    p.stroke([(V/2, X, 'd'), (V/2, 226, 'd'), (w/2, H/2 - o, 'r'), (w - V/2, 226, 'u'), (w - V/2, X, 'u')]); p.stem(w/2, DESC, ASC - 60, V*.96)
@letter('ω')
def _(p):
    w = p.w(650, .9); V, H, o = p.V, p.H, p.o; m = w/2
    for q in (0, 1):
        e = (lambda x: x) if q == 0 else (lambda x: w - x); r = 'r' if q == 0 else 'l'
        p.stroke([(e(V/2 + 54), X + 14, 256 if q == 0 else 284), (e(V/2), X*.42, 'd'), (e(w*.285), H/2 - o, r), (e(m), 168, 'u', .94), (e(m), 330, 'u', .94)], clip=(-99, X))

@letter('Γ')
def _(p): p.upright(p.V/2, 0, CAP, 'foot'); p.bar(CAP - p.H/2, 0, p.w(450)); beak(p, p.w(450), CAP)
def beak(p, w, y):
    if p.serif: p.poly((w, y), (w, y - 150), (w - p.H*.8, y - 150), (w - 60, y - p.H), (w - 60, y))
@letter('Δ')
def _(p):
    w = p.w(630, .8); a, b = p.V*p.thin, p.V
    p.poly((0, 0), (w, 0), (w/2 + p.V*.56, CAP), (w/2 - p.V*.56, CAP)); q = type(p)(p.style, p.slant, True)
    inner(q, w, a, b, p.H, False); p.cut(q)
@letter('Θ')
def _(p):
    w = p.w(646); LETTERS['O'](p); p.bar(CAP/2, w*.27, w*.73, p.H*(1.3 if p.serif else 1))
    if p.serif: p.stem(w*.27, CAP/2 - 62, CAP/2 + 62, 26); p.stem(w*.73, CAP/2 - 62, CAP/2 + 62, 26)
@letter('Λ')
def _(p):
    w = p.w(614, .8); vee(p, w, 0, CAP)
    p.feet(w, 0, 1) if p.serif else None
@letter('Ξ')
def _(p):
    w = p.w(530); H = p.H*(1 if not p.serif else 1.3)
    p.bar(CAP - H/2, 8, w - 8, H); p.bar(CAP*.51, 58, w - 58, H); p.bar(H/2, 0, w, H)
    if p.serif:
        for y, a, b in ((CAP - 42, 8, w - 8), (42, 0, w)):
            for x in (a + 13, b - 13): p.stem(x, y - 62, y + 42 if y > 99 else y + 62, 26)
        for x in (58 + 13, w - 58 - 13): p.stem(x, CAP*.51 - 62, CAP*.51 + 62, 26)
@letter('Π')
def _(p):
    w = p.w(568); p.upright(p.V/2, 0, CAP, 'foot'); p.upright(w - p.V/2, 0, CAP, 'foot'); p.bar(CAP - p.H/2, p.V/2, w - p.V/2)
@letter('Σ')
def _(p):
    from signs import summation
    summation(p, CAP, p.w(530))
@letter('Φ')
def _(p):
    w = p.w(690, .9); V, H = p.V, p.H; p.ring(0, 92, w, CAP - 92, V*.98, H); p.upright(w/2, 0, CAP, 'foot')
@letter('Ψ')
def _(p):
    w = p.w(680, .9); V, H = p.V, p.H
    p.stroke([(V/2, CAP, 'd'), (V/2, 430, 'd'), (w/2, 170 + H/2, 'r'), (w - V/2, 430, 'u'), (w - V/2, CAP, 'u')]); p.upright(w/2, 0, CAP, 'foot')
    if p.serif: p.foot(V/2, CAP, up=-1); p.foot(w - V/2, CAP, up=-1)
@letter('Ω')
def _(p):
    w = p.w(660, .7); V, H, o = p.V, p.H, p.o
    for q in (0, 1):
        e = (lambda x: x) if q == 0 else (lambda x: w - x)
        p.stroke([(e(w*.345 + 18), -30, 90 + (29 if q == 0 else -29), .84), (e(28 + V/2), CAP*.56, 'u'), (w/2, CAP + o - H/2, 'r' if q == 0 else 'l')], clip=(0, 999))
        p.bar(H/2, *sorted((e(6), e(w*.345 + V*.58))))
        if p.serif: p.poly((e(6), 0), (e(6), 130), (e(6 + H*.8), 130), (e(66), H), (e(66), 0))
@letter('ϴ')
def _(p): LETTERS['Θ'](p)
