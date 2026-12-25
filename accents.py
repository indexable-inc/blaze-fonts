"""Marks above and below letters, and the letters that carry them. Marks are drawn around x = 0 for lowercase."""
import math, unicodedata
from letters import Hand, LETTERS, letter, bowl, X, CAP, ASC, DESC, FIG
from signs import SIGNS

LOW, HIGH = X + 112, X + 250          # where marks above lowercase letters begin and end
MARKS = {}
def mark(c):
    def keep(f): MARKS[c] = f; return f
    return keep

@mark('\u0300')
def _(p): p.diag(48, LOW, -62, HIGH, p.V*.96)
@mark('\u0301')
def _(p): p.diag(-48, LOW, 62, HIGH, p.V*.96)
def roof(p, q, w=128, y0=LOW, y1=HIGH, t=None):
    t = t or p.V*.84; f = (lambda y: y) if q == 1 else (lambda y: y0 + y1 - y); k = 60 * (y1 - y0) / w
    p.line((-w - 60, f(y0 - k)), (0, f(y1 - t*.62)), (w + 60, f(y0 - k)), w=t, mitre=9).keep(y0, y1)
@mark('\u0302')
def _(p): roof(p, 1)
@mark('\u030c')
def _(p): roof(p, -1)
def swing(p, w=148, y=(LOW + HIGH)/2, a=30, t=None):
    t = t or p.V*.84
    p.stroke([(-w + t*.4, y - a*1.1, 72), (-w*.48, y + a, 'r', 1, .6), (0, y, -26), (w*.48, y - a, 'r', 1, .6), (w - t*.4, y + a*1.1, 72)], t, t)
@mark('\u0303')
def _(p): swing(p)
@mark('\u0304')
def _(p): p.bar(LOW + 52, -138, 138, max(p.H*.95, 46))
@mark('\u0305')
def _(p): p.bar(LOW + 52, -250, 250, max(p.H*.95, 46))
@mark('\u0306')
def _(p): t = p.V*.82; p.stroke([(-116, HIGH, 'd'), (0, LOW + 6 + t/2, 'r'), (116, HIGH, 'u')], t, t)
@mark('\u0307')
def _(p): s = p.style.dot; p.box(-s/2, LOW + 14, s/2, LOW + 14 + s)
@mark('\u0308')
def _(p):
    s = p.style.dot * .95
    for x in (-50 - s/2, 50 + s/2): p.box(x - s/2, LOW + 14, x + s/2, LOW + 14 + s)
@mark('\u030a')
def _(p): r = 92 + p.V*.1; p.ring(-r, LOW - 32, r, LOW - 32 + 2*r, p.V*.72, p.V*.66, .5523)
@mark('\u030b')
def _(p):
    for d in (-70, 80): p.diag(d - 40, LOW, d + 52, HIGH, p.V*.9)
@mark('\u0327')
def _(p):
    t = p.V*.78; p.stroke([(6, 20, 'd'), (6, -44, 'd')], t, t); p.stroke([(4, -52 - t*.1, 'r'), (30, -52 - t*.1, 'r'), (88, -118, 'd'), (10, -182, 'l'), (-88, -170, 166)], t, t*.85)
@mark('\u0328')
def _(p): t = p.V*.8; p.stroke([(46, 14, 236), (-20, -110, 'd'), (58, -186, 'r'), (106, -178, 14)], t, t*.88)
@mark('\u20d7')
def _(p):
    from signs import arrow
    arrow(p, -210, 210, LOW + 70, r=86, t=p.style.op*.8)

HOSTS = 'AEIOUYNSZCGRWaeiouynszcgrw'
BELOW = '\u0327\u0328'
def composed():
    """Every accented letter of Latin-1 and Latin Extended-A that is one letter and one mark of ours."""
    for n in [*range(0xc0, 0x180), 0x218, 0x219, 0x1e80, 0x1e81, 0x1e82, 0x1e83, 0x1e84, 0x1e85, 0x1ef2, 0x1ef3]:
        seq = unicodedata.normalize('NFD', chr(n))
        if len(seq) == 2 and seq[0] in HOSTS and seq[1] in MARKS: yield chr(n), seq[0], seq[1]

# ---- Letters that are more than a letter and a mark
@letter('ø')
def _(p): LETTERS['o'](p); w = p.w(488); p.diag(-6, -44, w + 6, X + 44, p.style.op*.88)
@letter('Ø')
def _(p): LETTERS['O'](p); w = p.w(646); p.diag(22, -52, w - 22, CAP + 52, p.style.op*.92)
@letter('ł')
def _(p):
    LETTERS['l'](p); p.line((p.V/2 - 128, 316), (p.V/2 + 128, 456), w=p.style.op*.95)
@letter('Ł')
def _(p):
    LETTERS['L'](p); p.line((p.V/2 - 120, 266), (p.V/2 + 200, 446), w=p.style.op)
@letter('đ')
def _(p): LETTERS['d'](p); w = p.w(478); p.bar(ASC - 116, w - 300, w + 60, p.H*.85)
@letter('Đ', 'Ð')
def _(p): LETTERS['D'](p); p.bar(CAP*.515, -76, 290, p.H*.95)
@letter('ð')
def _(p):
    w = p.w(484); V, H, o = p.V, p.H, p.o; t = X*.92
    p.ring(0, -o, w, t + o); p.stroke([(w*.24, ASC - 6, -24), (w - V/2, X*.52, 'd'), (w - V/2, X*.4, 'd')]); p.line((w*.28, 556), (w*.86, 706), w=p.style.op*.88)
@letter('þ')
def _(p): p.upright(p.V/2, DESC, ASC); bowl(p, p.V/2, p.w(478))
@letter('Þ')
def _(p):
    from letters import lobes
    p.upright(p.V/2, 0, CAP, 'foot'); lobes(p, p.w(524), CAP*.20, CAP*.80)
@letter('ß')
def _(p):
    w = p.w(486); V, H, o = p.V, p.H, p.o; T = ASC + o - H/2; m = 404
    p.stroke([(V/2, 0, 'u'), (V/2, 520, 'u'), (w*.46, T, 'r'), (w - V/2 - 42, (T + m)/2 + 14, 'd'), (w*.56, m, 208), (w*.46, m - 22, 208, .9)])
    p.stroke([(w*.48, m - 14, 'r', .9), (w*.54, m - 14, 'r', .95), (w - V/2, m/2 + 4, 'd'), (w*.53, H/2 - o, 'l'), (w*.36, H/2 - o, 'l')]); p.foot(V/2)
def pair(p, a, b, over):
    """Two letters that share a side: over is how far the second reaches back into the first."""
    q = Hand(p.style, p.slant, p.caps); LETTERS[a](q); x = q.ink().bounds[2]
    r = Hand(p.style, p.slant, p.caps); LETTERS[b](r); p.add(q); p.add(r, x - over - r.ink().bounds[0])
@letter('æ')
def _(p): pair(p, 'a', 'e', p.V)
@letter('œ')
def _(p): pair(p, 'o', 'e', p.V)
@letter('Œ')
def _(p):
    w = p.w(596); V, H, o = p.V, p.H, p.o
    p.stroke([(w*.62, CAP - H/2, 'l'), (V/2, CAP/2, 'd'), (w*.62, H/2, 'r')]); q = Hand(p.style, p.slant, True); LETTERS['E'](q); p.add(q, w*.62 - V*.1)
@letter('Æ')
def _(p):
    w = p.w(860, .8); V, H = p.V, p.H; x = w*.50
    p.stem(x + V/2, 0, CAP); p.bar(CAP - H/2, w*.36, w - 12); p.bar(CAP*.515, x, w - 40); p.bar(H/2, x, w); p.foot(x + V/2, 0, r=0)
    p.diag(0, 0, w*.40, CAP, V*p.thin, -1, 0); p.bar(CAP*.235, w*.14, x + V/2, H*.94)
@letter('ª')
def _(p): small(p, 'a')
@letter('º')
def _(p): small(p, 'o')
def small(p, c):
    from styles import small as thick
    q = Hand(thick(p.style)); LETTERS[c](q); p.add(q, 0, FIG - X*.6, .6)
