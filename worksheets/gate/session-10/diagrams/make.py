"""Session 10 (February pack) abstract-reasoning diagrams. Run from the repo root:
    python3 worksheets/gate/session-10/diagrams/make.py

Four AR sprints of 14 puzzles (Sets A-D), each mixing every rule type: series, matrices, odd one
out, analogies, rotation/reflection, overlays, and spatial items (nets, folding, cube faces).
Puzzles are drawn small and two to a row (`a-01-02.svg`, …; prefixes a-, b-, c-, d- = Set A-D);
the question number is printed inside the SVG. Set A is pitched at Mock A level and the sets rise
to slightly above it by Set D.

Every puzzle checks its intended answer in code:
  * series / matrix / analogy / rotation / reflection / overlay / folding / cube faces:
    check_unique (exactly one option looks like the answer, and no two options look alike);
  * odd one out and nets: the rule is tested on every figure and only the intended one breaks it
    (nets with a rolling-cube simulation, verified to find exactly 11 cube nets among the 35
    free hexominoes).
The answer strings printed at the end must match answers.md.

The layout and spatial helpers are copied from Session 9's make.py (shared tools/gate_ar.py is
not edited; a heptagon is added at runtime only).
"""
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gate_ar  # noqa: E402
from gate_ar import Item, cell, draw_item, svg, save, check_unique, same, LETTERS, INK, _poly  # noqa: E402

gate_ar.SHAPES['heptagon'] = _poly(7)   # runtime only


OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}
PANELS = {}

S = 35          # frame size in the compact layout
NUMW = 30       # room for the question number
LAB = 13        # option label font size


# ----------------------------------------------------------------- helpers: figures
CORNER = {'TL': (27, 27), 'TR': (73, 27), 'BR': (73, 73), 'BL': (27, 73)}
EDGE8 = [(16, 16), (50, 16), (84, 16), (84, 50), (84, 84), (50, 84), (16, 84), (16, 50)]  # clockwise from TL


def dots(n, r=5.5, fill='dark', cx=50, cy=50, gap=15, per_row=None):
    if n == 0:
        return []
    per_row = per_row or (n if n <= 3 else (2 if n == 4 else 3))
    rows = [min(per_row, n - i) for i in range(0, n, per_row)]
    out = []
    y0 = cy - (len(rows) - 1) * gap / 2
    for ri, k in enumerate(rows):
        x0 = cx - (k - 1) * gap / 2
        for j in range(k):
            out.append(Item('dot', x0 + j * gap, y0 + ri * gap, r, fill))
    return out


def turn(items, ang=0, mirror=False):
    """Rotate a whole figure about the cell centre (clockwise, degrees); mirror = reflect in a
    vertical line first."""
    out = []
    for it in items:
        x, y, rot, flip = it.x, it.y, it.rot, it.flip
        if mirror:
            x, rot, flip = 100 - x, -rot, not flip
        a = math.radians(ang)
        cx, cy = x - 50, y - 50
        x, y = 50 + cx * math.cos(a) - cy * math.sin(a), 50 + cx * math.sin(a) + cy * math.cos(a)
        out.append(Item(it.kind, x, y, it.r, it.fill, (rot + ang) % 360, flip, it.stroke, it.label))
    return out


def flip_v(items):
    """Reflect in a horizontal line (top <-> bottom) = mirror then turn 180."""
    return turn(items, 180, mirror=True)


P3 = (20, 50, 80)


def seg(p, q):
    """A line segment between grid points p, q (each (i, j) in 0..2) as a gate_ar 'line' Item."""
    (x1, y1), (x2, y2) = (P3[p[0]], P3[p[1]]), (P3[q[0]], P3[q[1]])
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    r = math.hypot(x2 - x1, y2 - y1) / 2
    rot = math.degrees(math.atan2(x2 - x1, -(y2 - y1)))
    return Item('line', cx, cy, r, rot=rot, stroke=2.4)


def lines(keys):
    return [seg(*k) for k in sorted(keys)]


def place(answer, distractors, letter):
    """Insert the answer among four distractors at the given letter."""
    opts = list(distractors)
    opts.insert(LETTERS.index(letter), answer)
    assert len(opts) == 5
    return opts


# ----------------------------------------------------------------- helpers: compact layout
def ocell(items, x, y, s, label=None, qmark=False, box=True):
    out = [cell(items, x, y, s, box=box, qmark=qmark)]
    if label:
        out.append(f'<text x="{x + s / 2:.1f}" y="{y + s + 14:.1f}" text-anchor="middle" font-size="{LAB}" '
                   f'font-weight="700" fill="{INK}">{label}</text>')
    return '\n'.join(out)


def opt_row(options, x, y, s=S, gap=12):
    return '\n'.join(ocell(o, x + i * (s + gap), y, s, LETTERS[i]) for i, o in enumerate(options)), 5 * s + 4 * gap


def hline(x1, x2, y):
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="#c4c4c4" stroke-width="1.1"/>'


def p_series(frames, options, s=S):
    n = len(frames) + 1
    top_w = n * s + (n - 1) * 8
    ow = 5 * s + 4 * 12
    w = max(top_w, ow)
    x0 = (w - top_w) / 2
    body = [ocell(f, x0 + i * (s + 8), 0, s) for i, f in enumerate(frames)]
    body.append(ocell(None, x0 + (n - 1) * (s + 8), 0, s, qmark=True))
    body.append(hline(0, w, s + 10))
    row, _ = opt_row(options, (w - ow) / 2, s + 20, s)
    body.append(row)
    return w, 2 * s + 38, '\n'.join(body)


def p_matrix(grid, options, s=37):
    rows, cols = len(grid), len(grid[0])
    body = []
    for r in range(rows):
        for c in range(cols):
            g = grid[r][c]
            body.append(cell(g, c * s, r * s, s, qmark=g is None))
    gx = cols * s + 18
    os_ = 38
    # options in a 3 + 2 block to the right of the grid
    for i, o in enumerate(options):
        rr, cc = divmod(i, 3)
        body.append(ocell(o, gx + cc * (os_ + 12) + (26 if rr else 0), rr * (os_ + 20), os_, LETTERS[i]))
    w = gx + 3 * os_ + 24
    h = max(rows * s, 2 * os_ + 36)
    return w, h, '\n'.join(body)


def p_analogy(a, b, c, options, s=S):
    top = [a, 'arrow', b, 'as', c, 'arrow', None]
    widths = [s, 18, s, 30, s, 18, s]
    top_w = sum(widths)
    ow = 5 * s + 4 * 12
    w = max(top_w, ow)
    x = (w - top_w) / 2
    body = []
    for part, wd in zip(top, widths):
        if part == 'arrow':
            body.append(f'<text x="{x + wd / 2:.1f}" y="{s / 2 + 6:.1f}" text-anchor="middle" font-size="16" fill="{INK}">→</text>')
        elif part == 'as':
            body.append(f'<text x="{x + wd / 2:.1f}" y="{s / 2 + 5:.1f}" text-anchor="middle" font-size="13" font-weight="700" fill="{INK}">as</text>')
        else:
            body.append(ocell(part, x, 0, s, qmark=part is None))
        x += wd
    body.append(hline(0, w, s + 10))
    row, _ = opt_row(options, (w - ow) / 2, s + 20, s)
    body.append(row)
    return w, 2 * s + 38, '\n'.join(body)


def p_odd(figures, s=50):
    row, w = opt_row(figures, 0, 0, s)
    return w, s + 20, row


def p_given(given, note, options, s=S, mirror_line=False):
    """One given figure (with a note such as '90° clockwise'), options underneath."""
    ow = 5 * s + 4 * 12
    w = ow
    body = [ocell(given, w / 2 - s - 10, 0, s)]
    if mirror_line:
        mx = w / 2 - 10 + 6
        body.append(f'<line x1="{mx}" y1="-4" x2="{mx}" y2="{s + 4}" stroke="{INK}" stroke-width="2" stroke-dasharray="5 4"/>')
    if note:
        body.append(f'<text x="{w / 2 + 6}" y="{s / 2 + 5:.1f}" font-size="13" font-weight="700" fill="{INK}">{note}</text>')
    body.append(hline(0, w, s + 10))
    row, _ = opt_row(options, 0, s + 20, s)
    body.append(row)
    return w, 2 * s + 38, '\n'.join(body)


def p_custom(question_svg, qw, options, s=S, qh=S):
    """A hand-drawn question strip (width qw, height qh) above the options."""
    ow = 5 * s + 4 * 12
    w = max(qw, ow)
    body = [f'<g transform="translate({(w - qw) / 2:.1f},0)">{question_svg}</g>', hline(0, w, qh + 10)]
    row, _ = opt_row(options, (w - ow) / 2, qh + 20, s)
    body.append(row)
    return w, qh + s + 38, '\n'.join(body)


def register(name, panel, letter):
    PANELS[name] = panel
    ANSWERS[name] = letter


def save_row(fname, names, labels):
    """Draw panels side by side with their question numbers; save as one SVG."""
    parts, x, h = [], 6, 0
    for n, lab in zip(names, labels):
        w, ph, body = PANELS[n]
        nw = max(NUMW, 11 * len(lab) + 8)
        parts.append(f'<text x="{x}" y="15" font-size="15" font-weight="800" fill="{INK}">{lab}</text>')
        parts.append(f'<g transform="translate({x + nw},4)">{body}</g>')
        x += nw + w + 34
        h = max(h, ph + 8)
    total = x - 34 + 6
    save(os.path.join(OUT, fname), svg(round(total), round(h + 8), '\n'.join(parts)))


# ----------------------------------------------------------------- cube nets
def roll(state, d):
    t, b, n, s_, e, w = state['T'], state['B'], state['N'], state['S'], state['E'], state['W']
    if d == 'E':
        return dict(T=w, B=e, N=n, S=s_, E=t, W=b)
    if d == 'W':
        return dict(T=e, B=w, N=n, S=s_, E=b, W=t)
    if d == 'N':
        return dict(T=s_, B=n, N=t, S=b, E=e, W=w)
    return dict(T=n, B=s_, N=b, S=t, E=e, W=w)


def fold(squares):
    """Roll a die over the net. Returns {square: cube face} or None if two squares land on the same face."""
    squares = set(squares)
    start = min(squares)
    faces = {start: 'B'}
    stack = [(start, dict(T='T', B='B', N='N', S='S', E='E', W='W'))]
    seen = {start}
    while stack:
        (c, r), st = stack.pop()
        for d, (dc, dr) in {'E': (1, 0), 'W': (-1, 0), 'N': (0, -1), 'S': (0, 1)}.items():
            q = (c + dc, r + dr)
            if q in squares and q not in seen:
                seen.add(q)
                ns = roll(st, d)
                faces[q] = ns['B']
                stack.append((q, ns))
    return faces if len(set(faces.values())) == 6 else None


def norm(cells):
    mc, mr = min(c for c, r in cells), min(r for c, r in cells)
    return tuple(sorted((c - mc, r - mr) for c, r in cells))


def free_forms(cells):
    forms = []
    pts = list(cells)
    for k in range(4):
        pts = [(r, -c) for c, r in pts]
        forms.append(norm(pts))
        forms.append(norm([(-c, r) for c, r in pts]))
    return min(forms)


def hexominoes():
    shapes = {((0, 0),)}
    for _ in range(5):
        nxt = set()
        for sh in shapes:
            for c, r in sh:
                for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (c + dc, r + dr)
                    if q not in sh:
                        nxt.add(free_forms(sh + (q,)))
        shapes = nxt
    return shapes


_hx = hexominoes()
assert len(_hx) == 35, len(_hx)
assert sum(1 for h in _hx if fold(h)) == 11, 'cube-net checker must find the 11 nets'


def net_items(squares, unit=13, fill='white'):
    cols = max(c for c, r in squares) + 1
    rows = max(r for c, r in squares) + 1
    ox, oy = 50 - cols * unit / 2, 50 - rows * unit / 2
    return [Item('square', ox + (c + .5) * unit, oy + (r + .5) * unit, unit / 2 / .78, fill, stroke=1.6)
            for c, r in sorted(squares)]


def opposite(face):
    return {'T': 'B', 'B': 'T', 'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}[face]


SYM = {  # symbols drawn on cube faces
    'star': lambda x, y, r: Item('star', x, y, r, 'dark'),
    'circle': lambda x, y, r: Item('circle', x, y, r * .8, 'white'),
    'tri': lambda x, y, r: Item('triangle', x, y + r * .1, r, 'light'),
    'cross': lambda x, y, r: Item('cross', x, y, r * .85, 'white'),
    'dots': lambda x, y, r: Item('dot', x, y, r * .45, 'dark'),
    'hex': lambda x, y, r: Item('hexagon', x, y, r * .9, 'hatch'),
    'arrow': lambda x, y, r: Item('arrow', x, y, r, 'white'),
    'diamond': lambda x, y, r: Item('diamond', x, y, r, 'light'),
}


def net_svg(squares, symbols, unit=24, x0=0, y0=0):
    out = []
    for (c, r), sym in zip(squares, symbols):
        x, y = x0 + c * unit, y0 + r * unit
        out.append(f'<rect x="{x}" y="{y}" width="{unit}" height="{unit}" fill="#fff" stroke="{INK}" stroke-width="1.6"/>')
        out.append(draw_item(SYM[sym](unit / 2, unit / 2, unit * .32), x, y, 1))
    return '\n'.join(out)


# ----------------------------------------------------------------- paper folding
PAPER = Item('square', 50, 50, 40 / .78, 'light', stroke=1.8)


def holes(pts, r=5.5):
    return [PAPER] + [Item('circle', x, y, r, 'white', stroke=1.8) for x, y in pts]


def fold_step_svg(kind, s, x, y, hole=None):
    """Hand-drawn question frames for folding puzzles. kind: 'full-v' (square, vertical fold,
    right over left), 'full-h' (square, horizontal fold, top over bottom), 'left' (left half),
    'bottom' (bottom half), 'bottom-v' (bottom half with vertical fold, left over right),
    'quarter' (bottom-right quarter)."""
    k = s / 100
    X = lambda v: x + v * k
    Y = lambda v: y + v * k
    out = [f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="#fff" stroke="{INK}" stroke-width="1.4" rx="3"/>']
    dash = f'stroke="{INK}" stroke-width="1.6" stroke-dasharray="4 3"'
    paper = f'fill="#e6e6e6" stroke="{INK}" stroke-width="1.6"'
    if kind == 'full-v':
        out.append(f'<rect x="{X(10)}" y="{Y(10)}" width="{80 * k}" height="{80 * k}" {paper}/>')
        out.append(f'<line x1="{X(50)}" y1="{Y(6)}" x2="{X(50)}" y2="{Y(94)}" {dash}/>')
        out.append(f'<path d="M{X(76)},{Y(42)} Q{X(50)},{Y(14)} {X(26)},{Y(42)}" fill="none" stroke="{INK}" stroke-width="1.6"/>'
                   f'<path d="M{X(26)},{Y(42)} l{-1 * k},{-9 * k} M{X(26)},{Y(42)} l{8 * k},{-4 * k}" stroke="{INK}" stroke-width="1.6"/>')
    elif kind == 'full-h':
        out.append(f'<rect x="{X(10)}" y="{Y(10)}" width="{80 * k}" height="{80 * k}" {paper}/>')
        out.append(f'<line x1="{X(6)}" y1="{Y(50)}" x2="{X(94)}" y2="{Y(50)}" {dash}/>')
        out.append(f'<path d="M{X(42)},{Y(24)} Q{X(14)},{Y(50)} {X(42)},{Y(76)}" fill="none" stroke="{INK}" stroke-width="1.6"/>'
                   f'<path d="M{X(42)},{Y(76)} l{-9 * k},{1 * k} M{X(42)},{Y(76)} l{-4 * k},{-8 * k}" stroke="{INK}" stroke-width="1.6"/>')
    elif kind == 'left':
        out.append(f'<rect x="{X(10)}" y="{Y(10)}" width="{40 * k}" height="{80 * k}" {paper}/>')
    elif kind == 'bottom':
        out.append(f'<rect x="{X(10)}" y="{Y(50)}" width="{80 * k}" height="{40 * k}" {paper}/>')
    elif kind == 'bottom-v':
        out.append(f'<rect x="{X(10)}" y="{Y(50)}" width="{80 * k}" height="{40 * k}" {paper}/>')
        out.append(f'<line x1="{X(50)}" y1="{Y(44)}" x2="{X(50)}" y2="{Y(94)}" {dash}/>')
        out.append(f'<path d="M{X(26)},{Y(66)} Q{X(50)},{Y(40)} {X(74)},{Y(66)}" fill="none" stroke="{INK}" stroke-width="1.6"/>'
                   f'<path d="M{X(74)},{Y(66)} l{1 * k},{-9 * k} M{X(74)},{Y(66)} l{-8 * k},{-4 * k}" stroke="{INK}" stroke-width="1.6"/>')
    elif kind == 'quarter':
        out.append(f'<rect x="{X(50)}" y="{Y(50)}" width="{40 * k}" height="{40 * k}" {paper}/>')
    if hole:
        out.append(f'<circle cx="{X(hole[0])}" cy="{Y(hole[1])}" r="{5.5 * k}" fill="#fff" stroke="{INK}" stroke-width="1.6"/>')
    return '\n'.join(out)


def fold_strip(steps, s=56):
    out, x = [], 0
    for i, (kind, hole) in enumerate(steps):
        out.append(fold_step_svg(kind, s, x, 0, hole))
        x += s
        if i < len(steps) - 1:
            out.append(f'<text x="{x + 9}" y="{s / 2 + 6}" text-anchor="middle" font-size="16" fill="{INK}">→</text>')
            x += 18
    return '\n'.join(out), x



# ----------------------------------------------------------------- Session 10 extra helpers
P9 = [(25, 25), (50, 25), (75, 25), (25, 50), (50, 50), (75, 50), (25, 75), (50, 75), (75, 75)]
SEG = {'top': ((0, 0), (2, 0)), 'bottom': ((0, 2), (2, 2)), 'left': ((0, 0), (0, 2)), 'right': ((2, 0), (2, 2)),
       'diag': ((0, 0), (2, 2)), 'anti': ((2, 0), (0, 2)), 'hmid': ((0, 1), (2, 1)), 'vmid': ((1, 0), (1, 2))}
NSIDES = {'triangle': 3, 'square': 4, 'diamond': 4, 'pentagon': 5, 'hexagon': 6, 'heptagon': 7, 'octagon': 8, 'line': 1}


def ln(*names):
    return lines({SEG[n] for n in names})


def dp(idx, r=6):
    return [Item('dot', *P9[i], r) for i in sorted(idx)]


def many(kind, n, fill='light'):
    xs = {1: [50], 2: [31, 69], 3: [20, 50, 80]}[n]
    return [Item(kind, x, 52 if kind == 'triangle' else 50, 13, fill) for x in xs]


def sd(shape, n, r=38, fill='white', gap=12, dr=4.4):
    cy = 58 if shape == 'triangle' else 50
    return [Item(shape, 50, 50, r, fill)] + dots(n, r=dr, cy=cy, gap=gap)


def under(kind, rot, fill, n, flip=False, r=24):
    """A shape in the upper part of the cell with a row of n dots underneath."""
    return [Item(kind, 50, 38, r, fill, rot, flip)] + dots(n, r=4.2, cy=84, gap=11, per_row=5)


def p_ops(tokens, options, s=S):
    """A row such as [a, '+', b, '=', None] (None = '?') above the options."""
    widths = [s if not isinstance(t, str) else 20 for t in tokens]
    top_w = sum(widths)
    ow = 5 * s + 4 * 12
    w = max(top_w, ow)
    x = (w - top_w) / 2
    body = []
    for t, wd in zip(tokens, widths):
        if isinstance(t, str):
            body.append(f'<text x="{x + wd / 2:.1f}" y="{s / 2 + 6:.1f}" text-anchor="middle" font-size="17" font-weight="700" fill="{INK}">{t}</text>')
        else:
            body.append(ocell(t, x, 0, s, qmark=t is None))
        x += wd
    body.append(hline(0, w, s + 10))
    row, _ = opt_row(options, (w - ow) / 2, s + 20, s)
    body.append(row)
    return w, 2 * s + 38, '\n'.join(body)


def p_hmirror(given, options, s=S):
    """Given figure with a dashed HORIZONTAL mirror line under it, options underneath."""
    ow = 5 * s + 4 * 12
    w = ow
    gx = w / 2 - s / 2
    body = [ocell(given, gx, 0, s),
            f'<line x1="{gx - 10}" y1="{s + 5}" x2="{gx + s + 10}" y2="{s + 5}" stroke="{INK}" stroke-width="2" stroke-dasharray="5 4"/>']
    body.append(hline(0, w, s + 14))
    row, _ = opt_row(options, 0, s + 24, s)
    body.append(row)
    return w, 2 * s + 42, '\n'.join(body)


def Q(name, panel_fn, answer, distractors, letter, *args):
    """Place the answer among the distractors, check uniqueness, build and register the panel."""
    o = place(answer, distractors, letter)
    check_unique(answer, o, letter)
    register(name, panel_fn(*args, o), letter)


def ODD(name, figs, letter, ok, s=50):
    """Odd one out: ok(fig) is the shared rule; exactly the intended letter must break it."""
    fails = [LETTERS[i] for i, f in enumerate(figs) if not ok(f)]
    assert fails == [letter], (name, fails)
    sigs = [repr(gate_ar.signature(f)) for f in figs]
    assert len(set(sigs)) == 5, name
    register(name, p_odd(figs, s=s), letter)


def is_rotation(fig, base):
    return any(same(fig, turn(base, k)) for k in (0, 90, 180, 270))


def cube_opposite(net, syms, target):
    faces = fold(net)
    assert faces, 'not a cube net'
    face_of = {sym: faces[sq] for sq, sym in zip(net, syms)}
    return next(s_ for s_, f in face_of.items() if f == opposite(face_of[target]))


def corner(name):
    x, y = CORNER[name]
    return x + (-6 if x < 50 else 6), y + (-6 if y < 50 else 6)


CW = ['TL', 'TR', 'BR', 'BL']

# =================================================================== SET A (about Mock A level)
# A1 (B) series: arrow turns 45° anticlockwise each step
Q('a1', p_series, [Item('arrow', r=30, fill='mid', rot=180)],
  [[Item('arrow', r=30, fill='mid', rot=r)] for r in (135, 225, 90, 0)], 'B',
  [[Item('arrow', r=30, fill='mid', rot=r)] for r in (0, 315, 270, 225)])

# A2 (D) matrix: shape fixed along each row; 1, 2, 3 copies once in every row and column
SH = ['circle', 'square', 'triangle']
g = [[many(SH[r], (r + c) % 3 + 1) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert same(a, many('triangle', 2))
Q('a2', p_matrix, a, [many('triangle', 3), many('triangle', 1), many('square', 2), many('circle', 2)], 'D', g)

# A3 (A) odd one out: number of dots = number of sides, except A
spec = [('hexagon', 5), ('triangle', 3), ('square', 4), ('pentagon', 5), ('diamond', 4)]
ODD('a3', [sd(k, n) for k, n in spec], 'A', lambda f: NSIDES[f[0].kind] == len(f) - 1)

# A4 (C) analogy: turn 180° and white -> hatched
Q('a4', p_analogy, [Item('flag', r=30, fill='hatch', rot=180)],
  [[Item('flag', r=30, fill='white', rot=180)], [Item('flag', r=30, fill='hatch', rot=0)],
   [Item('flag', r=30, fill='hatch', rot=0, flip=True)], [Item('flag', r=30, fill='hatch', rot=90)]], 'C',
  [Item('arrow', r=30, fill='white')], [Item('arrow', r=30, fill='hatch', rot=180)], [Item('flag', r=30, fill='white')])

# A5 (E) rotation: the figure turned 90° anticlockwise
base = [Item('L', 44, 52, 26, 'light'), Item('dot', 78, 22, 7)]
Q('a5', lambda o: p_given(base, '⟲ 90° anticlockwise', o), turn(base, 270),
  [turn(base, 90), turn(base, 180), turn(base, 0, mirror=True), turn(base[:1], 270) + base[1:]], 'E')


# A6 (B) series: dot moves 2 places clockwise round the border; centre alternates circle / square
def ca6(p, k):
    x, y = EDGE8[p % 8]
    return [Item(k, 50, 50, 16, 'light'), Item('dot', x, y, 7)]
Q('a6', p_series, ca6(0, 'circle'), [ca6(0, 'square'), ca6(1, 'circle'), ca6(7, 'circle'), ca6(2, 'circle')], 'B',
  [ca6(0, 'circle'), ca6(2, 'square'), ca6(4, 'circle'), ca6(6, 'square')])

# A7 (A) matrix overlay (add): column 3 = columns 1 and 2 drawn together; a line in both stays
rows = [(('top', 'left'), ('top', 'diag')), (('right',), ('bottom', 'anti')), (('hmid', 'top'), ('left', 'vmid'))]
g = [[ln(*p), ln(*q), ln(*set(p) | set(q))] for p, q in rows]
a = g[2][2]
g[2][2] = None
Q('a7', p_matrix, a, [ln('hmid', 'top', 'left'), ln('top', 'left', 'vmid'), ln('hmid', 'top', 'left', 'vmid', 'diag'),
                      ln('hmid', 'left', 'vmid', 'bottom')], 'A', g)

# A8 (D) folding: right half over left, one hole punched, unfold
hole = (32, 30)
strip, qw = fold_strip([('full-v', None), ('left', hole)])
Q('a8', lambda o: p_custom(strip, qw, o, qh=56), holes([hole, (68, 30)]),
  [holes([hole]), holes([hole, (32, 70)]), holes([hole, (68, 70)]), holes([hole, (48, 30)])], 'D')

# A9 (C) reflection in the dashed (vertical) mirror line
base = [Item('arrow', 42, 52, 26, 'light', rot=45), Item('square', 78, 22, 9, 'dark')]
Q('a9', lambda o: p_given(base, '', o, mirror_line=True), turn(base, 0, mirror=True),
  [base, turn(base, 180), flip_v(base), turn(base[:1], 0, mirror=True) + base[1:]], 'C')

# A10 (E) odd one out: four are the same figure turned; E is a mirror image
base = [Item('L', 46, 50, 28, 'hatch'), Item('dot', 78, 22, 6)]
ODD('a10', [turn(base, 0), turn(base, 90), turn(base, 270), turn(base, 180), turn(base, 90, mirror=True)], 'E',
    lambda f: is_rotation(f, base))

# A11 (A) which net folds to make a cube?
nets = [[(1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2)],      # cross: a real net
        [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],      # 2 x 3 block
        [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (2, 1)],      # five in a row
        [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (2, 2)],      # contains a 2 x 2 block
        [(0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (3, 1)]]      # U: two faces collide
ODD('a11', [net_items(n, unit=17) for n in nets], 'A',
    lambda f: fold(next(n for n in nets if same(net_items(n, unit=17), f))) is None, s=60)

# A12 (B) analogy, three changes: turn 90° clockwise, light -> dark, one more dot
Q('a12', p_analogy, under('triangle', 90, 'dark', 3),
  [under('triangle', 90, 'dark', 2), under('triangle', 90, 'light', 3), under('triangle', 270, 'dark', 3),
   under('triangle', 0, 'dark', 3)], 'B',
  under('arrow', 0, 'light', 1), under('arrow', 90, 'dark', 2), under('triangle', 0, 'light', 2))

# A13 (E) series: one more side each step; shading cycles white -> light -> dark
k13 = [('triangle', 'white'), ('square', 'light'), ('pentagon', 'dark'), ('hexagon', 'white')]
Q('a13', p_series, [Item('heptagon', r=30, fill='light')],
  [[Item(k, r=30, fill=f)] for k, f in (('heptagon', 'dark'), ('octagon', 'light'), ('hexagon', 'light'), ('heptagon', 'white'))],
  'E', [[Item(k, r=30, fill=f)] for k, f in k13])

# A14 (D) matrix: each shape once per row and column; shading fixed down each column
SH = ['circle', 'square', 'triangle']
F = ['white', 'dots', 'dark']
g = [[[Item(SH[(r + c) % 3], r=26, fill=F[c])] for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert same(a, [Item('square', r=26, fill='dark')])
Q('a14', p_matrix, a, [[Item('square', r=26, fill='dots')], [Item('square', r=26, fill='white')],
                       [Item('circle', r=26, fill='dark')], [Item('triangle', r=26, fill='dark')]], 'D', g)

# =================================================================== SET B (Mock A level, a little harder)
# B1 (C) series: triangle turns 90° clockwise; one dot fewer each step
Q('b1', p_series, under('triangle', 0, 'light', 1),
  [under('triangle', 0, 'light', 2), under('triangle', 90, 'light', 1), under('triangle', 180, 'light', 1),
   under('triangle', 0, 'light', 0)], 'C',
  [under('triangle', 90 * k, 'light', 5 - k) for k in range(4)])

# B2 (A) matrix: dots in column 3 = dots in column 1 + dots in column 2
cnt = [(1, 2), (3, 1), (2, 3)]
g = [[dots(p, r=5), dots(q, r=5), dots(p + q, r=5)] for p, q in cnt]
a = g[2][2]
g[2][2] = None
Q('b2', p_matrix, a, [dots(n, r=5) for n in (6, 4, 1, 3)], 'A', g)

# B3 (E) odd one out: sides + lines = 6 in every figure except E (7)
figs = [[Item('triangle', 28, 56, 17, 'white'), Item('triangle', 72, 56, 17, 'light')],
        [Item('square', 50, 50, 30, 'white'), Item('line', 50, 50, 22, rot=0), Item('line', 50, 50, 22, rot=90)],
        [Item('pentagon', 50, 44, 28, 'light'), Item('line', 50, 86, 26, rot=90)],
        [Item('hexagon', 50, 50, 34, 'white')],
        [Item('square', 30, 50, 16, 'light'), Item('triangle', 72, 54, 18, 'white')]]
ODD('b3', figs, 'E', lambda f: sum(NSIDES[i.kind] for i in f) == 6)

# B4 (B) analogy: the figure is reflected in a vertical mirror line
A_ = [Item('flag', 40, 50, 24, 'light'), Item('dot', 78, 24, 6)]
C_ = [Item('L', 42, 50, 26, 'dark'), Item('circle', 78, 78, 9, 'white')]
Q('b4', p_analogy, turn(C_, 0, mirror=True),
  [turn(C_, 180), C_, flip_v(C_), turn(C_[:1], 0, mirror=True) + C_[1:]], 'B',
  A_, turn(A_, 0, mirror=True), C_)

# B5 (D) rotation: the figure turned 180°
base = [Item('chevron', 50, 34, 22, 'hatch'), Item('dot', 24, 78, 7), Item('square', 76, 76, 8, 'white')]
Q('b5', lambda o: p_given(base, '⟳ 180°', o), turn(base, 180),
  [turn(base, 90), turn(base, 270), flip_v(base), turn(base[:1], 180) + base[1:]], 'D')


# B6 (A) series: dot moves clockwise round the corners, square moves anticlockwise
def cb6(d, s_):
    return [Item('dot', *corner(CW[d % 4]), 7), Item('square', *CORNER[CW[s_ % 4]], 10, 'white')]
Q('b6', p_series, cb6(0, 3), [cb6(0, 1), cb6(1, 3), cb6(3, 0), cb6(0, 2)], 'A',
  [cb6(k, 3 - k) for k in range(4)])

# B7 (C) matrix: the arrow turns 90° clockwise each step along a row (each row starts one turn on);
#            shading fixed along each row
F = ['white', 'hatch', 'dark']
g = [[[Item('arrow', r=28, fill=F[r], rot=90 * (r + c) % 360)] for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert same(a, [Item('arrow', r=28, fill='dark', rot=0)])
Q('b7', p_matrix, a, [[Item('arrow', r=28, fill='dark', rot=r)] for r in (180, 90)] +
  [[Item('arrow', r=28, fill='hatch', rot=0)], [Item('arrow', r=28, fill='dark', rot=270)]], 'C', g)

# B8 (E) overlay (cancel): lines in BOTH boxes disappear
pa, pb = {'top', 'left', 'diag'}, {'diag', 'right', 'hmid'}
Q('b8', lambda o: p_ops([ln(*pa), '+', ln(*pb), '=', None], o), ln(*(pa ^ pb)),
  [ln(*(pa | pb)), ln(*((pa ^ pb) - {'hmid'})), ln(*pa), ln('top', 'left', 'right', 'vmid')], 'E')

# B9 (B) reflection in the dashed HORIZONTAL mirror line
base = [Item('flag', 50, 40, 24, 'light'), Item('dot', 80, 18, 6)]
Q('b9', lambda o: p_hmirror(base, o), flip_v(base),
  [turn(base, 0, mirror=True), turn(base, 180), base, flip_v(base[:1]) + base[1:]], 'B')

# B10 (D) odd one out: four are the same figure turned; in D the two parts have swapped places
base = [Item('triangle', 50, 30, 15, 'dark'), Item('circle', 50, 72, 12, 'white')]
swap = [Item('triangle', 50, 72, 15, 'dark'), Item('circle', 50, 30, 12, 'white')]
ODD('b10', [turn(base, 90), turn(base, 180), base, swap, turn(base, 270)], 'D', lambda f: is_rotation(f, base))

# B11 (C) folding: top half down over the bottom, one hole, unfold
hole = (30, 70)
strip, qw = fold_strip([('full-h', None), ('bottom', hole)])
Q('b11', lambda o: p_custom(strip, qw, o, qh=56), holes([hole, (30, 30)]),
  [holes([hole]), holes([hole, (70, 70)]), holes([hole, (70, 30)]), holes([hole, (30, 54)])], 'C')

# B12 (A) analogy: small -> large and one more side; the shading stays
Q('b12', p_analogy, [Item('hexagon', r=34, fill='dark')],
  [[Item('hexagon', r=14, fill='dark')], [Item('pentagon', r=34, fill='dark')], [Item('hexagon', r=34, fill='light')],
   [Item('heptagon', r=34, fill='dark')]], 'A',
  [Item('triangle', r=14, fill='light')], [Item('square', r=34, fill='light')], [Item('pentagon', r=14, fill='dark')])

# B13 (D) series, two rules at different speeds: shape repeats every 3, shading every 2
KS, FS = ('hexagon', 'circle', 'diamond'), ('hatch', 'white')
Q('b13', p_series, [Item('circle', r=28, fill='hatch')],
  [[Item('circle', r=28, fill='white')], [Item('hexagon', r=28, fill='hatch')], [Item('diamond', r=28, fill='hatch')],
   [Item('diamond', r=28, fill='white')]], 'D',
  [[Item(KS[i % 3], r=28, fill=FS[i % 2])] for i in range(4)])

# B14 (E) matrix overlay (add): column 3 = columns 1 and 2 drawn on top of each other (see-through)
ring = Item('circle', 50, 50, 30, 'none')
sq = Item('square', 50, 50, 30, 'none')
tri = Item('triangle', 50, 56, 34, 'none')
V, H, Dg = Item('line', 50, 50, 36, rot=0), Item('line', 50, 50, 36, rot=90), Item('line', 50, 50, 36, rot=45)
cdot = Item('dot', 50, 30, 5)
rows = [([ring], [V]), ([sq], [Dg]), ([tri], [H, cdot])]
g = [[p, q, p + q] for p, q in rows]
a = g[2][2]
g[2][2] = None
Q('b14', p_matrix, a, [[tri, H], [tri, V, cdot], [sq, H, cdot], [Item('triangle', 50, 44, 34, 'none', rot=180), H, cdot]], 'E', g)

# =================================================================== SET C (slightly above Mock A)
# C1 (E) series: small arrow moves clockwise round the corners and turns 45° clockwise each step
def cc1(c, r):
    x, y = CORNER[CW[c % 4]]
    return [Item('arrow', x, y, 17, 'dark', rot=r)]
Q('c1', p_series, cc1(0, 180), [cc1(0, 135), cc1(0, 225), cc1(3, 180), cc1(1, 180)], 'E',
  [cc1(k, 45 * k) for k in range(4)])

# C2 (C) matrix: shape fixed down each column; dots go up by 2 along each row, rows start at 1, 2, 3
SH = ['circle', 'square', 'hexagon']
g = [[sd(SH[c], r + 1 + 2 * c, gap=11, dr=4.2) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert len(a) == 8
Q('c2', p_matrix, a, [sd('hexagon', 6, gap=11, dr=4.2), sd('hexagon', 5, gap=11, dr=4.2), sd('square', 7, gap=11, dr=4.2),
                      sd('hexagon', 8, gap=11, dr=4.2)], 'C', g)

# C3 (A) odd one out: dots = sides - 2, except A
spec = [('pentagon', 2), ('square', 2), ('hexagon', 4), ('triangle', 1), ('octagon', 6)]
ODD('c3', [sd(k, n) for k, n in spec], 'A', lambda f: NSIDES[f[0].kind] - 2 == len(f) - 1)


# C4 (D) analogy, two changes: the whole figure turns 90° clockwise AND the two shadings swap
def fig4(outer, inner, of, inf):
    return [Item(outer, 50, 52, 38, of), Item(inner, 50, 28, 11, inf)]
Q('c4', p_analogy, turn(fig4('hexagon', 'triangle', 'white', 'hatch'), 90),
  [turn(fig4('hexagon', 'triangle', 'hatch', 'white'), 90), fig4('hexagon', 'triangle', 'white', 'hatch'),
   turn(fig4('hexagon', 'triangle', 'white', 'hatch'), 270), turn(fig4('hexagon', 'triangle', 'white', 'hatch'), 180)], 'D',
  fig4('pentagon', 'circle', 'white', 'dark'), turn(fig4('pentagon', 'circle', 'dark', 'white'), 90),
  fig4('hexagon', 'triangle', 'hatch', 'white'))

# C5 (B) rotation: the three-part figure turned 90° clockwise
base = [Item('flag', 44, 54, 24, 'light'), Item('dot', 20, 20, 6), Item('triangle', 78, 80, 9, 'dark')]
Q('c5', lambda o: p_given(base, '⟳ 90° clockwise', o), turn(base, 90),
  [turn(base, 270), turn(base, 90, mirror=True), turn(base, 180), turn(base[::2], 90) + [base[1]]], 'B')

# C6 (E) series: the turn grows each step: +45°, +90°, +135°, then +180°
Q('c6', p_series, [Item('L', r=28, fill='dark', rot=90)],
  [[Item('L', r=28, fill='dark', rot=r)] for r in (0, 45, 315, 180)], 'E',
  [[Item('L', r=28, fill='dark', rot=r)] for r in (0, 45, 135, 270)])

# C7 (D) matrix overlay (cancel) in all three rows
rows = [({'top', 'vmid', 'left'}, {'vmid', 'bottom'}), ({'diag', 'right'}, {'diag', 'top', 'hmid'}),
        ({'left', 'anti', 'hmid'}, {'anti', 'right', 'bottom'})]
g = [[ln(*p), ln(*q), ln(*(p ^ q))] for p, q in rows]
p, q = rows[2]
a = g[2][2]
g[2][2] = None
Q('c7', p_matrix, a, [ln(*(p | q)), ln(*((p ^ q) - {'hmid'})), ln(*((p ^ q) | {'top'})), ln(*p)], 'D', g)

# C8 (A) cube: which symbol is opposite the hexagon?
net = [(1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (2, 2)]
syms = ['hex', 'circle', 'star', 'tri', 'dots', 'cross']
ans = cube_opposite(net, syms, 'hex')
assert ans == 'cross', ans
rest = [k for k in syms if k not in ('hex', ans)]
Q('c8', lambda o: p_custom(net_svg(net, syms, unit=22), 4 * 22, o, qh=3 * 22), [SYM[ans](50, 50, 30)],
  [[SYM[k](50, 50, 30)] for k in rest], 'A')

# C9 (C) reflection in the dashed vertical mirror line (three parts)
base = [Item('arrow', 40, 58, 22, 'hatch', rot=315), Item('dot', 80, 22, 6), Item('circle', 24, 22, 8, 'white')]
Q('c9', lambda o: p_given(base, '', o, mirror_line=True), turn(base, 0, mirror=True),
  [turn(base, 180), flip_v(base), base, turn(base, 90)], 'C')

# C10 (B) which is NOT a net of a cube?
nets = [[(0, 1), (1, 1), (2, 1), (3, 1), (1, 0), (1, 2)],      # cross (1-4-1)
        [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (3, 1)],      # 2 x 2 block: NOT a net
        [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2)],      # staircase
        [(0, 0), (0, 1), (1, 1), (2, 1), (3, 1), (3, 2)],      # 1-4-1 Z
        [(0, 0), (1, 0), (2, 0), (2, 1), (3, 1), (4, 1)]]      # 3-3
ODD('c10', [net_items(n, unit=16) for n in nets], 'B',
    lambda f: fold(next(n for n in nets if same(net_items(n, unit=16), f))) is not None, s=60)

# C11 (E) folding twice: top half down, then left over right; one hole -> four holes
hole = (66, 74)
strip, qw = fold_strip([('full-h', None), ('bottom-v', None), ('quarter', hole)])
Q('c11', lambda o: p_custom(strip, qw, o, qh=56), holes([(x, y) for x in (66, 34) for y in (74, 26)]),
  [holes([hole, (34, 74)]), holes([hole, (66, 26)]), holes([hole, (34, 74), (66, 26)]),
   holes([(x, y) for x in (66, 50) for y in (74, 58)])], 'E')


# C12 (A) analogy: reflect top <-> bottom, and the main shape goes light -> dark
A_ = [Item('flag', 50, 44, 24, 'light'), Item('dot', 76, 82, 6)]
B_ = flip_v([Item('flag', 50, 44, 24, 'dark'), Item('dot', 76, 82, 6)])
C_ = [Item('L', 46, 44, 24, 'light'), Item('square', 22, 82, 8, 'white')]
Cd = [Item('L', 46, 44, 24, 'dark'), Item('square', 22, 82, 8, 'white')]
Q('c12', p_analogy, flip_v(Cd), [flip_v(C_), turn(Cd, 0, mirror=True), turn(Cd, 180), Cd], 'A', A_, B_, C_)

# C13 (B) series, three rules: flag turns 90° anticlockwise; one more dot; shading white -> hatch -> dark
FL = ('white', 'hatch', 'dark')
Q('c13', p_series, under('flag', 0, 'hatch', 5),
  [under('flag', 0, 'dark', 5), under('flag', 180, 'hatch', 5), under('flag', 0, 'hatch', 4),
   under('flag', 0, 'hatch', 5, flip=True)], 'B',
  [under('flag', (360 - 90 * i) % 360, FL[i % 3], i + 1) for i in range(4)])

# C14 (D) matrix, three rules: shapes once per row/column; turn 90° clockwise per column; shadings once per row/column
SH = ['arrow', 'kite', 'triangle']
F = ['white', 'dots', 'dark']
g = [[[Item(SH[(r + c) % 3], r=28, fill=F[(2 * r + c) % 3], rot=90 * c)] for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert same(a, [Item('kite', r=28, fill='white', rot=180)])
Q('c14', p_matrix, a, [[Item('kite', r=28, fill='dots', rot=180)], [Item('kite', r=28, fill='white', rot=90)],
                       [Item('triangle', r=28, fill='white', rot=180)], [Item('kite', r=28, fill='white', rot=0)]], 'D', g)

# =================================================================== SET D (above Mock A)
# D1 (D) series: dark dot moves 1 place clockwise, white ring 3 places clockwise (8 border places)
def cd1(d, w):
    (dx, dy), (wx, wy) = EDGE8[d % 8], EDGE8[w % 8]
    return [Item('square', 50, 50, 14, 'light'), Item('circle', wx, wy, 8, 'white'), Item('dot', dx, dy, 7)]
Q('d1', p_series, cd1(4, 1), [cd1(4, 7), cd1(5, 1), cd1(4, 0), cd1(3, 1)], 'D',
  [cd1(k, 5 + 3 * k) for k in range(4)])

# D2 (B) matrix overlay (cancel) with dots: column 3 = columns 1 and 2, dots in both places vanish
rows = [({0, 4, 8}, {2, 4, 6}), ({1, 3, 4}, {4, 5, 7}), ({0, 1, 2, 5}, {2, 5, 7, 8})]
g = [[dp(p), dp(q), dp(p ^ q)] for p, q in rows]
p, q = rows[2]
a = g[2][2]
g[2][2] = None
assert same(a, dp({0, 1, 7, 8}))
Q('d2', p_matrix, a, [dp(p | q), dp(p & q), dp({0, 1, 7}), dp({0, 1, 6, 7})], 'B', g)

# D3 (E) odd one out: the sides add up to 10 in every figure except E (11)
figs = [[Item('pentagon', 30, 50, 17, 'white'), Item('pentagon', 70, 50, 17, 'dark')],
        [Item('hexagon', 30, 50, 18, 'light'), Item('square', 72, 50, 14, 'white')],
        [Item('triangle', 28, 54, 17, 'dark'), Item('heptagon', 70, 50, 18, 'white')],
        [Item('triangle', 28, 34, 14, 'white'), Item('triangle', 72, 34, 14, 'light'), Item('square', 50, 72, 14, 'white')],
        [Item('square', 28, 34, 12, 'light'), Item('square', 72, 34, 12, 'white'), Item('triangle', 50, 74, 16, 'white')]]
ODD('d3', figs, 'E', lambda f: sum(NSIDES[i.kind] for i in f) == 10)


# D4 (A) analogy, three changes: reflect in a vertical mirror, swap the two shadings, one dot fewer
def fd4(kind, f1, f2, n):
    return [Item(kind, 40, 42, 22, f1), Item('circle', 80, 18, 8, f2)] + dots(n, r=4.2, cy=86, gap=11, per_row=5)
M = lambda f: turn(f, 0, mirror=True)
Q('d4', p_analogy, M(fd4('L', 'white', 'hatch', 3)),
  [fd4('L', 'white', 'hatch', 3), M(fd4('L', 'hatch', 'white', 3)), M(fd4('L', 'white', 'hatch', 4)),
   turn(fd4('L', 'white', 'hatch', 3), 180)], 'A',
  fd4('flag', 'dark', 'white', 3), M(fd4('flag', 'white', 'dark', 2)), fd4('L', 'hatch', 'white', 4))

# D5 (C) rotation: three-part figure turned 90° anticlockwise
base = [Item('L', 40, 58, 22, 'hatch'), Item('arrow', 78, 24, 11, 'dark', rot=90), Item('dot', 22, 20, 6)]
arrow_kept = turn(base, 270)
arrow_kept = [Item('arrow', i.x, i.y, i.r, i.fill, 90) if i.kind == 'arrow' else i for i in arrow_kept]
Q('d5', lambda o: p_given(base, '⟲ 90° anticlockwise', o), turn(base, 270),
  [turn(base, 90), turn(base, 270, mirror=True), turn(base, 180), arrow_kept], 'C')


# D6 (D) series: dot jumps 1, 2, 3, then 4 places clockwise; ring moves 1 place anticlockwise
def cd6(d, w):
    (dx, dy), (wx, wy) = EDGE8[d % 8], EDGE8[w % 8]
    return [Item('circle', 50, 50, 15, 'hatch'), Item('circle', wx, wy, 8, 'white'), Item('dot', dx, dy, 7)]
Q('d6', p_series, cd6(2, 0), [cd6(1, 0), cd6(2, 1), cd6(7, 0), cd6(2, 7)], 'D',
  [cd6(d, 4 - k) for k, d in enumerate((0, 1, 3, 6))])

# D7 (A) matrix, three rules: outer shape by row; dots = row + column + 1; shading repeats along the diagonals
SH = ['circle', 'square', 'hexagon']
F = ['white', 'light', 'mid']
g = [[sd(SH[r], r + c + 1, fill=F[(r + c) % 3], gap=12, dr=4.4) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert same(a, sd('hexagon', 5, fill='light', gap=12, dr=4.4))
Q('d7', p_matrix, a, [sd('hexagon', 5, fill='white', gap=12, dr=4.4), sd('hexagon', 4, fill='light', gap=12, dr=4.4),
                      sd('square', 5, fill='light', gap=12, dr=4.4), sd('hexagon', 6, fill='light', gap=12, dr=4.4)], 'A', g)

# D8 (B) overlay (cancel) with dots: dots in both boxes disappear
pa, pb = {0, 2, 4, 6}, {1, 2, 4, 7, 8}
Q('d8', lambda o: p_ops([dp(pa), '+', dp(pb), '=', None], o), dp(pa ^ pb),
  [dp(pa | pb), dp(pa & pb), dp(pa), dp((pa ^ pb) - {8})], 'B')

# D9 (E) two moves: reflect in a vertical mirror, THEN turn 90° clockwise
base = [Item('flag', 42, 52, 24, 'light'), Item('dot', 78, 22, 6)]
Q('d9', lambda o: p_given(base, '| then ⟳ 90°', o), turn(turn(base, 0, mirror=True), 90),
  [turn(base, 90), turn(turn(base, 0, mirror=True), 270), turn(base, 0, mirror=True), flip_v(base)], 'E')

# D10 (C) odd one out: four are the same figure turned; C is a mirror image
base = [Item('chevron', 44, 46, 22, 'hatch'), Item('square', 78, 20, 8, 'dark'), Item('dot', 22, 80, 6)]
ODD('d10', [turn(base, 180), turn(base, 90), turn(base, 0, mirror=True), turn(base, 270), base], 'C',
    lambda f: is_rotation(f, base))

# D11 (B) cube: which symbol is opposite the star?
net = [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2)]
syms = ['circle', 'star', 'tri', 'hex', 'dots', 'diamond']
ans = cube_opposite(net, syms, 'star')
rest = [k for k in syms if k not in ('star', ans)]
Q('d11', lambda o: p_custom(net_svg(net, syms, unit=22), 4 * 22, o, qh=3 * 22), [SYM[ans](50, 50, 30)],
  [[SYM[k](50, 50, 30)] for k in rest], 'B')
D11_OPP = ans

# D12 (D) analogy, three changes: one more side, one dot fewer, white <-> dark
Q('d12', p_analogy, under('hexagon', 0, 'white', 2, r=26),
  [under('hexagon', 0, 'white', 4, r=26), under('hexagon', 0, 'dark', 2, r=26), under('pentagon', 0, 'white', 2, r=26),
   under('heptagon', 0, 'white', 2, r=26)], 'D',
  under('triangle', 0, 'white', 4, r=26), under('square', 0, 'dark', 3, r=26), under('pentagon', 0, 'dark', 3, r=26))

# D13 (A) series, three rules at different speeds: shape repeats every 3, shading every 2, size grows every step
KS, FS = ('triangle', 'pentagon', 'circle'), ('white', 'dark')
c13 = lambda i, k=None, f=None, r=None: [Item(k or KS[i % 3], 50, 50, r or 14 + 5 * i, f or FS[i % 2])]
Q('d13', p_series, c13(4), [c13(4, f='dark'), c13(4, r=29), c13(4, k='circle'), c13(4, k='triangle')], 'A',
  [c13(i) for i in range(4)])

# D14 (E) matrix overlay (cancel) in all three rows, with more shared lines
rows = [({'top', 'diag', 'vmid'}, {'diag', 'vmid', 'bottom'}), ({'left', 'hmid', 'anti'}, {'right', 'hmid', 'top'}),
        ({'top', 'left', 'diag', 'hmid'}, {'hmid', 'diag', 'right', 'anti'})]
g = [[ln(*p), ln(*q), ln(*(p ^ q))] for p, q in rows]
p, q = rows[2]
a = g[2][2]
g[2][2] = None
Q('d14', p_matrix, a, [ln(*(p | q)), ln('top', 'left', 'right'), ln('top', 'left', 'right', 'anti', 'hmid'),
                       ln('top', 'left', 'right', 'diag')], 'E', g)

# =================================================================== DOUBLE-UP BANK (Extension Sheet): x1-x14
# x1 (E) series: dots go up by 1, 2, 3, then 4: 1, 2, 4, 7 -> 11
Q('x1', p_series, dots(11, r=4.5, gap=13), [dots(n, r=4.5, gap=13) for n in (10, 9, 12, 8)], 'E',
  [dots(n, r=4.5, gap=13) for n in (1, 2, 4, 7)])


# x2 (C) matrix: outer shape fixed down each column; small inner shape fixed along each row
def nest2(o, i_):
    return [Item(o, 50, 50, 40, 'white'), Item(i_, 50, 52 if i_ == 'triangle' else 50, 13, 'dark')]
OUT_, IN_ = ['circle', 'square', 'hexagon'], ['triangle', 'circle', 'diamond']
g = [[nest2(OUT_[c], IN_[r]) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
Q('x2', p_matrix, a, [nest2('hexagon', 'circle'), nest2('square', 'diamond'), nest2('diamond', 'hexagon'),
                      nest2('hexagon', 'triangle')], 'C', g)

# x3 (A) odd one out: the dot is inside the shape in every figure except A
figs = [[Item('square', 40, 50, 22, 'light'), Item('dot', 82, 20, 6)],
        [Item('triangle', 50, 56, 34, 'white'), Item('dot', 50, 66, 6)],
        [Item('circle', 50, 50, 32, 'light'), Item('dot', 64, 38, 6)],
        [Item('pentagon', 50, 50, 34, 'white'), Item('dot', 38, 56, 6)],
        [Item('hexagon', 50, 50, 34, 'light'), Item('dot', 50, 30, 6)]]
inside = lambda f: (f[1].x - f[0].x) ** 2 + (f[1].y - f[0].y) ** 2 < (0.7 * f[0].r) ** 2
ODD('x3', figs, 'A', inside)

# x4 (D) analogy: white -> dark AND a vertical line is drawn through the middle
Vl = Item('line', 50, 50, 40, rot=0)
Q('x4', p_analogy, [Item('square', r=28, fill='dark'), Vl],
  [[Item('square', r=28, fill='white'), Vl], [Item('square', r=28, fill='dark')],
   [Item('square', r=28, fill='dark'), Item('line', 50, 50, 40, rot=90)], [Item('circle', r=28, fill='dark'), Vl]], 'D',
  [Item('circle', r=28, fill='white')], [Item('circle', r=28, fill='dark'), Vl], [Item('square', r=28, fill='white')])

# x5 (B) reflection in the dashed horizontal mirror line (three parts)
base = [Item('arrow', 40, 36, 20, 'hatch', rot=45), Item('dot', 80, 20, 6), Item('square', 22, 76, 8, 'dark')]
Q('x5', lambda o: p_hmirror(base, o), flip_v(base),
  [turn(base, 0, mirror=True), turn(base, 180), base, turn(base, 90)], 'B')

# x6 (C) series: arrow turns 90° anticlockwise each step and alternates large / small
fr = [[Item('arrow', r=r, fill='light', rot=rot)] for rot, r in ((0, 32), (270, 18), (180, 32), (90, 18))]
Q('x6', p_series, [Item('arrow', r=32, fill='light', rot=0)],
  [[Item('arrow', r=18, fill='light', rot=0)], [Item('arrow', r=32, fill='light', rot=90)],
   [Item('arrow', r=32, fill='light', rot=270)], [Item('arrow', r=18, fill='light', rot=270)]], 'C', fr)

# x7 (E) matrix overlay (add) with dots: column 3 = columns 1 and 2 together; a dot in both stays
rows = [({0, 4}, {4, 8}), ({1, 3}, {5, 7}), ({0, 2, 6}, {2, 8})]
g = [[dp(p), dp(q), dp(p | q)] for p, q in rows]
p, q = rows[2]
a = g[2][2]
g[2][2] = None
Q('x7', p_matrix, a, [dp(p ^ q), dp({0, 2, 6}), dp({0, 2, 8}), dp({0, 2, 6, 8, 4})], 'E', g)

# x8 (A) folding: right half over left, two holes punched, unfold -> four holes
h1, h2 = (30, 28), (36, 70)
strip = fold_step_svg('full-v', 56, 0, 0) + f'<text x="65" y="34" text-anchor="middle" font-size="16" fill="{INK}">→</text>' + \
    fold_step_svg('left', 56, 74, 0, h1) + \
    f'<circle cx="{74 + h2[0] * .56:.1f}" cy="{h2[1] * .56:.1f}" r="{5.5 * .56:.1f}" fill="#fff" stroke="{INK}" stroke-width="1.6"/>'
Q('x8', lambda o: p_custom(strip, 130, o, qh=56), holes([h1, h2, (70, 28), (64, 70)]),
  [holes([h1, h2]), holes([h1, h2, (70, 70), (64, 28)]), holes([h1, h2, (70, 28)]), holes([h1, h2, (30, 72), (36, 30)])], 'A')

# x9 (D) rotation: the three-part figure turned 180°
base = [Item('kite', 42, 44, 22, 'mid'), Item('dot', 80, 80, 6), Item('circle', 78, 22, 8, 'white')]
Q('x9', lambda o: p_given(base, '⟳ 180°', o), turn(base, 180),
  [turn(base, 90), flip_v(base), turn(base, 0, mirror=True), turn(base[:1], 180) + base[1:]], 'D')

# x10 (B) odd one out: four are the same figure turned; B is a mirror image
base = [Item('flag', 46, 50, 26, 'light'), Item('square', 80, 80, 8, 'dark')]
ODD('x10', [turn(base, 90), turn(base, 0, mirror=True), turn(base, 180), base, turn(base, 270)], 'B',
    lambda f: is_rotation(f, base))

# x11 (E) which is NOT a net of a cube?
nets = [[(0, 0), (1, 0), (1, 1), (2, 1), (3, 1), (3, 2)],
        [(1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (3, 2)],
        [(0, 0), (1, 0), (2, 0), (2, 1), (3, 1), (4, 1)],
        [(1, 0), (1, 1), (0, 1), (2, 1), (3, 1), (1, 2)],
        [(0, 0), (1, 0), (2, 0), (3, 0), (1, 1), (2, 1)]]
ODD('x11', [net_items(n, unit=16) for n in nets], 'E',
    lambda f: fold(next(n for n in nets if same(net_items(n, unit=16), f))) is not None, s=60)

# x12 (D) analogy: reflect top <-> bottom and one dot fewer
def f12(kind, n, fill):
    return [Item(kind, 50, 34, 22, fill)] + dots(n, r=4.2, cy=82, gap=11, per_row=5)
Q('x12', p_analogy, flip_v(f12('L', 2, 'hatch')),
  [flip_v(f12('L', 3, 'hatch')), f12('L', 2, 'hatch'), turn(f12('L', 2, 'hatch'), 180), flip_v(f12('L', 2, 'dark'))], 'D',
  f12('flag', 4, 'light'), flip_v(f12('flag', 3, 'light')), f12('L', 3, 'hatch'))


# x13 (A) series, three rules: one more side each step; shading cycles white -> light -> dark; dot moves clockwise round the corners
def c13x(k, f, c):
    return [Item(k, 50, 52, 24, f), Item('dot', *corner(CW[c % 4]), 6)]
K13 = ['triangle', 'square', 'pentagon', 'hexagon', 'heptagon']
F13 = ['white', 'light', 'dark']
Q('x13', p_series, c13x('heptagon', 'light', 0),
  [c13x('heptagon', 'dark', 0), c13x('heptagon', 'light', 3), c13x('hexagon', 'light', 0), c13x('octagon', 'light', 0)], 'A',
  [c13x(K13[i], F13[i % 3], i) for i in range(4)])

# x14 (C) matrix overlay (cancel) in all three rows
rows = [({'top', 'hmid'}, {'hmid', 'left'}), ({'diag', 'anti', 'right'}, {'anti', 'bottom'}),
        ({'vmid', 'top', 'anti'}, {'top', 'diag', 'bottom'})]
g = [[ln(*p), ln(*q), ln(*(p ^ q))] for p, q in rows]
p, q = rows[2]
a = g[2][2]
g[2][2] = None
Q('x14', p_matrix, a, [ln(*(p | q)), ln('vmid', 'anti', 'diag'), ln('vmid', 'anti', 'diag', 'bottom', 'hmid'),
                       ln(*q)], 'C', g)

# =================================================================== save rows and print the answers
EXPECT = {'a': 'BDACEBADCEABED', 'b': 'CAEBDACEBDCADE', 'c': 'ECADBEDACBEABD', 'd': 'DBEACDABECBDAE',
          'x': 'ECADBCEADBEDAC'}
for s_ in 'abcdx':
    names = [f'{s_}{i}' for i in range(1, 15)]
    for i in range(0, 14, 2):
        labs = [str(i + 1), str(i + 2)] if s_ != 'x' else [f'X{i + 23}', f'X{i + 24}']
        save_row(f'{s_}-{i + 1:02d}-{i + 2:02d}.svg', names[i:i + 2], labs)
    got = ''.join(ANSWERS[n] for n in names)
    print(f'Set {s_.upper()} AR 1-14:' if s_ != 'x' else 'Double-up bank X1-X14:', got, {L: got.count(L) for L in LETTERS})
    assert got == EXPECT[s_], (s_, got)
    assert not any(got[i] == got[i + 1] == got[i + 2] for i in range(12))
print('C8 opposite the hexagon: cross · D11 opposite the star:', D11_OPP)
