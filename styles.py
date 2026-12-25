"""What makes a style: two families, five weights. Lengths are in thousandths of the font size."""
from types import SimpleNamespace

WEIGHTS = dict(Light=300, Regular=400, Medium=500, SemiBold=600, Bold=700)

# Thickness of upright and level strokes, white beside an upright stroke, width of a space
SANS = dict(Light=(56, 51, 78, 246), Regular=(80, 71, 71, 240), Medium=(95, 83, 65, 236), SemiBold=(113, 97, 58, 232), Bold=(133, 111, 53, 230))
SERIF = dict(Light=(62, 33, 0, 236), Regular=(82, 39, 0, 230), Medium=(97, 44, 0, 226), SemiBold=(115, 50, 0, 222), Bold=(136, 57, 0, 218))

def style(family, weight):
    serif = family == 'Serif'
    V, H, side, space = (SERIF if serif else SANS)[weight]
    s = SimpleNamespace(family=family, weight=weight, serif=serif, V=V, H=H, side=side, space=space)
    s.CV, s.CH = V * 1.07, H * 1.04           # capitals are a little heavier, since there is more white in them
    s.side_caps = side * 1.16
    s.least = side * 1.05                       # the smallest gap that kerning may leave
    s.o = 9                                    # how far rounds pass the lines
    s.dot = V * 1.17
    s.point = 1.2                              # width of the flat tip of v, A, W: parts of a stem
    s.wide = s.wide_caps = 1
    s.slant = .19                              # mathematical italic
    if serif:
        s.k, s.thin, s.join, s.tail = .64, .52, .5, .45
        s.slab, s.slab_caps, s.tip, s.wedge, s.flag = 46, 54, 24, 58, 34
        s.op = H * 1.2
    else:
        s.k, s.thin, s.join, s.tail = .68, .95, .62, 1
        s.op = V * .87
    return s

def small(s, k=.6):
    """The same style for drawings that are made k times smaller: thicker, so that they keep their colour."""
    n = SimpleNamespace(**vars(s)); f = .86 / k
    for a in ('V', 'H', 'CV', 'CH', 'dot', 'op', 'side', 'side_caps'): setattr(n, a, getattr(s, a) * f)
    n.V = n.CV = min(n.V, 176); n.H = n.CH = min(n.H, 140); n.wide = n.wide_caps = 1.02
    return n
