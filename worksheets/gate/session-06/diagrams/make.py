"""Session 6 abstract-reasoning diagrams: SPATIAL reasoning (nets of cubes, paper folding and hole
punching, views of cube stacks), plus retrieval puzzles from Sessions 1-5 drawn with tools/gate_ar.py.
File names: ar-d1..d5 graded Part D; ar-s01..s12 the AR Sprint (printed order S1..S12 is s01, s02, s04,
s03, s06, s08, s05, s07, s10, s12, s09, s11); ar-t* mini-test; ar-g1 challenge; ar-x* Extension;
ar-h* home set.
Run from the repo root:
    python3 worksheets/gate/session-06/diagrams/make.py

gate_ar.py cannot draw 3D figures, so this script has its own helpers. Every answer is COMPUTED, not
typed in by hand:
  * nets are folded in code (each square gets an outward normal and two in-face direction vectors);
    a cube view is valid only if some rotation of the folded cube shows exactly those three faces with
    those symbol orientations; opposite faces come from the fold; a 'net' is valid only if its six
    squares land on six different faces;
  * paper folding is simulated by clipping the paper polygon at each fold line; holes are unfolded
    by reflecting them back across the fold lines in reverse order (only where paper really was);
  * cube-stack views are computed from the height map (top / front / right side).
The script asserts that exactly one option matches and that no two options look alike, then prints
the answer letters, which must match answers.md.
"""
import itertools
import math
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import (Item, sequence, matrix, odd_one_out, analogy, save, check_unique,  # noqa: E402
                     svg, INK, FILL)

OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}
LET = 'ABCDE'
DARK, MID, LIGHT, WHITE = '#262626', '#9a9a9a', '#e6e6e6', '#ffffff'



def mv(options, frm, to):
    """Move the correct option from letter frm to letter to (swapping), to spread answer letters."""
    o = list(options)
    i, j = LET.index(frm), LET.index(to)
    o[i], o[j] = o[j], o[i]
    return o, to


def P(name):
    return os.path.join(OUT, name)


def label(x, y, t, size=15, weight=700, anchor='middle'):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{INK}">{t}</text>'


def poly(pts, fill, sw=1.8, extra=''):
    s = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return f'<polygon points="{s}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'


def sep_line(y, w):
    return f'<line x1="16" y1="{y}" x2="{w - 16}" y2="{y}" stroke="#bdbdbd" stroke-width="1.2"/>'


# =====================================================================================
# 1. CUBE NETS
# =====================================================================================
def vadd(a, b): return tuple(x + y for x, y in zip(a, b))
def vneg(a): return tuple(-x for x in a)
def vmul(a, k): return tuple(x * k for x in a)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def matvec(M, v): return tuple(sum(M[i][j] * v[j] for j in range(3)) for i in range(3))


def fold(cells):
    """cells: list of (col, row) squares of a net. Paper lies flat, printed side up, viewer above (+z);
    screen right = +x, screen down = -y. The first square becomes the face with outward normal +z and
    the rest fold DOWN so the printed side ends up outside. Returns {cell: (n, r, d)} where n = outward
    normal, r = 3D direction of the net's +col direction on that face, d = of the +row direction."""
    start = cells[0]
    out = {start: ((0, 0, 1), (1, 0, 0), (0, -1, 0))}
    todo = [start]
    cs = set(cells)
    while todo:
        c = todo.pop()
        n, r, d = out[c]
        for (dc, dr), (nn, rr, ddd) in {
            (1, 0): (r, vneg(n), d), (-1, 0): (vneg(r), n, d),
            (0, 1): (d, r, vneg(n)), (0, -1): (vneg(d), r, n)}.items():
            nb = (c[0] + dc, c[1] + dr)
            if nb in cs and nb not in out:
                out[nb] = (nn, rr, ddd)
                todo.append(nb)
    return out


def is_cube_net(cells):
    f = fold(cells)
    return len(cells) == 6 and len(f) == 6 and len({v[0] for v in f.values()}) == 6


def rotations():
    """The 24 proper rotations of a cube as integer matrices."""
    out = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            M = [[0] * 3 for _ in range(3)]
            for i in range(3):
                M[i][perm[i]] = signs[i]
            det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                   + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
            if det == 1:
                out.append(M)
    assert len(out) == 24
    return out


ROTS = rotations()
SLOTS = {'top': (0, 0, 1), 'left': (1, 0, 0), 'right': (0, 1, 0)}   # what the isometric drawing shows

# symbols: name -> (rotational symmetry order, primitives in local coords p (right), q (up), in [-1, 1])
def circle_pts(cx, cy, r, n=28):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


SYMBOLS = {
    'blank': (4, []),
    'dark': (4, [([(-1, -1), (1, -1), (1, 1), (-1, 1)], DARK)]),
    'dot': (4, [(circle_pts(0, 0, .3), DARK)]),
    'ring': (4, [(circle_pts(0, 0, .62), WHITE), (circle_pts(0, 0, .32), WHITE)]),
    'plus': (4, [([(-.2, -.7), (.2, -.7), (.2, -.2), (.7, -.2), (.7, .2), (.2, .2), (.2, .7), (-.2, .7), (-.2, .2),
                   (-.7, .2), (-.7, -.2), (-.2, -.2)], DARK)]),
    'square': (4, [([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)], MID)]),
    'arrow': (1, [([(0, .75), (.55, .1), (.2, .1), (.2, -.7), (-.2, -.7), (-.2, .1), (-.55, .1)], DARK)]),
    'half': (1, [([(-1, 1), (1, 1), (1, -1)], DARK)]),          # dark triangle in the 'up-right' half
    'bar': (2, [([(-.18, -.75), (.18, -.75), (.18, .75), (-.18, .75)], DARK)]),
    'tri': (1, [([(0, .65), (.6, -.5), (-.6, -.5)], WHITE)]),   # white triangle pointing 'up'
}


def net_dirs(cell_frame, rot):
    """3D 'up' direction of a symbol drawn on a net square, turned rot quarter-turns clockwise."""
    n, r, d = cell_frame
    return [vneg(d), r, d, vneg(r)][rot % 4]


def canon(name, up, normal):
    k = SYMBOLS[name][0]
    if k == 4:
        return None
    if k == 2:
        return max(up, vneg(up))
    return up


def view_spec(net, M):
    """net: list of (cell, symbol, rot). Returns the visible faces after applying rotation M:
    {slot: (symbol, up3)}."""
    cells = [c for c, _, _ in net]
    f = fold(cells)
    out = {}
    for c, s, rot in net:
        n = matvec(M, f[c][0])
        for slot, v in SLOTS.items():
            if n == v:
                out[slot] = (s, matvec(M, net_dirs(f[c], rot)))
    return out


def view_sig(spec):
    return tuple((slot, spec[slot][0], canon(spec[slot][0], spec[slot][1], SLOTS[slot])) for slot in ('top', 'left', 'right'))


def valid_views(net):
    return {view_sig(view_spec(net, M)) for M in ROTS}


def opposite(net, cell):
    f = fold([c for c, _, _ in net])
    target = vneg(f[cell][0])
    return [c for c in f if f[c][0] == target][0]


def iso(p, S, ox, oy):
    x, y, z = p
    return (ox + (y - x) * 0.866 * S, oy + ((x + y) * 0.5 - z) * S)


DEFAULT_UP = {'top': (-1, -1, 0), 'left': (0, 0, 1), 'right': (0, 0, 1)}
SHADE = {'top': WHITE, 'left': WHITE, 'right': WHITE}


def draw_cube(spec, ox, oy, S=46):
    """Isometric cube (side S) centred at (ox, oy); spec = {slot: (symbol, up3 or None)}."""
    out = []
    for slot in ('top', 'left', 'right'):
        n = SLOTS[slot]
        name, up = spec[slot]
        if up is None or SYMBOLS[name][0] == 4:
            up = DEFAULT_UP[slot]
            if slot == 'top':
                up = (0, -1, 0)
        right = cross(up, n)
        c = vmul(n, .5)
        corners = [vadd(c, vadd(vmul(right, .5 * a), vmul(up, .5 * b))) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append(poly([iso(p, S, ox, oy) for p in corners], SHADE[slot], 2))
        for pts, fill in SYMBOLS[name][1]:
            sc = .5 if fill != DARK or name not in ('dark', 'half') else .5
            q3 = [vadd(c, vadd(vmul(right, sc * a), vmul(up, sc * b))) for a, b in pts]
            out.append(poly([iso(p, S, ox, oy) for p in q3], fill, 1.4))
    return '\n'.join(out)


def draw_symbol_2d(name, rot, cx, cy, half):
    """A symbol on a flat square centred (cx, cy), half-side 'half', turned rot quarter-turns clockwise."""
    out = []
    a = math.radians(90 * rot)
    for pts, fill in SYMBOLS[name][1]:
        q = []
        for p, w in pts:
            # local up = screen up; rotate clockwise on screen
            sx, sy = p, -w
            rx, ry = sx * math.cos(a) - sy * math.sin(a), sx * math.sin(a) + sy * math.cos(a)
            q.append((cx + rx * half, cy + ry * half))
        out.append(poly(q, fill, 1.4))
    return '\n'.join(out)


def draw_net(net, ox, oy, cs=34, sw=2):
    out = []
    for (c, r), s, rot in net:
        x, y = ox + c * cs, oy + r * cs
        out.append(f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" fill="#fff" stroke="{INK}" stroke-width="{sw}"/>')
        if s == 'dark':
            out.append(f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" fill="{DARK}" stroke="{INK}" stroke-width="{sw}"/>')
        else:
            out.append(draw_symbol_2d(s, rot, x + cs / 2, y + cs / 2, cs / 2))
    return '\n'.join(out)


def net_size(net, cs=34):
    cols = max(c for (c, r), _, _ in net) + 1
    rows = max(r for (c, r), _, _ in net) + 1
    return cols * cs, rows * cs


def net_to_cube_puzzle(name, net, option_specs, letter, mode='can'):
    """Net on the left, five cubes A-E on the right. mode 'can': exactly one option is a view of the
    folded net; mode 'cannot': exactly one option is NOT."""
    valid = valid_views(net)
    sigs = [view_sig(s) for s in option_specs]
    assert len(set(sigs)) == 5, f'{name}: two options alike'
    ok = [LET[i] for i, s in enumerate(sigs) if (s in valid) == (mode == 'can')]
    assert ok == [letter], f'{name}: expected {letter}, got {ok}'
    nw, nh = net_size(net)
    S = 40
    gap = 88
    w = 30 + nw + 40 + 5 * gap + 10
    h = max(nh + 20, 150)
    body = [draw_net(net, 20, (h - 20 - nh) / 2)]
    x0 = 30 + nw + 40 + gap / 2
    body.append(f'<line x1="{30 + nw + 18}" y1="10" x2="{30 + nw + 18}" y2="{h - 10}" stroke="#bdbdbd" stroke-width="1.2"/>')
    for i, s in enumerate(option_specs):
        cx = x0 + i * gap
        body.append(draw_cube(s, cx, 62, S))
        body.append(label(cx, 136, LET[i]))
    ANSWERS[name] = letter
    save(P(name + '.svg'), svg(int(w), int(h), '\n'.join(body)))


def net_row_puzzle(name, nets, letter, odd='not'):
    """Five nets A-E; exactly one is NOT a cube net."""
    flags = [is_cube_net([c for c, _, _ in n]) for n in nets]
    bad = [LET[i] for i, f in enumerate(flags) if not f]
    assert bad == [letter], f'{name}: expected only {letter} invalid, got {bad}'
    cs = 22
    sizes = [net_size(n, cs) for n in nets]
    gap = 26
    w = sum(s[0] for s in sizes) + gap * 4 + 40
    h = max(s[1] for s in sizes) + 44
    body = []
    x = 20
    for i, (n, (nw, nh)) in enumerate(zip(nets, sizes)):
        body.append(draw_net(n, x, 10 + (h - 44 - nh) / 2, cs, 1.8))
        body.append(label(x + nw / 2, h - 8, LET[i]))
        x += nw + gap
    ANSWERS[name] = letter
    save(P(name + '.svg'), svg(int(w), int(h), '\n'.join(body)))


def net_opposite_puzzle(name, net, target_cell, option_symbols, letter):
    """Net with a marked face; options are face symbols A-E: which is opposite the marked face?"""
    opp = opposite(net, target_cell)
    sym = {c: s for c, s, _ in net}
    hits = [LET[i] for i, s in enumerate(option_symbols) if s == sym[opp]]
    assert len(set(option_symbols)) == 5 and hits == [letter], (name, hits)
    nw, nh = net_size(net)
    cs = 34
    w = 40 + nw + 40 + 5 * 60
    h = max(nh + 20, 110)
    body = [draw_net(net, 20, (h - nh) / 2)]
    x0 = 40 + nw + 40
    body.append(f'<line x1="{40 + nw + 18}" y1="10" x2="{40 + nw + 18}" y2="{h - 10}" stroke="#bdbdbd" stroke-width="1.2"/>')
    for i, s in enumerate(option_symbols):
        x = x0 + i * 60
        body.append(f'<rect x="{x}" y="{h / 2 - 30}" width="{cs}" height="{cs}" fill="#fff" stroke="{INK}" stroke-width="2"/>')
        if s == 'dark':
            body.append(f'<rect x="{x}" y="{h / 2 - 30}" width="{cs}" height="{cs}" fill="{DARK}" stroke="{INK}" stroke-width="2"/>')
        else:
            body.append(draw_symbol_2d(s, 0, x + cs / 2, h / 2 - 30 + cs / 2, cs / 2))
        body.append(label(x + cs / 2, h / 2 + 26, LET[i]))
    ANSWERS[name] = letter
    save(P(name + '.svg'), svg(int(w), int(h), '\n'.join(body)))


def cube_to_net_puzzle(name, cube_spec, nets, letter):
    """A cube on the left; which of five nets A-E folds into it?"""
    sig = view_sig(cube_spec)
    hits = [LET[i] for i, n in enumerate(nets) if is_cube_net([c for c, _, _ in n]) and sig in valid_views(n)]
    assert hits == [letter], f'{name}: expected {letter}, got {hits}'
    cs = 22
    sizes = [net_size(n, cs) for n in nets]
    gap = 22
    lw = 110
    w = lw + sum(s[0] for s in sizes) + gap * 4 + 40
    h = max(max(s[1] for s in sizes) + 44, 140)
    body = [draw_cube(cube_spec, 55, 62, 40),
            f'<line x1="{lw}" y1="10" x2="{lw}" y2="{h - 10}" stroke="#bdbdbd" stroke-width="1.2"/>']
    x = lw + 20
    for i, (n, (nw, nh)) in enumerate(zip(nets, sizes)):
        body.append(draw_net(n, x, 10 + (h - 44 - nh) / 2, cs, 1.8))
        body.append(label(x + nw / 2, h - 8, LET[i]))
        x += nw + gap
    ANSWERS[name] = letter
    save(P(name + '.svg'), svg(int(w), int(h), '\n'.join(body)))


def spec_from(net, M):
    return view_spec(net, M)


def find_rot(net, top_cell, left_cell):
    """A rotation that puts top_cell on top and left_cell on the left (front)."""
    f = fold([c for c, _, _ in net])
    for M in ROTS:
        if matvec(M, f[top_cell][0]) == SLOTS['top'] and matvec(M, f[left_cell][0]) == SLOTS['left']:
            return M
    raise ValueError('faces not adjacent')


def edit(spec, **kw):
    s = dict(spec)
    for k, v in kw.items():
        s[k] = v
    return s


def turn_up(up, normal, q=1):
    """turn an in-face vector a quarter-turn (clockwise seen from outside) q times."""
    for _ in range(q % 4):
        up = cross(up, normal)   # up x n = 'right' as seen from outside = clockwise quarter-turn
    return up


# =====================================================================================
# 2. PAPER FOLDING AND HOLE PUNCHING (paper = unit square, screen coords, y down)
# =====================================================================================
def side(p, a, b):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def clip(polyg, a, b, keep_sign):
    out = []
    n = len(polyg)
    for i in range(n):
        p, q = polyg[i], polyg[(i + 1) % n]
        sp, sq = side(p, a, b) * keep_sign, side(q, a, b) * keep_sign
        if sp >= -1e-9:
            out.append(p)
        if (sp > 1e-9 and sq < -1e-9) or (sp < -1e-9 and sq > 1e-9):
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def reflect(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    fx, fy = a[0] + t * dx, a[1] + t * dy
    return (2 * fx - p[0], 2 * fy - p[1])


def inside(p, polyg):
    n = len(polyg)
    s = [side(p, polyg[i], polyg[(i + 1) % n]) for i in range(n)]
    return all(v >= -1e-9 for v in s) or all(v <= 1e-9 for v in s)


def simulate(folds, holes):
    """folds: list of (a, b, keep_sign): the part with side()*keep_sign < 0 is folded over onto the
    other part. Returns the list of polygons (before each fold and the final one) and the unfolded
    holes."""
    shapes = [[(0, 0), (1, 0), (1, 1), (0, 1)]]
    for a, b, k in folds:
        moved = clip(shapes[-1], a, b, -k)
        kept = clip(shapes[-1], a, b, k)
        # the folded-over part must land on paper (keeps every fold a clean 'half' fold)
        for p in moved:
            assert inside(reflect(p, a, b), kept), 'fold overhangs'
        shapes.append(kept)
    for h in holes:
        assert inside(h, shapes[-1])
    pts = list(holes)
    for i in range(len(folds) - 1, -1, -1):
        a, b, k = folds[i]
        before = shapes[i]
        new = list(pts)
        for q in pts:
            rq = reflect(q, a, b)
            if inside(rq, before) and side(rq, a, b) * k < -1e-9:
                new.append(rq)
        pts = new
    return shapes, pts


def holes_sig(pts):
    return tuple(sorted((round(x * 24), round(y * 24)) for x, y in pts))


def paper(pts, x, y, s, holes=(), dashed=None, fill=LIGHT, arrow=None):
    out = [poly([(x + px * s, y + py * s) for px, py in pts], fill, 2)]
    if dashed:
        (ax, ay), (bx, by) = clip_line(dashed, pts)
        out.append(f'<line x1="{x + ax * s:.1f}" y1="{y + ay * s:.1f}" x2="{x + bx * s:.1f}" y2="{y + by * s:.1f}" '
                   f'stroke="{INK}" stroke-width="1.8" stroke-dasharray="6 4"/>')
    if arrow:
        (fx, fy), (tx, ty) = arrow
        x1, y1, x2, y2 = x + fx * s, y + fy * s, x + tx * s, y + ty * s
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        cx, cy = mx - dy / L * s * .28, my + dx / L * s * .28   # bulge
        cx, cy = mx + dy / L * -s * .28, my - dx / L * -s * .28
        out.append(f'<path d="M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{INK}" stroke-width="1.8"/>')
        ang = math.atan2(y2 - cy, x2 - cx)
        for da in (2.6, -2.6):
            out.append(f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{x2 + 8 * math.cos(ang + da):.1f}" y2="{y2 + 8 * math.sin(ang + da):.1f}" stroke="{INK}" stroke-width="1.8"/>')
    for hx, hy in holes:
        out.append(f'<circle cx="{x + hx * s:.1f}" cy="{y + hy * s:.1f}" r="{max(3.2, s * .055):.1f}" fill="#fff" stroke="{INK}" stroke-width="1.6"/>')
    return '\n'.join(out)


def clip_line(line, polyg):
    """The part of the (infinite) fold line that lies on the paper polygon (convex)."""
    (ax, ay), (bx, by) = line
    lo, hi = -10.0, 10.0
    n = len(polyg)
    orient = 1 if sum(side(polyg[(i + 2) % n], polyg[i], polyg[(i + 1) % n]) for i in range(n)) > 0 else -1
    for i in range(n):
        p, q = polyg[i], polyg[(i + 1) % n]
        fa = side((ax, ay), p, q) * orient
        fb = side((bx, by), p, q) * orient
        if abs(fa - fb) < 1e-12:
            if fa < 0:
                return line
            continue
        t = fa / (fa - fb)
        if fb < fa:
            hi = min(hi, t)
        else:
            lo = max(lo, t)
    return (ax + lo * (bx - ax), ay + lo * (by - ay)), (ax + hi * (bx - ax), ay + hi * (by - ay))


def centroid(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def fold_puzzle(name, folds, holes, options, letter, s=64, opt_s=58):
    shapes, unfolded = simulate(folds, holes)
    target = holes_sig(unfolded)
    sigs = [holes_sig(o) for o in options]
    assert len(set(sigs)) == 5, f'{name}: two options alike'
    hits = [LET[i] for i, sg in enumerate(sigs) if sg == target]
    assert hits == [letter], f'{name}: expected {letter}, got {hits} (true holes {unfolded})'
    body = []
    x = 20
    for i, (a, b, k) in enumerate(folds):
        sh = shapes[i]
        moved_c = centroid(clip(sh, a, b, -k))
        to_c = reflect(moved_c, a, b)
        body.append(paper(sh, x, 14, s, dashed=(a, b), arrow=(moved_c, to_c)))
        body.append(f'<text x="{x + s + 12}" y="{14 + s / 2 + 6}" font-size="18" fill="{INK}">→</text>')
        x += s + 34
    body.append(paper(shapes[-1], x, 14, s, holes=holes))
    left_w = x + s + 10
    body.append(f'<line x1="{left_w + 6}" y1="8" x2="{left_w + 6}" y2="{s + 40}" stroke="#bdbdbd" stroke-width="1.2"/>')
    ox = left_w + 26
    for i, o in enumerate(options):
        body.append(paper([(0, 0), (1, 0), (1, 1), (0, 1)], ox + i * (opt_s + 18), 14, opt_s, holes=o, fill=WHITE))
        body.append(label(ox + i * (opt_s + 18) + opt_s / 2, 14 + opt_s + 20, LET[i]))
    w = ox + 5 * (opt_s + 18)
    ANSWERS[name] = letter
    save(P(name + '.svg'), svg(int(w), int(max(s, opt_s) + 46), '\n'.join(body)))
    return unfolded


# standard fold lines (keep_sign chosen so the named part moves)
V = ((0.5, 0), (0.5, 1))       # vertical midline
H = ((0, 0.5), (1, 0.5))       # horizontal midline
D1 = ((0, 0), (1, 1))          # main diagonal (top-left to bottom-right)
D2 = ((1, 0), (0, 1))          # other diagonal


def which_sign(line, point_that_stays):
    a, b = line
    return 1 if side(point_that_stays, a, b) > 0 else -1


def F(line, stays):
    return (line[0], line[1], which_sign(line, stays))


# =====================================================================================
# 3. CUBE STACKS
# =====================================================================================
def views(hmap):
    """hmap[(x, y)] = height. Front = looking from +x (its right = +y); right side = looking from +y
    (its right = -x); top = looking down with the front at the bottom (right = +y, down = +x)."""
    xs = sorted({x for x, _ in hmap}); ys = sorted({y for _, y in hmap})
    top = {(y, x) for (x, y), h in hmap.items() if h > 0}                       # (col, row)
    front = {(y, z) for (x, y), h in hmap.items() for z in range(h)}            # (col, level)
    rside = {(-x, z) for (x, y), h in hmap.items() for z in range(h)}
    return {'top': norm(top), 'front': norm(front, up=True), 'right': norm(rside, up=True)}


def norm(cells, up=False):
    mc = min(c for c, _ in cells); mr = min(r for _, r in cells)
    return frozenset((c - mc, r - mr) for c, r in cells)


def mirror(cells):
    m = max(c for c, _ in cells)
    return frozenset((m - c, r) for c, r in cells)


def draw_stack(hmap, ox, oy, S=26):
    cubes = [(x, y, z) for (x, y), h in hmap.items() for z in range(h)]
    cubes.sort(key=lambda c: (c[0] + c[1] + c[2], c[2]))
    out = []
    for x, y, z in cubes:
        def pt(dx, dy, dz):
            return iso((x + dx, y + dy, z + dz), S, ox, oy)
        out.append(poly([pt(0, 0, 1), pt(1, 0, 1), pt(1, 1, 1), pt(0, 1, 1)], WHITE, 1.6))     # top
        out.append(poly([pt(1, 0, 0), pt(1, 1, 0), pt(1, 1, 1), pt(1, 0, 1)], LIGHT, 1.6))     # front (+x)
        out.append(poly([pt(0, 1, 0), pt(1, 1, 0), pt(1, 1, 1), pt(0, 1, 1)], MID, 1.6))       # right (+y)
    return '\n'.join(out)


def draw_grid_view(cells, x, y, g=16, up=False):
    out = []
    if not cells:
        return ''
    R = max(r for _, r in cells)
    for c, r in cells:
        rr = (R - r) if up else r
        out.append(f'<rect x="{x + c * g}" y="{y + rr * g}" width="{g}" height="{g}" fill="{LIGHT}" stroke="{INK}" stroke-width="1.6"/>')
    return '\n'.join(out)


def stack_puzzle(name, hmap, which, options, letter, arrows=True):
    """options: list of (cells, up) grids. which: 'top' | 'front' | 'right'."""
    v = views(hmap)
    target = v[which]
    sigs = [frozenset(o) for o, _ in options]
    assert len(set(sigs)) == 5, f'{name}: options alike'
    hits = [LET[i] for i, s in enumerate(sigs) if s == target]
    assert hits == [letter], f'{name}: expected {letter}, got {hits}; target {sorted(target)}'
    S = 24
    xs = [x for x, _ in hmap]; ys = [y for _, y in hmap]
    mx, my = max(xs) + 1, max(ys) + 1
    hmax = max(hmap.values())
    ox = 30 + mx * .866 * S + 10
    oy = 18 + hmax * S
    body = [draw_stack(hmap, ox, oy, S)]
    # FRONT arrow points at the +x face; SIDE arrow at the +y face
    fx, fy = iso((mx + 1.3, my / 2, 0), S, ox, oy)
    tx, ty = iso((mx + .15, my / 2, 0), S, ox, oy)
    body.append(f'<line x1="{fx:.1f}" y1="{fy + 4:.1f}" x2="{tx:.1f}" y2="{ty + 4:.1f}" stroke="{INK}" stroke-width="2" marker-end="url(#ah)"/>')
    body.append(label(fx - 14, fy + 26, 'FRONT', 12))
    sx, sy = iso((mx / 2, my + 1.3, 0), S, ox, oy)
    tx2, ty2 = iso((mx / 2, my + .15, 0), S, ox, oy)
    body.append(f'<line x1="{sx:.1f}" y1="{sy + 4:.1f}" x2="{tx2:.1f}" y2="{ty2 + 4:.1f}" stroke="{INK}" stroke-width="2" marker-end="url(#ah)"/>')
    body.append(label(sx + 14, sy + 26, 'SIDE', 12))
    left_w = max(sx + 40, ox + my * .866 * S + 30)
    H = int(max(170, fy + 34, sy + 34))
    body.append(f'<line x1="{left_w}" y1="8" x2="{left_w}" y2="{H - 8}" stroke="#bdbdbd" stroke-width="1.2"/>')
    g = 16
    x = left_w + 24
    for i, (o, up) in enumerate(options):
        cw = (max(c for c, _ in o) + 1) * g
        ch = (max(r for _, r in o) + 1) * g
        body.append(draw_grid_view(o, x, (H - 30 - ch) / 2, g, up))
        body.append(label(x + cw / 2, H - 14, LET[i]))
        x += max(cw, 50) + 26
    defs = (f'<defs><marker id="ah" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">'
            f'<path d="M0,0 L8,4 L0,8 z" fill="{INK}"/></marker></defs>')
    ANSWERS[name] = letter
    save(P(name + '.svg'), svg(int(x), H, defs + '\n'.join(body)))


def grid(rows):
    """rows of strings, '#' = filled, row 0 at the top (for top views) -> cells (col, row)."""
    return frozenset((c, r) for r, line in enumerate(rows) for c, ch in enumerate(line) if ch == '#')


def elev(rows):
    """rows of strings, top row first, for front/side views -> cells (col, level) with level 0 = ground."""
    n = len(rows)
    return frozenset((c, n - 1 - r) for r, line in enumerate(rows) for c, ch in enumerate(line) if ch == '#')


def _mvwrap(fn, opt_index):
    def g(frm, to, *args, **kw):
        args = list(args)
        args[opt_index], letter = mv(args[opt_index], frm, to)
        args[-1] = letter
        return fn(*args, **kw)
    return g


net_row_puzzle_mv = _mvwrap(net_row_puzzle, 1)
net_to_cube_puzzle_mv = _mvwrap(net_to_cube_puzzle, 2)
fold_puzzle_mv = _mvwrap(fold_puzzle, 3)
stack_puzzle_mv = _mvwrap(stack_puzzle, 3)

# =====================================================================================
# PUZZLES

# =====================================================================================
# ---------- Worked example 1 (nets): a cross net; 'skip one' rule for opposite faces
WNET = [((1, 0), 'dot', 0), ((0, 1), 'ring', 0), ((1, 1), 'blank', 0), ((2, 1), 'plus', 0), ((3, 1), 'dark', 0),
        ((1, 2), 'square', 0)]
assert opposite(WNET, (1, 0)) == (1, 2) and opposite(WNET, (0, 1)) == (2, 1) and opposite(WNET, (1, 1)) == (3, 1)
nw, nh = net_size(WNET)
M = find_rot(WNET, (1, 0), (1, 1))
body = [draw_net(WNET, 20, 14),
        label(20 + nw / 2, nh + 34, 'net', 13, 400),
        f'<text x="{20 + nw + 22}" y="{14 + nh / 2 + 6}" font-size="22" fill="{INK}">→</text>',
        draw_cube(view_spec(WNET, M), 20 + nw + 100, 14 + nh / 2 - 6, 46),
        label(20 + nw + 100, nh + 34, 'one view of the cube', 13, 400)]
save(P('ar-worked-net.svg'), svg(int(20 + nw + 180), int(nh + 44), '\n'.join(body)))
# (no answer letter: it is a worked example)

# ---------- Worked example 2 (folding): fold in half left over right, punch one hole, unfold
shapes, un = simulate([F(V, (0.9, 0.5))], [(0.75, 0.3)])
assert holes_sig(un) == holes_sig([(0.75, 0.3), (0.25, 0.3)])
s = 70
body = [paper(shapes[0], 20, 14, s, dashed=V, arrow=((0.25, 0.5), (0.75, 0.5))),
        f'<text x="{20 + s + 10}" y="{14 + s / 2 + 6}" font-size="20" fill="{INK}">→</text>',
        paper(shapes[1], 20 + s + 36, 14, s, holes=[(0.75, 0.3)]),
        f'<text x="{20 + 2 * s + 46}" y="{14 + s / 2 + 6}" font-size="20" fill="{INK}">→</text>',
        paper(shapes[0], 20 + 2 * s + 72, 14, s, holes=un, fill=WHITE),
        label(20 + s / 2, s + 34, 'fold', 13, 400), label(20 + s + 36 + s / 2, s + 34, 'punch', 13, 400),
        label(20 + 2 * s + 72 + s / 2, s + 34, 'unfold: mirror the hole', 13, 400)]
save(P('ar-worked-fold.svg'), svg(int(20 + 3 * s + 130), int(s + 44), '\n'.join(body)))

# ---------- D1: which is NOT a net of a cube?
N_CROSS = [((1, 0), 'blank', 0), ((0, 1), 'blank', 0), ((1, 1), 'blank', 0), ((2, 1), 'blank', 0), ((3, 1), 'blank', 0), ((1, 2), 'blank', 0)]
N_STAIR = [((0, 0), 'blank', 0), ((1, 0), 'blank', 0), ((1, 1), 'blank', 0), ((2, 1), 'blank', 0), ((2, 2), 'blank', 0), ((3, 2), 'blank', 0)]
N_BAD_L = [((0, 0), 'blank', 0), ((0, 1), 'blank', 0), ((0, 2), 'blank', 0), ((1, 2), 'blank', 0), ((2, 2), 'blank', 0), ((1, 1), 'blank', 0)]
N_T = [((0, 0), 'blank', 0), ((1, 0), 'blank', 0), ((2, 0), 'blank', 0), ((1, 1), 'blank', 0), ((1, 2), 'blank', 0), ((1, 3), 'blank', 0)]
N_ZIG = [((0, 0), 'blank', 0), ((0, 1), 'blank', 0), ((1, 1), 'blank', 0), ((2, 1), 'blank', 0), ((3, 1), 'blank', 0), ((3, 2), 'blank', 0)]
N_BAD_ROW = [((0, 0), 'blank', 0), ((1, 0), 'blank', 0), ((2, 0), 'blank', 0), ((3, 0), 'blank', 0), ((4, 0), 'blank', 0), ((2, 1), 'blank', 0)]
N_BAD_SQ = [((0, 0), 'blank', 0), ((1, 0), 'blank', 0), ((0, 1), 'blank', 0), ((1, 1), 'blank', 0), ((2, 1), 'blank', 0), ((2, 2), 'blank', 0)]
assert not is_cube_net([c for c, _, _ in N_BAD_L])   # shape with a 2x2 block -> overlap
net_row_puzzle_mv('D', 'B', 'ar-s01', [N_CROSS, N_STAIR, N_ZIG, N_BAD_L, N_T], 'D')

# ---------- D2: which face is opposite the star?  (a row of four with flaps)
D2NET = [((0, 0), 'tri', 0), ((0, 1), 'dot', 0), ((1, 1), 'ring', 0), ((2, 1), 'plus', 0), ((3, 1), 'square', 0),
         ((2, 2), 'dark', 0)]
# opposite the triangle face?
assert opposite(D2NET, (0, 0)) == (2, 2)  # 'dark'
net_opposite_puzzle('ar-d1', D2NET, (0, 0), ['ring', 'plus', 'dot', 'square', 'dark'], 'E')

# ---------- D3: which cube can be made from this net? (symmetric symbols)
D3NET = [((1, 0), 'dot', 0), ((0, 1), 'ring', 0), ((1, 1), 'plus', 0), ((2, 1), 'square', 0), ((2, 2), 'dark', 0),
         ((3, 2), 'blank', 0)]
f3 = fold([c for c, _, _ in D3NET])
sym3 = {c: s for c, s, _ in D3NET}
# opposites: dot-dark? compute and record in a comment via assert
opp3 = {sym3[c]: sym3[opposite(D3NET, c)] for c in sym3}
assert opp3 == {'dot': 'dark', 'dark': 'dot', 'ring': 'square', 'square': 'ring', 'plus': 'blank', 'blank': 'plus'}, opp3
good = view_spec(D3NET, find_rot(D3NET, (1, 0), (1, 1)))        # dot on top, plus at front
d3_opts = [
    {'top': ('dot', None), 'left': ('dark', None), 'right': ('ring', None)},       # opposite pair together
    {'top': ('square', None), 'left': ('ring', None), 'right': ('plus', None)},    # opposite pair together
    {'top': good['top'], 'left': good['right'], 'right': good['left']},            # mirror image of a true view
    good,
    {'top': ('plus', None), 'left': ('blank', None), 'right': ('dot', None)},      # opposite pair together
]
net_to_cube_puzzle_mv('D', 'A', 'ar-d2', D3NET, d3_opts, 'D')

# ---------- D4: one fold, one hole
fold_puzzle('ar-s03', [F(H, (0.5, 0.1))], [(0.25, 0.25)],
            [[(0.25, 0.25), (0.75, 0.25)], [(0.25, 0.75)], [(0.25, 0.25), (0.25, 0.75)],
             [(0.25, 0.25), (0.75, 0.75)], [(0.75, 0.25), (0.75, 0.75)]], 'C')

# ---------- D5: two folds (bottom up, then right over left), one hole near the fold corner
d5_true = fold_puzzle('ar-d3', [F(H, (0.5, 0.1)), F(V, (0.1, 0.25))], [(0.4, 0.15)],
                      [[(0.4, 0.15), (0.6, 0.15), (0.4, 0.85), (0.6, 0.85)][:2],
                       [(0.1, 0.15), (0.9, 0.15), (0.1, 0.85), (0.9, 0.85)],
                       [(0.4, 0.15), (0.6, 0.15), (0.4, 0.35), (0.6, 0.35)],
                       [(0.4, 0.15), (0.6, 0.15), (0.4, 0.85), (0.6, 0.85)],
                       [(0.4, 0.15), (0.4, 0.85)]], 'D')

# ---------- D6: diagonal fold, then fold in half again (two holes punched)
fold_puzzle_mv('C', 'A', 'ar-s09', [F(D2, (0.1, 0.1)), F(D1, (0.2, 0.05))], [(0.5, 0.2)],
            [[(0.5, 0.2), (0.8, 0.5), (0.5, 0.8), (0.2, 0.5)][:2],
             [(0.5, 0.2), (0.5, 0.8)],
             [(0.5, 0.2), (0.8, 0.5), (0.5, 0.8), (0.2, 0.5)],
             [(0.5, 0.2), (0.2, 0.5)],
             [(0.2, 0.2), (0.8, 0.2), (0.8, 0.8), (0.2, 0.8)]], 'C')

# ---------- D7: cube stack, view from the top
D7 = {(0, 0): 2, (0, 1): 1, (0, 2): 3, (1, 0): 1, (2, 0): 1, (2, 1): 2}
v7 = views(D7)
d7_opts = [(v7['front'], True), (mirror(v7['top']), False), (v7['top'], False),
           (grid(['###', '#..', '#..']), False), (grid(['###', '#.#', '##.']), False)]
stack_puzzle_mv('C', 'B', 'ar-d4', D7, 'top', d7_opts, 'C')

# ---------- D8: cube stack, view from the SIDE (right)
D8 = {(0, 0): 3, (1, 0): 2, (2, 0): 1, (0, 1): 2, (0, 2): 1, (1, 1): 1}
v8 = views(D8)
d8_opts = [(v8['front'], True), (v8['right'], True), (elev(['..#', '..#', '###']), True),
           (elev(['..#', '###', '###']), True), (elev(['.#.', '.##', '###']), True)]
stack_puzzle_mv('B', 'A', 'ar-s05', D8, 'right', d8_opts, 'B')

# ---------- D9: oriented symbols: which cube can be made? (arrow + half-shaded face)
D9NET = [((0, 0), 'arrow', 0), ((0, 1), 'dot', 0), ((1, 1), 'half', 0), ((2, 1), 'ring', 0), ((3, 1), 'blank', 0),
         ((1, 2), 'bar', 0)]
assert is_cube_net([c for c, _, _ in D9NET])
g9 = view_spec(D9NET, find_rot(D9NET, (0, 0), (1, 1)))    # arrow on top, half-shaded face at front
v9 = valid_views(D9NET)
d9_opts = [
    {'top': (g9['top'][0], turn_up(g9['top'][1], SLOTS['top'], 2)), 'left': g9['left'], 'right': g9['right']},  # arrow reversed
    {'top': g9['top'], 'left': (g9['left'][0], turn_up(g9['left'][1], SLOTS['left'], 1)), 'right': g9['right']},  # half turned
    g9,
    {'top': ('arrow', g9['top'][1]), 'left': ('half', g9['left'][1]), 'right': ('blank', None)},  # opposite of right face
    {'top': g9['top'], 'left': g9['right'], 'right': g9['left']},                                 # mirror swap
]
net_to_cube_puzzle('ar-d5', D9NET, d9_opts, 'C')

# ---------- Part E mini-test AR
# E9: opposite faces in a 'stairs' net
E9NET = [((0, 0), 'plus', 0), ((1, 0), 'dot', 0), ((1, 1), 'ring', 0), ((2, 1), 'square', 0), ((2, 2), 'dark', 0),
         ((3, 2), 'tri', 0)]
# face opposite the dot:
net_opposite_puzzle('ar-t1', E9NET, (1, 0), ['dark', 'ring', 'tri', 'plus', 'square'],
                    LET[['dark', 'ring', 'tri', 'plus', 'square'].index({c: s for c, s, _ in E9NET}[opposite(E9NET, (1, 0))])])

# E10: fold top down, then left over right; hole
fold_puzzle('ar-t2', [F(H, (0.5, 0.9)), F(V, (0.9, 0.75))], [(0.8, 0.6)],
            [[(0.8, 0.6), (0.2, 0.6)], [(0.8, 0.6), (0.2, 0.6), (0.8, 0.4), (0.2, 0.4)],
             [(0.8, 0.6), (0.2, 0.6), (0.8, 0.9), (0.2, 0.9)], [(0.8, 0.6), (0.8, 0.4)],
             [(0.2, 0.6), (0.2, 0.4), (0.8, 0.1), (0.8, 0.9)]], 'B')

# E11 (retrieval S04): mirror image in a vertical mirror line
fl = Item('flag', 50, 50, 30, 'hatch')
e11_ans = [Item('flag', 50, 50, 30, 'hatch', flip=True)]
e11_opts = [[Item('flag', 50, 50, 30, 'hatch', rot=180)], [Item('flag', 50, 50, 30, 'hatch', rot=90)], e11_ans,
            [Item('flag', 50, 50, 30, 'hatch', flip=True, rot=180)], [Item('flag', 50, 50, 30, 'dark', flip=True)]]
check_unique(e11_ans, e11_opts, 'C')
# drawn as analogy: flag -> its mirror image, as L -> ?
e11a = [Item('L', 50, 50, 30, 'dark')]
e11b = [Item('L', 50, 50, 30, 'dark', flip=True)]
ANSWERS['ar-t3'] = 'C'
save(P('ar-t3.svg'), analogy(e11a, e11b, [fl], e11_opts, size=72))

# E12 (retrieval S05): two-rule matrix (shape by row, shading by column)
rows = ['circle', 'triangle', 'square']
cols = ['white', 'dots', 'dark']
grid12 = [[[Item(rows[r], r=24, fill=cols[c])] for c in range(3)] for r in range(3)]
grid12[2][1] = None
e12_ans = [Item('square', r=24, fill='dots')]
e12_opts = [[Item('square', r=24, fill='dark')], e12_ans, [Item('triangle', r=24, fill='dots')],
            [Item('square', r=24, fill='white')], [Item('circle', r=24, fill='dots')]]
check_unique(e12_ans, e12_opts, 'B')
ANSWERS['ar-t4'] = 'B'
save(P('ar-t4.svg'), matrix(grid12, e12_opts, size=58))

# ---------- Part A warm-up (retrieval S03): odd one out
wa = [[Item('triangle', r=26, fill='light', rot=r)] for r in (0, 90, 180, 270)]
# four turns of the same flag; D is a mirror image (cannot be made by turning)
wa_fig = [[Item('flag', r=28, fill='mid', rot=0)], [Item('flag', r=28, fill='mid', rot=90)],
          [Item('flag', r=28, fill='mid', rot=180)], [Item('flag', r=28, fill='mid', rot=90, flip=True)],
          [Item('flag', r=28, fill='mid', rot=270)]]
assert all(not __import__('gate_ar').same(wa_fig[3], [Item('flag', r=28, fill='mid', rot=r)]) for r in range(0, 360, 90))
ANSWERS['ar-warm'] = 'D'
save(P('ar-warm.svg'), odd_one_out(wa_fig, size=56))

# ---------- Part G challenge: three folds, two holes
G1F = [F(V, (0.9, 0.5)), F(H, (0.75, 0.9)), F(((0.5, 0.5), (1, 1)), (0.9, 0.6))]
_, g1_true = simulate(G1F, [(0.92, 0.62)])
assert len(g1_true) == 8
def mir4(p):   # the four holes you get by ignoring the diagonal fold
    x, y = p
    return [(x, y), (1 - x, y), (x, 1 - y), (1 - x, 1 - y)]
g1_opts = [mir4((0.92, 0.62)),                                            # forgot the diagonal fold
           g1_true,
           [(0.92, 0.62), (0.62, 0.92), (0.08, 0.38), (0.38, 0.08)],      # mirrored along one diagonal only
           mir4((0.62, 0.92)),                                            # only the diagonal partner, mirrored
           g1_true[:6]]                                                   # missed a pair
fold_puzzle('ar-g1', G1F, [(0.92, 0.62)], g1_opts, 'B')

# ---------- Extension sheet
# X: which net makes this cube? (oriented arrow)
XCUBE_NET = [((1, 0), 'arrow', 1), ((0, 1), 'dot', 0), ((1, 1), 'ring', 0), ((2, 1), 'plus', 0), ((3, 1), 'blank', 0),
             ((1, 2), 'dark', 0)]
xc = view_spec(XCUBE_NET, find_rot(XCUBE_NET, (1, 0), (1, 1)))    # arrow on top, ring at front, plus right
# the answer is a DIFFERENT net shape (a staircase) found by search; distractors are near-misses
STAIR_CELLS = [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2)]
syms = ['arrow', 'dot', 'ring', 'plus', 'blank', 'dark']
stair_hit = None
for perm in itertools.permutations(syms):
    for rot in range(4):
        cand = [(c, sy, rot if sy == 'arrow' else 0) for c, sy in zip(STAIR_CELLS, perm)]
        if view_sig(xc) in valid_views(cand):
            stair_hit = cand
            break
    if stair_hit:
        break
assert stair_hit
def stair_with(**chg):
    out = []
    for c, sy, rot in stair_hit:
        if sy == 'arrow' and 'arot' in chg:
            rot = (rot + chg['arot']) % 4
        out.append((c, chg.get('swap', {}).get(sy, sy), rot))
    return out
x_nets = [
    [(c, s_, (r + 2) % 4 if s_ == 'arrow' else r) for c, s_, r in XCUBE_NET],      # cross net, arrow reversed
    stair_with(arot=1),                                                           # arrow turned a quarter
    [(c, {'dot': 'plus', 'plus': 'dot'}.get(s_, s_), r) for c, s_, r in XCUBE_NET], # two faces swapped
    stair_hit,
    stair_with(swap={'ring': 'blank', 'blank': 'ring'}),
]
cube_to_net_puzzle('ar-x1', xc, x_nets, 'D')

# X: stack seen from the front
X2 = {(0, 0): 1, (0, 1): 3, (0, 2): 1, (1, 0): 2, (1, 1): 1, (2, 0): 1, (2, 2): 1}
v = views(X2)
stack_puzzle('ar-x2', X2, 'front', [(v['right'], True), (mirror(v['front']), True), (v['top'], False),
                                    (elev(['.#.', '###', '###']), True), (v['front'], True)], 'E')

# X: which cube cannot be made (four can)
XN = [((0, 0), 'dot', 0), ((1, 0), 'ring', 0), ((1, 1), 'plus', 0), ((1, 2), 'square', 0), ((2, 2), 'dark', 0), ((1, 3), 'blank', 0)]
assert is_cube_net([c for c, _, _ in XN])
symx = {c: s for c, s, _ in XN}
vx = valid_views(XN)
goodx = [view_spec(XN, M) for M in ROTS]
picked = []
seen = set()
for sp in goodx:
    sg = view_sig(sp)
    if sg not in seen and len(picked) < 4 and len({sp[k][0] for k in sp}) == 3 and 'blank' not in {sp[k][0] for k in sp}:
        seen.add(sg)
        picked.append(sp)
bad = {'top': picked[0]['top'], 'left': picked[0]['right'], 'right': picked[0]['left']}
assert view_sig(bad) not in vx
x3_opts = [picked[0], picked[1], bad, picked[2], picked[3]]
net_to_cube_puzzle('ar-x3', XN, x3_opts, 'C', mode='cannot')

# ---------- Home set AR (timed): spatial + retrieval
# H1: not a net
net_row_puzzle('ar-h1', [N_T, N_BAD_ROW, N_CROSS, N_STAIR, N_ZIG], 'B')
# H2: opposite face
H2NET = [((0, 0), 'ring', 0), ((1, 0), 'plus', 0), ((2, 0), 'dot', 0), ((2, 1), 'square', 0), ((3, 1), 'dark', 0), ((4, 1), 'tri', 0)]
assert is_cube_net([c for c, _, _ in H2NET])
h2_opts = ['dot', 'square', 'dark', 'tri', 'plus']
net_opposite_puzzle('ar-h2', H2NET, (0, 0), h2_opts,
                    LET[h2_opts.index({c: s for c, s, _ in H2NET}[opposite(H2NET, (0, 0))])])
# H3: fold (right over left), punch two holes
fold_puzzle_mv('A', 'C', 'ar-h3', [F(V, (0.1, 0.5))], [(0.2, 0.2), (0.35, 0.7)],
            [[(0.2, 0.2), (0.35, 0.7), (0.8, 0.2), (0.65, 0.7)], [(0.2, 0.2), (0.35, 0.7), (0.8, 0.7), (0.65, 0.2)],
             [(0.2, 0.2), (0.35, 0.7)], [(0.2, 0.2), (0.35, 0.7), (0.2, 0.8), (0.35, 0.3)],
             [(0.2, 0.2), (0.35, 0.7), (0.7, 0.2), (0.85, 0.7)]], 'A')
# H4: cube from net
H4NET = [((0, 0), 'square', 0), ((1, 0), 'dot', 0), ((1, 1), 'plus', 0), ((1, 2), 'ring', 0), ((2, 2), 'dark', 0), ((1, 3), 'blank', 0)]
g4 = view_spec(H4NET, find_rot(H4NET, (1, 0), (1, 1)))
opph4 = {s: {c: x for c, x, _ in H4NET}[opposite(H4NET, c)] for c, s, _ in H4NET}
h4_opts = [{'top': g4['top'], 'left': g4['right'], 'right': g4['left']},
           {'top': ('dot', None), 'left': (opph4['dot'], None), 'right': ('plus', None)},
           {'top': ('plus', None), 'left': (opph4['plus'], None), 'right': ('square', None)},
           {'top': ('ring', None), 'left': ('dark', None), 'right': (opph4['ring'], None)},
           g4]
net_to_cube_puzzle('ar-h4', H4NET, h4_opts, 'E')
# H5: stack top view
H5 = {(0, 0): 1, (0, 1): 2, (1, 1): 1, (1, 2): 2, (2, 0): 1}
v5 = views(H5)
stack_puzzle('ar-h5', H5, 'top', [(mirror(v5['top']), False), (v5['top'], False), (v5['front'], True),
                                  (grid(['##.', '.##', '..#']), False), (grid(['#..', '.##', '##.']), False)], 'B')
# H6: two folds, hole
fold_puzzle_mv('E', 'D', 'ar-h6', [F(V, (0.9, 0.5)), F(H, (0.75, 0.1))], [(0.6, 0.4)],
            [[(0.6, 0.4), (0.4, 0.4)], [(0.6, 0.4), (0.6, 0.6), (0.9, 0.4), (0.9, 0.6)],
             [(0.6, 0.4), (0.4, 0.4), (0.6, 0.1), (0.4, 0.1)], [(0.6, 0.4), (0.4, 0.6)],
             [(0.6, 0.4), (0.4, 0.4), (0.6, 0.6), (0.4, 0.6)]], 'E')
# H7 (retrieval S03): analogy - shape gains a side and the shading swaps
h7a = [Item('triangle', r=26, fill='dark')]
h7b = [Item('square', r=26, fill='white')]
h7c = [Item('pentagon', r=26, fill='white')]
h7_ans = [Item('hexagon', r=26, fill='dark')]
h7_opts = [[Item('hexagon', r=26, fill='white')], [Item('pentagon', r=26, fill='dark')], [Item('square', r=26, fill='dark')],
           h7_ans, [Item('octagon', r=26, fill='dark')]]
h7_opts, _ = mv(h7_opts, 'D', 'A')
check_unique(h7_ans, h7_opts, 'A')
ANSWERS['ar-h7'] = 'A'
save(P('ar-h7.svg'), analogy(h7a, h7b, h7c, h7_opts, size=72))
# H8 (retrieval S04): rotation 90 clockwise of an L with a dot
def h8cell(rot, flip=False):
    it = Item('L', 50, 50, 30, 'light', rot=rot, flip=flip)
    return [it]
h8_ans = h8cell(90)
h8_opts = [h8cell(270), h8cell(0, True), h8cell(180), h8cell(90, True), h8_ans]
check_unique(h8_ans, h8_opts, 'E')
ANSWERS['ar-h8'] = 'E'
save(P('ar-h8.svg'), analogy([Item('arrow', 50, 50, 30, 'dark')], [Item('arrow', 50, 50, 30, 'dark', rot=90)],
                             h8cell(0), h8_opts, size=72))
# H9 (retrieval S05): overlay matrix: third column = lines in exactly one of the first two
def lines_cell(rots):
    return [Item('line', 50, 50, 34, rot=r) for r in sorted(rots)]
h9rows = [({0, 45}, {45, 90}), ({90, 135}, {0, 135}), ({0, 90, 45}, {90})]
g9m = [[lines_cell(a), lines_cell(b), lines_cell(a ^ b)] for a, b in h9rows]
ans9 = lines_cell(h9rows[2][0] ^ h9rows[2][1])   # {0, 45}
g9m[2][2] = None
h9_opts = [lines_cell({0, 45, 90}), lines_cell({90}), lines_cell({0, 90}), lines_cell({45, 135}), ans9]
check_unique(ans9, h9_opts, 'E')
# avoid 'E' twice in a row in the home set: re-order
h9_opts, _ = mv(h9_opts, 'E', 'C')
check_unique(ans9, h9_opts, 'C')
ANSWERS['ar-h9'] = 'C'
save(P('ar-h9.svg'), matrix(g9m, h9_opts, size=58))


# =====================================================================================
# REVISION (30 Dec 2026): AR Sprint (12 in 7 min), extra Extension and Home puzzles
# =====================================================================================


def shrink(name, max_w=330, k=None):
    """Print a puzzle smaller (sprint size): scale the svg's width/height, keep its viewBox."""
    path = P(name + '.svg')
    t = open(path).read()
    m = re.search(r'<svg [^>]*?width="([\d.]+)" height="([\d.]+)"', t)
    w, h = float(m.group(1)), float(m.group(2))
    f = k if k is not None else min(1.0, max_w / w)
    t = t.replace(f'width="{m.group(1)}" height="{m.group(2)}"', f'width="{w * f:.0f}" height="{h * f:.0f}"', 1)
    open(path, 'w').write(t)


def put(options, ans_index, letter):
    """Move the option at ans_index to the given letter (swap)."""
    o, _ = mv(options, LET[ans_index], letter)
    return o


# ---------- Sprint S2 (file ar-s02; S01 series): an arrow turns 45 degrees clockwise each step;
# shading cycles white -> light -> dark
SH = ['white', 'light', 'dark']
s02_frames = [[Item('arrow', r=30, fill=SH[i % 3], rot=45 * i)] for i in range(4)]
s02_ans = [Item('arrow', r=30, fill=SH[4 % 3], rot=180)]
s02_opts = [[Item('arrow', r=30, fill='dark', rot=180)],      # turn right, shading wrong (1R)
            [Item('arrow', r=30, fill='light', rot=135)],     # shading right, did not turn (1R)
            [Item('arrow', r=30, fill='light', rot=0)],       # back at the start
            s02_ans,
            [Item('arrow', r=30, fill='light', rot=225)]]     # turned one step too far
check_unique(s02_ans, s02_opts, 'D')
ANSWERS['ar-s02'] = 'D'
save(P('ar-s02.svg'), sequence(s02_frames, s02_opts, size=62))

# ---------- Sprint S3 (file ar-s04; S02 matrix, one rule each way): each row has one circle, square,
# triangle; shading is fixed along each row (white, hatch, dark)
SHP = ['circle', 'square', 'triangle']
RF = ['white', 'hatch', 'dark']
s04 = [[[Item(SHP[(r + c) % 3], r=24, fill=RF[r])] for c in range(3)] for r in range(3)]
s04_ans = s04[2][2]
s04[2][2] = None
assert s04_ans[0].kind == 'square'
s04_opts = [[Item('square', r=24, fill='hatch')], [Item('triangle', r=24, fill='dark')],
            [Item('circle', r=24, fill='dark')], [Item('square', r=24, fill='white')], s04_ans]
check_unique(s04_ans, s04_opts, 'E')
ANSWERS['ar-s04'] = 'E'
save(P('ar-s04.svg'), matrix(s04, s04_opts, size=54))

# ---------- Sprint S5 (file ar-s06; S03 odd one out): number of dots = number of sides, except one
SIDES = {'triangle': 3, 'square': 4, 'pentagon': 5, 'hexagon': 6}


def dots_in(shape, n, fill='white'):
    out = [Item(shape, r=40, fill=fill)]
    rad = 0 if n == 1 else 13
    for k in range(n):
        a = math.radians(-90 + 360 * k / n)
        out.append(Item('dot', 50 + rad * math.cos(a), 54 + rad * math.sin(a), 4.2, 'dark'))
    return out


s06 = [('square', 4), ('triangle', 3), ('hexagon', 5), ('pentagon', 5), ('hexagon', 6)]
odd = [LET[i] for i, (sh, n) in enumerate(s06) if SIDES[sh] != n]
assert odd == ['C']
ANSWERS['ar-s06'] = 'C'
save(P('ar-s06.svg'), odd_one_out([dots_in(sh, n) for sh, n in s06], size=66))

# ---------- Sprint S8 (file ar-s07; spatial): which face is opposite the triangle? (row of four, flaps)
S07NET = [((0, 1), 'ring', 0), ((1, 1), 'dot', 0), ((2, 1), 'plus', 0), ((3, 1), 'square', 0), ((1, 0), 'tri', 0),
          ((3, 2), 'dark', 0)]
assert is_cube_net([c for c, _, _ in S07NET])
s07_sym = {c: s_ for c, s_, _ in S07NET}[opposite(S07NET, (1, 0))]
s07_opts = [x for x in ['ring', 'dot', 'plus', 'square', 'dark'] if x != s07_sym][:4] + [s07_sym]
net_opposite_puzzle('ar-s07', S07NET, (1, 0), s07_opts, 'E')

# ---------- Sprint S6 (file ar-s08; S04 rotation): a half turn
s08_a = [Item('flag', r=30, fill='dark')]
s08_b = [Item('flag', r=30, fill='dark', rot=180)]
s08_c = [Item('L', r=30, fill='light')]
s08_ans = [Item('L', r=30, fill='light', rot=180)]
s08_opts = [[Item('L', r=30, fill='light', flip=True)],            # mirror in a vertical line (MIR)
            s08_ans,
            [Item('L', r=30, fill='light', rot=90)],               # quarter turn only
            [Item('L', r=30, fill='light', flip=True, rot=180)],   # mirror in a horizontal line (MIR)
            [Item('L', r=30, fill='light', rot=270)]]              # quarter turn the other way
check_unique(s08_ans, s08_opts, 'B')
ANSWERS['ar-s08'] = 'B'
save(P('ar-s08.svg'), analogy(s08_a, s08_b, s08_c, s08_opts, size=62))

# ---------- Sprint S9 (file ar-s10; S05 overlay): the third box keeps only the lines the first two SHARE
s10rows = [({0, 45, 90}, {45, 90, 135}), ({0, 90}, {0, 135}), ({45, 90, 135}, {0, 45, 135})]
g10 = [[lines_cell(a), lines_cell(b), lines_cell(a & b)] for a, b in s10rows]
s10_ans = lines_cell(s10rows[2][0] & s10rows[2][1])
assert {i.rot for i in s10_ans} == {45, 135}
g10[2][2] = None
s10_opts = [lines_cell({0, 45, 90, 135}),          # all the lines (union)
            lines_cell({0, 90}),                   # lines in only one box (the S05 'cancel' rule)
            lines_cell({135}),
            s10_ans,
            lines_cell({45})]
check_unique(s10_ans, s10_opts, 'D')
ANSWERS['ar-s10'] = 'D'
save(P('ar-s10.svg'), matrix(g10, s10_opts, size=54))

# ---------- Sprint S12 (file ar-s11; spatial): which cube can be made from this T-shaped net?
S11NET = [((0, 0), 'ring', 0), ((1, 0), 'dot', 0), ((2, 0), 'square', 0), ((1, 1), 'plus', 0), ((1, 2), 'dark', 0),
          ((1, 3), 'blank', 0)]
sym11 = {c: s_ for c, s_, _ in S11NET}
opp11 = {s_: sym11[opposite(S11NET, c)] for c, s_ in sym11.items()}
assert opp11['ring'] == 'square' and opp11['dot'] == 'dark' and opp11['plus'] == 'blank', opp11
g11 = view_spec(S11NET, find_rot(S11NET, (1, 1), (0, 0)))      # plus on top, ring at the front-left
s11_opts = [{'top': ('dot', None), 'left': ('dark', None), 'right': ('ring', None)},     # opposite pair together
            {'top': g11['top'], 'left': g11['right'], 'right': g11['left']},          # mirror image
            g11,
            {'top': ('plus', None), 'left': ('ring', None), 'right': ('square', None)},  # opposite pair together
            {'top': ('blank', None), 'left': ('plus', None), 'right': ('dot', None)}]    # opposite pair together
net_to_cube_puzzle('ar-s11', S11NET, s11_opts, 'C')

# ---------- Sprint S10 (file ar-s12; S05 two-rule matrix): number of squares grows along each row;
# shading fixed per row


def n_squares(n, fill):
    xs = {1: [50], 2: [32, 68], 3: [20, 50, 80]}[n]
    return [Item('square', x, 50, 13, fill) for x in xs]


RF12 = ['white', 'dots', 'dark']
g12 = [[n_squares(c + 1, RF12[r]) for c in range(3)] for r in range(3)]
s12_ans = g12[2][1]
g12[2][1] = None
s12_opts = [n_squares(3, 'dark'), s12_ans, n_squares(2, 'dots'), n_squares(1, 'dark'), n_squares(2, 'white')]
check_unique(s12_ans, s12_opts, 'B')
ANSWERS['ar-s12'] = 'B'
save(P('ar-s12.svg'), matrix(g12, s12_opts, size=54))

# ---------- Extension X10 (stars 2): one fold, two holes
x4_true = fold_puzzle('ar-x4', [F(H, (0.5, 0.9))], [(0.2, 0.6), (0.7, 0.85)],
                      [[(0.2, 0.6), (0.7, 0.85), (0.2, 0.4), (0.7, 0.15)],
                       [(0.2, 0.6), (0.7, 0.85), (0.8, 0.6), (0.3, 0.85)],
                       [(0.2, 0.6), (0.7, 0.85)],
                       [(0.2, 0.6), (0.7, 0.85), (0.2, 0.15), (0.7, 0.4)],
                       [(0.2, 0.6), (0.7, 0.85), (0.8, 0.4), (0.3, 0.15)]], 'A')

# ---------- Extension X14 (stars 4): three rules at once. Across each row the shape gains one side;
# down each column the shading changes (white, hatch, dark); the small dot moves one corner clockwise
# along every row AND every column (position = row + column).
SHX = ['triangle', 'square', 'pentagon']
FX = ['white', 'hatch', 'dark']
CORN = [(15, 15), (85, 15), (85, 85), (15, 85)]   # clockwise from top-left


def x5cell(r, c, shape=None, fill=None, corner=None):
    shape = shape or SHX[c]
    fill = fill or FX[r]
    corner = (r + c) % 4 if corner is None else corner
    return [Item(shape, 50, 51, 27, fill), Item('dot', CORN[corner][0], CORN[corner][1], 7.5, 'dark')]


g_x5 = [[x5cell(r, c) for c in range(3)] for r in range(3)]
x5_ans = g_x5[2][2]
g_x5[2][2] = None
x5_opts = [x5cell(2, 2, corner=3),                   # shape and shading right, dot wrong (1R)
           x5cell(2, 2, fill='hatch'),               # shading wrong (1R)
           x5cell(2, 2, shape='square'),             # shape wrong (1R)
           x5cell(2, 2, corner=2, shape='hexagon'),  # took 'gains a side' one step too far
           x5_ans]
x5_opts = put(x5_opts, 4, 'B')
check_unique(x5_ans, x5_opts, 'B')
ANSWERS['ar-x5'] = 'B'
save(P('ar-x5.svg'), matrix(g_x5, x5_opts, size=62))

# ---------- Home 3 (file ar-h10; S01 series): a dot moves one corner clockwise; the shape alternates
h10_frames = [x5cell(0, 0, shape=('circle' if i % 2 == 0 else 'square'), fill='light', corner=i % 4) for i in range(4)]
h10_ans = x5cell(0, 0, shape='circle', fill='light', corner=0)
h10_opts = [x5cell(0, 0, shape='square', fill='light', corner=0),     # shape wrong (1R)
            x5cell(0, 0, shape='circle', fill='light', corner=2),     # dot did not move on
            x5cell(0, 0, shape='circle', fill='dark', corner=0),      # shading changed for no reason
            h10_ans,
            x5cell(0, 0, shape='circle', fill='light', corner=1)]     # dot moved two steps
check_unique(h10_ans, h10_opts, 'D')
ANSWERS['ar-h10'] = 'D'
save(P('ar-h10.svg'), sequence(h10_frames, h10_opts, size=62))

# ---------- Home 8 (file ar-h11; S02 matrix): number of dots per row is 1, 2, 3; shape fixed per column


def dots_shape(shape, n):
    out = [Item(shape, 50, 50, 34, 'white')]
    xs = {1: [50], 2: [40, 60], 3: [35, 50, 65]}[n]
    out += [Item('dot', x, 54, 4.2, 'dark') for x in xs]
    return out


COLS11 = ['circle', 'hexagon', 'diamond']
g_h11 = [[dots_shape(COLS11[c], r + 1) for c in range(3)] for r in range(3)]
h11_ans = g_h11[2][0]
g_h11[2][0] = None
h11_opts = [h11_ans, dots_shape('circle', 2), dots_shape('hexagon', 3), dots_shape('diamond', 3), dots_shape('circle', 1)]
check_unique(h11_ans, h11_opts, 'A')
ANSWERS['ar-h11'] = 'A'
save(P('ar-h11.svg'), matrix(g_h11, h11_opts, size=54))

# ---------- sprint sizes (the sprint is printed a little smaller)
for nm in ['ar-s01', 'ar-s03', 'ar-s05', 'ar-s07', 'ar-s09', 'ar-s11']:
    shrink(nm, k=0.8)
for nm in ['ar-s02', 'ar-s04', 'ar-s06', 'ar-s08', 'ar-s10', 'ar-s12']:
    shrink(nm, max_w=330)


for k, v_ in sorted(ANSWERS.items()):
    print(k, v_)
