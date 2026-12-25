"""The pen of Blaze Sans and Blaze Serif: centre lines become outlines, and outlines become TrueType curves.

A centre line is a list of nodes (x, y, direction, thickness, tension). The direction is r, u, l, d or degrees.
Between two nodes runs one curve. Its handles point to the corner where the two directions meet, and the tension
says how far they reach: .55 is a circle, 1 is the corner itself. Blaze sits near .65, which makes flat sides.
"""
import math
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, box
from shapely.affinity import affine_transform
from shapely.geometry.polygon import orient
from fontTools.cu2qu import curve_to_quadratic

COMPASS = dict(r=0, u=90, l=180, d=270)
UPM = 2000        # twice the drawing grid, so that rounding never shows
SCALE = UPM / 1000
FOLD = .24        # radius of a round where a curve folds, in parts of the thickness

def heading(d):
    a = math.radians(COMPASS.get(d, d))
    return round(math.cos(a), 9), round(math.sin(a), 9)

def reach(p, d, q, e):
    """How far p can go along d before it meets the tangent of q. Curves that bend twice have no such corner."""
    cross = d[0] * e[1] - d[1] * e[0]
    v = (q[0] - p[0], q[1] - p[1])
    along = abs(v[0] * d[0] + v[1] * d[1])
    if abs(cross) < 1e-6: return along
    t = (v[0] * e[1] - v[1] * e[0]) / cross
    u = (v[0] * d[1] - v[1] * d[0]) / cross      # q goes back this far
    return t if t > 0 and u < 0 and t < 3 * math.hypot(*v) else along

class Pen:
    """Collects the parts of one letter. slant leans the centre lines before they get their thickness."""
    def __init__(self, V, H, tension=.64, slant=0):
        self.V, self.H, self.k, self.slant, self.parts = V, H, tension, slant, []

    def lean(self, pts): return [(x + self.slant * y, y) for x, y in pts]

    def poly(self, *pts):
        self.parts.append(Polygon(self.lean(pts)).buffer(0)); return self

    def box(self, x0, y0, x1, y1): return self.poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))

    def stem(self, x, y0, y1, w=None):
        """An upright stroke around x."""
        h = (w or self.V) / 2
        return self.box(x - h, y0, x + h, y1)

    def bar(self, y, x0, x1, w=None):
        h = (w or self.H) / 2
        return self.box(x0, y - h, x1, y + h)

    def ends(self, x0, y0, x1, y1, w, e0, e1):
        """The middles of the two level ends of a slanted stroke, and half their width."""
        h = w / 2
        for _ in range(30):      # the width of a level end depends on the slope, which depends on that width
            c0, c1 = x0 - e0 * h, x1 - e1 * h
            h = w * math.hypot(c1 - c0, y1 - y0) / abs(y1 - y0) / 2
        return c0, c1, h

    def diag(self, x0, y0, x1, y1, w=None, e0=0, e1=0, left=None):
        """A slanted stroke with level ends, w thick. Each x is the middle of its end; with e -1 or 1 it is the left or right corner."""
        c0, c1, h = self.ends(x0, y0, x1, y1, w or self.V, e0, e1)
        self.poly((c0 - h, y0), (c0 + h, y0), (c1 + h, y1), (c1 - h, y1))
        if left is not None: self.parts[-1] = self.parts[-1].intersection(Polygon(self.lean([(left, -2000), (5000, -2000), (5000, 3000), (left, 3000)])))
        return self

    def line(self, *pts, w=None, close=False, cap='flat', mitre=5):
        """Straight strokes of one thickness with sharp corners."""
        pts = self.lean(pts)
        g = Polygon(pts).exterior if close else LineString(pts)
        self.parts.append(g.buffer((w or self.H) / 2, cap_style=cap, join_style='mitre', mitre_limit=mitre)); return self

    def samples(self, nodes, n=40):
        """Points, directions and thicknesses along a centre line."""
        nodes = [tuple(q) + (None, 1, None)[len(q) - 2:] for q in nodes]
        P, D, F = [], [], []
        for (x0, y0, d0, f0, k0), (x1, y1, d1, f1, _) in zip(nodes, nodes[1:]):
            a, b = np.array([x0, y0], float), np.array([x1, y1], float)
            flat = (b - a) / math.dist(a, b)
            u = np.array(heading(d0)) if d0 is not None else flat
            v = np.array(heading(d1)) if d1 is not None else flat
            straight = abs(u @ flat) > 1 - 1e-7 and abs(v @ flat) > 1 - 1e-7
            k = k0 or self.k
            c = a + u * k * reach(a, u, b, v)
            e = b - v * k * reach(b, -v, a, -u)
            t = np.linspace(0, 1, 2 if straight and f0 == f1 else n + 1)[:, None]; s = 1 - t
            if straight: c, e = a + (b - a) / 3, b - (b - a) / 3
            P.append(s**3 * a + 3*s*s*t * c + 3*s*t*t * e + t**3 * b)
            d = 3*s*s * (c - a) + 6*s*t * (e - c) + 3*t*t * (b - e)
            D.append(d / np.hypot(*d.T)[:, None])
            F.append(f0 + (f1 - f0) * (3*t*t - 2*t**3)[:, 0])
        return P, D, F

    def stroke(self, nodes, V=None, H=None, clip=None):
        """A curved stroke: V thick where it runs upright, H thick where it runs level."""
        V, H = V or self.V, H or self.H
        quads, folds, beyond = [], [], []
        runs = list(zip(*self.samples(nodes)))
        for P, D, F in runs:
            lean = np.array([[1, self.slant], [0, 1]])
            P, D = P @ lean.T, D @ lean.T
            D = D / np.hypot(*D.T)[:, None]
            # The pen is an ellipse, V wide and H high. This is where it touches the outline: offsets at right angles would
            # give the same thickness, but a dent wherever the thickness changes quickly
            N = np.stack([-D[:, 1] * V*V, D[:, 0] * H*H], 1) * (F / 2 / np.hypot(V * D[:, 1], H * D[:, 0]))[:, None]
            L, R = P + N, P - N
            step = np.hypot(*np.diff(P, axis=0).T)
            for side in (L, R): folds += list(side[1:][np.einsum('ij,ij->i', np.diff(side, axis=0), D[1:]) < .3 * step])
            quads.append(np.stack([L[:-1], L[1:], R[1:], R[:-1]], 1))
        if self.slant and math.dist(nodes[0][:2], nodes[-1][:2]) > 1:
            # An upright stroke ends level also when it leans: draw it longer, cut it at its height
            for (P, D, F), i, q in ((runs[0], 0, -1), (runs[-1], -1, 1)):
                if abs(D[i][0]) > 1e-6: continue
                up = q * np.sign(D[i][1]); w = math.hypot(V, H * self.slant) / math.hypot(1, self.slant) * F[i] / 2; x, y = P[i][0] + self.slant * P[i][1], P[i][1]; far = w * abs(self.slant) * 1.2 * up
                h = w * math.hypot(1, self.slant); quads.append(np.array([[(x + s*h + self.slant*f, y + f) for s, f in ((-1, -far), (1, -far), (1, far), (-1, far))]]))
                beyond.append(box(x - 2*w, min(y, y + 2*far), x + 2*w, max(y, y + 2*far)))
        quads = np.concatenate(quads)
        hull = shapely.convex_hull(shapely.multipoints(quads.reshape(-1, 2), indices=np.repeat(np.arange(len(quads)), 4)))
        ink = shapely.union_all(hull)
        # Where the line bends more sharply than half its thickness, its inner side folds into a corner. Round it
        if folds:
            r = FOLD * V; near = shapely.multipoints(folds).buffer(r)
            full = ink.buffer(r, quad_segs=48).buffer(-r, quad_segs=48)
            ink = shapely.union_all([ink, *(q.buffer(.05) for q in shapely.get_parts(full.difference(ink)) if q.area > 3 and q.intersects(near))])
        if beyond: ink = ink.difference(shapely.union_all(beyond))
        if clip: ink = ink.intersection(box(-5000, clip[0], 5000, clip[1]))
        self.parts.append(ink); return self

    def ring(self, x0, y0, x1, y1, V=None, H=None, k=None):
        """An oval that just fills the given box."""
        V, H = V or self.V, H or self.H
        l, r, b, t = x0 + V/2, x1 - V/2, y0 + H/2, y1 - H/2
        mx, my = (l + r) / 2, (b + t) / 2
        return self.stroke([(l, my, 'u', 1, k), (mx, t, 'r', 1, k), (r, my, 'd', 1, k), (mx, b, 'l', 1, k), (l, my, 'u')], V, H)

    def disc(self, x, y, r):
        a = np.linspace(0, 2 * math.pi, 161)[:-1]
        self.parts.append(Polygon(self.lean(zip(x + r * np.cos(a), y + r * np.sin(a))))); return self

    def cut(self, shape):
        """Take a shape, or the ink of another pen, out of everything so far."""
        self.parts = [self.ink().difference(shape.ink() if isinstance(shape, Pen) else shape)]; return self

    def within(self, *pts):
        """Keep only what lies inside this shape."""
        self.parts = [self.ink().intersection(Polygon(self.lean(pts)))]; return self

    def keep(self, y0, y1):
        self.parts = [self.ink().intersection(box(-9000, y0, 9000, y1))]; return self

    def add(self, other, dx=0, dy=0, scale=1):
        """Put the ink of another drawing here."""
        ink = other.ink() if isinstance(other, Pen) else other
        self.parts.append(affine_transform(ink, [scale, 0, 0, scale, dx, dy])); return self

    def turned(self, other, w, h):
        """Another drawing, turned upside down in a box w by h."""
        self.parts.append(affine_transform(other.ink(), [-1, -self.slant, 0, -1, w + self.slant * h, h])); return self

    def ink(self):
        ink = shapely.union_all(self.parts, grid_size=1e-3) if self.parts else Polygon()
        # Slits, slivers and pinholes left by the union are not drawings
        for d in (.05, -.05): ink = ink.buffer(d, join_style='mitre', mitre_limit=20)
        polys = [Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area > 30]) for p in shapely.get_parts(ink) if p.geom_type == 'Polygon' and p.area > 30]
        return shapely.multipolygons(polys) if polys else Polygon()

# ---- From dense polygons to curves

def unit(v): return v / (math.hypot(*v) or 1)
def angle(u, v): return math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u @ v))

def fit_cubic(P, u, v, tol, depth=0):
    """Cubics through the points P that start along u and end along v."""
    a, b = P[0], P[-1]
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); L = s[-1]; t = s / L
    best = None
    for _ in range(6):
        r = 1 - t
        B1, B2 = 3*r*r*t, 3*r*t*t
        rest = P - np.outer(r**3 + B1, a) - np.outer(B2 + t**3, b)
        A = np.stack([np.outer(B1, u).ravel(), np.outer(-B2, v).ravel()], 1)
        (x, y), *_ = np.linalg.lstsq(A, rest.ravel(), rcond=None)
        if not (0 < x < 1.5 * L and 0 < y < 1.5 * L): x = y = L / 3
        c, e = a + x * u, b - y * v
        Q = np.outer(r**3, a) + np.outer(B1, c) + np.outer(B2, e) + np.outer(t**3, b)
        worst = np.hypot(*(Q - P).T)
        if best is None or worst.max() < best[0]: best = worst.max(), (a, c, e, b)
        if worst.max() < tol * .3: break
        d1 = np.outer(3*r*r, c - a) + np.outer(6*r*t, e - c) + np.outer(3*t*t, b - e)
        t = np.clip(t - ((Q - P) * d1).sum(1) / np.maximum((d1 * d1).sum(1), 1e-9), 0, 1); t[0], t[-1] = 0, 1
        if (np.diff(t) <= 0).any(): break
    if best[0] <= tol or len(P) < 5 or depth > 6: return [best[1]]
    m = int(np.clip(np.searchsorted(s, L / 2), 2, len(P) - 3))
    d = unit(P[m + 1] - P[m - 1])
    return fit_cubic(P[:m + 1], u, d, tol, depth + 1) + fit_cubic(P[m:], d, v, tol, depth + 1)

def contour(ring, slant=0, tol=.22, corner=11):
    """One ring as a list of ('line', point) and ('curve', off points..., point), beginning with its first point."""
    P = np.array(shapely.simplify(shapely.linearrings(ring), .003).coords)[:-1]
    keep = np.hypot(*(P - np.roll(P, 1, 0)).T) > .12
    P = P[keep]; n = len(P)
    E = np.roll(P, -1, 0) - P; L = np.hypot(*E.T); U = E / L[:, None]
    turn = [angle(U[i - 1], U[i]) for i in range(n)]
    # A long edge is a line. A short one between bends of the same kind belongs to a curve
    def straight(i):
        j = (i + 1) % n
        return L[i] > 24 or abs(turn[i]) > corner and abs(turn[j]) > corner or L[i] > 4 * max(min(L[i - 1], L[j]), 1.5)
    line = [straight(i) for i in range(n)]
    cut = [abs(turn[i]) > corner or line[i] or line[i - 1] for i in range(n)]
    # Points where a curve is highest, lowest, leftmost or rightmost stay on the outline
    for i in range(n):
        for axis in (0, 1):
            if not cut[i] and U[i - 1][axis] * U[i][axis] <= 0 and abs(U[i][axis]) + abs(U[i - 1][axis]) > 0: cut[i] = 'xy'[axis]
    knots = [i for i in range(n) if cut[i]]
    if not knots: knots = [0]
    knots = [i for j, i in enumerate(knots) if not (isinstance(cut[i], str) and (i - knots[j - 1]) % n == 1 and cut[knots[j - 1]] == cut[i])] or knots
    def tangent(i, after):
        """The direction of the outline at a knot."""
        if isinstance(cut[i], str): return unit(np.array([0, U[i][1] + U[i-1][1]]) if cut[i] == 'x' else np.array([U[i][0] + U[i-1][0], 0]))
        if abs(turn[i]) <= corner:
            if line[i] != line[i - 1]: return U[i] if line[i] else U[i - 1]
            return unit(U[i] + U[i - 1])
        # At a corner, carry on the bend of the first two edges
        a, b = (U[i], U[(i + 1) % n]) if after else (U[i - 1], U[i - 2])
        s = (L[i], L[(i + 1) % n]) if after else (L[i - 1], L[i - 2])
        if abs(angle(a, b)) > corner: return a
        return unit(a - (b - a) * s[0] / (s[0] + s[1]))
    out = []
    for j, i in enumerate(knots):
        e = knots[(j + 1) % len(knots)]
        m = (e - i) % n or n
        if m == 1: out.append(('line', P[e])); continue
        pts = P[[(i + q) % n for q in range(m + 1)]]
        for cubic in fit_cubic(pts, tangent(i, True), tangent(e, False), tol):
            q = curve_to_quadratic([tuple(c) for c in cubic], tol)
            out.append(('curve', *map(np.array, q[1:])))
    # Lines that carry on in the same direction are one line
    k = 0
    while k < len(out) and len(out) > 2:
        a, b, c = out[k - 2][-1], out[k - 1], out[k]
        if b[0] == c[0] == 'line' and abs(angle(unit(b[1] - a), unit(c[1] - b[1]))) < .25: del out[k - 1]; k = max(0, k - 1)
        else: k += 1
    return out

def draw(ink, pen):
    """Send an outline to a TrueType pen, on the grid of the font."""
    def g(p): return round(p[0] * SCALE), round(p[1] * SCALE)
    for poly in shapely.get_parts(ink):
        if poly.is_empty: continue
        poly = orient(poly, sign=-1)
        for ring in [poly.exterior, *poly.interiors]:
            parts = contour(ring.coords)
            at = g(parts[-1][-1]); pen.moveTo(at)
            for i, (kind, *pts) in enumerate(parts):
                pts = [g(p) for p in pts]
                if kind == 'line' or all(p == pts[0] for p in pts):
                    if pts[-1] != at and i < len(parts) - 1: pen.lineTo(pts[-1])
                else: pen.qCurveTo(*pts)
                at = pts[-1]
            pen.closePath()

def edges(ink, ys, slant=0):
    """For each height, the leftmost and rightmost ink, with the slant taken out. Nothing there is nan."""
    left, right = np.full(len(ys), np.nan), np.full(len(ys), np.nan)
    for poly in shapely.get_parts(ink):
        c = np.array(poly.exterior.coords)
        a, b = c[:-1], c[1:]
        for i, y in enumerate(ys):
            hit = (np.minimum(a[:, 1], b[:, 1]) <= y) & (np.maximum(a[:, 1], b[:, 1]) > y)
            if not hit.any(): continue
            p, q = a[hit], b[hit]
            x = p[:, 0] + (y - p[:, 1]) / (q[:, 1] - p[:, 1]) * (q[:, 0] - p[:, 0]) - slant * y
            left[i], right[i] = np.nanmin([left[i], x.min()]), np.nanmax([right[i], x.max()])
    return left, right
