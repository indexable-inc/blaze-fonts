"""The white between letters, measured from their shapes: side bearings and kerning.

The side of a letter is looked at from the left or right in the zone where neighbours meet. Its white is the mean
distance from its outermost point, and no deeper than DEPTH. A straight stem has none and gets the full side
bearing; a round or an open side has some already and gets less.
"""
import numpy as np
import shapely
from shapely.affinity import translate
from pen import edges
from letters import X, CAP

DEPTH, SHARE = 120, .72

def rows(low, high, n=44): return np.linspace(low + 4, high - 4, n)

def bearings(ink, side, high, slant=0, low=0):
    """Left and right side bearing for ink, whose zone runs from low to high."""
    l, r = edges(ink, rows(low, high), slant)
    if np.isnan(l).all(): l, r = edges(ink, rows(*ink.bounds[1::2]), slant)
    x0, x1 = np.nanmin(l), np.nanmax(r)
    white = lambda d: np.minimum(np.nan_to_num(d, nan=DEPTH), DEPTH).mean() * SHARE
    return x0, side - white(l - x0), x1, side - white(x1 - r)

class Side:
    """What kerning needs to know about one glyph, or about several that share a class."""
    Y = np.arange(-200, 960, 20)
    def __init__(self, glyphs):
        l, r = zip(*[edges(g.ink, self.Y) for g in glyphs])
        with np.errstate(all='ignore'):
            import warnings; warnings.simplefilter('ignore')
            self.left = np.nanmin([a + g.dx for a, g in zip(l, glyphs)], 0)
            self.right = np.nanmin([g.advance - b - g.dx for b, g in zip(r, glyphs)], 0)
        self.high = max(min(g.ink.bounds[3], CAP) for g in glyphs[:1]); self.low = min(max(g.ink.bounds[1], 0) for g in glyphs[:1])

def thicken(d, k=2):
    """A row is also close to what stands just above and below it."""
    e = np.nan_to_num(d, nan=400.)
    return np.minimum.reduce([np.roll(e, i) + abs(i) * 9 for i in range(-k, k + 1)])

def kern(a, b, want, least, strength=.62, deep=250):
    """How much closer b should stand to a. want is the white between two stems, least the smallest gap."""
    gap = thicken(a.right) + thicken(b.left)
    zone = (Side.Y >= max(min(a.low, b.low), 0)) & (Side.Y <= max(min(a.high, b.high), X))
    white = np.minimum(gap[zone], deep).mean()
    move = strength * (want - white)
    move = max(move, least - gap.min())
    return move
