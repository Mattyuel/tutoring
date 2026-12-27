"""Session 9 (full mock ASET) abstract-reasoning diagrams. Run from the repo root:
    python3 worksheets/gate/session-09/diagrams/make.py

35 mock puzzles (series, matrices, odd one out, analogies, rotation/reflection, overlays, nets,
cube faces, paper folding) + 8 for the Extension Sheet (fix-it bank) + 6 for the home set.
To fit 35 puzzles into the booklet, puzzles are drawn small and two to a row (`ar-01-02.svg`,
…): the question number is printed inside the SVG.

Every puzzle checks its intended answer in code:
  * series / matrix / analogy / rotation / overlay / folding: check_unique (exactly one option
    looks like the answer, and no two options look alike);
  * odd one out: the rule is tested on every figure and only the intended one breaks it;
  * nets and cube faces: a rolling-cube simulation (verified to find exactly 11 cube nets among
    the 35 free hexominoes).
The ANSWERS printed at the end must match answers.md.
"""
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import Item, cell, draw_item, svg, save, check_unique, same, LETTERS, INK  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}
PANELS = {}

S = 40          # frame size in the compact layout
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


# =================================================================== THE MOCK: 35 puzzles
# 1 (A) series: arrow turns 90° clockwise each step
a1 = [Item('arrow', r=30, fill='dark', rot=0)]
o = place(a1, [[Item('arrow', r=30, fill='dark', rot=r)] for r in (90, 180, 45, 270)], 'A')
check_unique(a1, o, 'A')
register('m01', p_series([[Item('arrow', r=30, fill='dark', rot=r)] for r in (0, 90, 180, 270)], o), 'A')

# 2 (B) series: dots go up by 2: 1, 3, 5, 7 -> 9
a = dots(9)
o = place(a, [dots(n) for n in (8, 10, 6, 11)], 'B')
check_unique(a, o, 'B')
register('m02', p_series([dots(n) for n in (1, 3, 5, 7)], o), 'B')


# 3 (D) odd one out: the small dark shape inside is the same shape as the outer one, except D
def nested(outer, inner, rot=0):
    return [Item(outer, r=36, fill='white', rot=rot), Item(inner, r=13, fill='dark', rot=rot)]
figs = [nested('square', 'square'), nested('triangle', 'triangle'), nested('circle', 'circle'),
        nested('hexagon', 'circle'), nested('pentagon', 'pentagon')]
assert [f[0].kind != f[1].kind for f in figs] == [False, False, False, True, False]
register('m03', p_odd(figs), 'D')

# 4 (A) analogy: large white -> small dark, same shape
a = [Item('hexagon', r=14, fill='dark')]
o = place(a, [[Item('hexagon', r=34, fill='dark')], [Item('hexagon', r=14, fill='white')],
              [Item('pentagon', r=14, fill='dark')], [Item('triangle', r=14, fill='dark')]], 'A')
check_unique(a, o, 'A')
register('m04', p_analogy([Item('triangle', r=34, fill='white')], [Item('triangle', r=14, fill='dark')],
                          [Item('hexagon', r=34, fill='white')], o), 'A')

# 5 (E) matrix: each row has circle, square, triangle (Latin); shading fixed per row
SH5 = ['circle', 'square', 'triangle']
F5 = ['white', 'light', 'dark']
g = [[[Item(SH5[(r + c) % 3], r=26, fill=F5[r])] for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
o = place(a, [[Item('triangle', r=26, fill='dark')], [Item('square', r=26, fill='light')],
              [Item('circle', r=26, fill='dark')], [Item('square', r=26, fill='white')]], 'E')
check_unique(a, o, 'E')
register('m05', p_matrix(g, o), 'E')


# 6 (D) series: dot moves clockwise round the corners; centre alternates square / circle
def c6(corner, shape):
    x, y = CORNER[corner]
    return [Item(shape, 50, 50, 16, 'light'), Item('dot', x + (-8 if x < 50 else 8), y + (-8 if y < 50 else 8), 7)]
fr = [c6(c, s_) for c, s_ in (('TL', 'square'), ('TR', 'circle'), ('BR', 'square'), ('BL', 'circle'))]
a = c6('TL', 'square')
o = place(a, [c6('TL', 'circle'), c6('TR', 'square'), c6('BL', 'square'), c6('BR', 'circle')], 'D')
check_unique(a, o, 'D')
register('m06', p_series(fr, o), 'D')

# 7 (C) rotation: the figure turned 90° clockwise
base7 = [Item('flag', 50, 52, 30, 'light'), Item('dot', 20, 20, 7)]
a = turn(base7, 90)
o = place(a, [turn(base7, 270), turn(base7, 180), turn(base7, 0, mirror=True), turn(base7, 90, mirror=True)], 'C')
check_unique(a, o, 'C')
register('m07', p_given(base7, '⟳ 90° clockwise', o), 'C')

# 8 (B) matrix: dots: each row 1 more than the row above, each column 1 more than the column to its left
g = [[dots(r + c + 1, r=5) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
o = place(a, [dots(n, r=5) for n in (4, 6, 3, 7)], 'B')
check_unique(a, o, 'B')
register('m08', p_matrix(g, o), 'B')

# 9 (D) series: triangle turns 180° each step; shading cycles white -> light -> dark
fr = [[Item('triangle', r=30, fill=f, rot=r)] for r, f in ((0, 'white'), (180, 'light'), (0, 'dark'), (180, 'white'))]
a = [Item('triangle', r=30, fill='light', rot=0)]
o = place(a, [[Item('triangle', r=30, fill='light', rot=180)], [Item('triangle', r=30, fill='white', rot=0)],
              [Item('triangle', r=30, fill='dark', rot=0)], [Item('triangle', r=30, fill='dark', rot=180)]], 'D')
check_unique(a, o, 'D')
register('m09', p_series(fr, o), 'D')

# 10 (E) odd one out: four are the same L turned; E is its mirror image
L = [Item('L', r=32, fill='mid')]
figs = [turn(L, 0), turn(L, 90), turn(L, 180), turn(L, 270), turn(L, 90, mirror=True)]
rots = [turn(L, k) for k in (0, 90, 180, 270)]
assert [any(same(f, q) for q in rots) for f in figs] == [True, True, True, True, False]
register('m10', p_odd(figs), 'E')

# 11 (A) analogy: the whole figure turns 90° clockwise
A11 = [Item('arrow', 42, 46, 24, 'white'), Item('square', 78, 80, 9, 'dark')]
C11 = [Item('chevron', 50, 38, 22, 'light'), Item('dot', 22, 78, 7), Item('circle', 76, 78, 8, 'white')]
a = turn(C11, 90)
o = place(a, [turn(C11, 270), turn(C11, 90, mirror=True), turn(C11, 180),
              [Item(i.kind, i.x, i.y, i.r, 'dark' if i.kind == 'chevron' else i.fill, i.rot, i.flip) for i in turn(C11, 90)]], 'A')
check_unique(a, o, 'A')
register('m11', p_analogy(A11, turn(A11, 90), C11, o), 'A')

# 12 (C) overlay (add): in each row, the first two boxes are put together to make the third.
r1a = {((0, 0), (2, 0)), ((0, 0), (0, 2))}
r1b = {((0, 0), (2, 0)), ((2, 0), (2, 2))}          # shares the top line with r1a: it stays (so: add, not cancel)
r2a = {((0, 2), (2, 2)), ((0, 0), (2, 2))}
r2b = {((0, 0), (2, 2)), ((2, 0), (0, 2))}          # shares a diagonal with r2a
ans12 = r2a | r2b
g = [[lines(r1a), lines(r1b), lines(r1a | r1b)], [lines(r2a), lines(r2b), None]]
a = lines(ans12)
o = place(a, [lines(r2a ^ r2b), lines(r2a), lines(ans12 | {((0, 0), (0, 2))}), lines(r2b)], "C")
check_unique(a, o, 'C')
register('m12', p_matrix(g, o), 'C')

# 13 (D) matrix: arrow turns 90° clockwise along each row (rows start 45° apart); shading by column
F13 = ['white', 'light', 'dark']
g = [[[Item('arrow', r=28, fill=F13[c], rot=45 * r + 90 * c)] for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
o = place(a, [[Item('arrow', r=28, fill='light', rot=270)], [Item('arrow', r=28, fill='dark', rot=90)],
              [Item('arrow', r=28, fill='dark', rot=225)], [Item('arrow', r=28, fill='dark', rot=315)]], 'D')
check_unique(a, o, 'D')
register('m13', p_matrix(g, o), 'D')

# 14 (E) series: dark circle moves clockwise, hatched circle moves anticlockwise (4 corners)
POS4 = [(30, 30), (70, 30), (70, 70), (30, 70)]


def c14(d, h):
    return [Item('circle', x, y, 14, 'dark' if i == d else 'hatch' if i == h else 'white') for i, (x, y) in enumerate(POS4)]
fr = [c14(k % 4, (1 - k) % 4) for k in range(4)]
a = c14(0, 1)
o = place(a, [c14(1, 0), c14(0, 3), c14(2, 1), c14(0, 2)], 'E')
check_unique(a, o, 'E')
register('m14', p_series(fr, o), 'E')

# 15 (C) reflection in the dashed mirror line (vertical)
base15 = [Item('L', 40, 50, 30, 'white'), Item('dot', 76, 24, 7), Item('triangle', 74, 74, 12, 'dark')]
a = turn(base15, 0, mirror=True)
o = place(a, [turn(base15, 180), base15, flip_v(base15),
              turn(base15, 0, mirror=True)[:1] + [Item('dot', 24, 76, 7), Item('triangle', 26, 26, 12, 'dark')]], 'C')
check_unique(a, o, 'C')
register('m15', p_given(base15, '', o, mirror_line=True), 'C')

# 16 (D) which net folds to make a cube?
nets16 = [
    [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],          # 2 x 3 block
    [(0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (2, 0)],          # five in a row
    [(0, 0), (1, 0), (1, 1), (2, 1), (1, 2), (2, 2)],          # contains a 2 x 2 block
    [(0, 0), (0, 1), (1, 1), (2, 1), (3, 1), (3, 2)],          # 1-4-1 "Z": a real net
    [(0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (3, 1)],          # U shape: two faces collide
]
valid = [fold(n) is not None for n in nets16]
assert valid == [False, False, False, True, False], valid
register('m16', p_odd([net_items(n, unit=18) for n in nets16], s=60), 'D')


# 17 (B) odd one out: dots inside = number of sides - 1, except B
def sd(shape, n, r=34, sides=None):
    cy = 58 if shape == 'triangle' else 50
    return [Item(shape, 50, 50, r, 'white')] + dots(n, r=4, cy=cy, gap=11)
SIDES = {'triangle': 3, 'square': 4, 'diamond': 4, 'pentagon': 5, 'hexagon': 6}
spec17 = [('triangle', 2), ('square', 4), ('hexagon', 5), ('pentagon', 4), ('diamond', 3)]
assert [SIDES[s_] - 1 != n for s_, n in spec17] == [False, True, False, False, False]
register('m17', p_odd([sd(s_, n) for s_, n in spec17]), 'B')

# 18 (C) matrix: shapes and shadings each appear once in every row and column (two Latin squares)
SH18 = ['circle', 'square', 'hexagon']
F18 = ['white', 'hatch', 'dark']
g = [[[Item(SH18[(r + c) % 3], r=26, fill=F18[(r + 2 * c) % 3])] for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert a == [Item('square', r=26, fill='white')]
o = place(a, [[Item('square', r=26, fill='hatch')], [Item('square', r=26, fill='dark')],
              [Item('circle', r=26, fill='white')], [Item('hexagon', r=26, fill='white')]], 'C')
check_unique(a, o, 'C')
register('m18', p_matrix(g, o), 'C')

# 19 (A) analogy: the two shapes swap sides and the left one turns 90° clockwise
A19 = [Item('arrow', 28, 50, 20, 'dark'), Item('circle', 74, 50, 14, 'white')]
B19 = [Item('arrow', 72, 50, 20, 'dark', rot=90), Item('circle', 26, 50, 14, 'white')]
C19 = [Item('triangle', 28, 54, 20, 'light'), Item('square', 74, 50, 14, 'dark')]
a = [Item('triangle', 72, 50, 20, 'light', rot=90), Item('square', 26, 50, 14, 'dark')]
o = place(a, [[Item('triangle', 72, 54, 20, 'light'), Item('square', 26, 50, 14, 'dark')],
              [Item('triangle', 28, 50, 20, 'light', rot=90), Item('square', 74, 50, 14, 'dark')],
              [Item('triangle', 72, 50, 20, 'light', rot=270), Item('square', 26, 50, 14, 'dark')],
              [Item('triangle', 72, 50, 20, 'dark', rot=90), Item('square', 26, 50, 14, 'light')]], 'A')
check_unique(a, o, 'A')
register('m19', p_analogy(A19, B19, C19, o), 'A')

# 20 (C) series: kite turns 45° clockwise each step and alternates large / small
fr = [[Item('kite', r=r, fill='mid', rot=rot)] for rot, r in ((0, 34), (45, 18), (90, 34), (135, 18))]
a = [Item('kite', r=34, fill='mid', rot=180)]
o = place(a, [[Item('kite', r=18, fill='mid', rot=180)], [Item('kite', r=34, fill='mid', rot=0)],
              [Item('kite', r=34, fill='mid', rot=225)], [Item('kite', r=34, fill='mid', rot=135)]], 'C')
check_unique(a, o, 'C')
register('m20', p_series(fr, o), 'C')

# 21 (A) overlay (cancel): first two boxes combine; lines in BOTH boxes disappear
r1a = {((0, 0), (2, 0)), ((0, 0), (0, 2)), ((0, 0), (2, 2))}
r1b = {((0, 0), (2, 2)), ((2, 0), (2, 2))}                    # diagonal shared -> vanishes
r2a = {((0, 2), (2, 2)), ((2, 0), (0, 2)), ((1, 0), (1, 2))}
r2b = {((2, 0), (0, 2)), ((0, 0), (2, 0))}                    # other diagonal shared
ans21 = r2a ^ r2b
g = [[lines(r1a), lines(r1b), lines(r1a ^ r1b)], [lines(r2a), lines(r2b), None]]
a = lines(ans21)
o = place(a, [lines(r2a | r2b), lines(ans21 - {((1, 0), (1, 2))}), lines(ans21 | {((0, 0), (0, 2))}), lines(r2a)], 'A')
check_unique(a, o, 'A')
register('m21', p_matrix(g, o), 'A')

# 22 (B) folding: fold right half over left, punch one hole, unfold
hole = (30, 34)
strip, qw = fold_strip([('full-v', None), ('left', hole)])
a = holes([hole, (100 - hole[0], hole[1])])
o = place(a, [holes([hole]), holes([hole, (hole[0], 100 - hole[1])]), holes([hole, (100 - hole[0], 100 - hole[1])]),
              holes([hole, (hole[0] + 16, hole[1])])], 'B')
check_unique(a, o, 'B')
register('m22', p_custom(strip, qw, o, qh=56), 'B')

# 23 (D) matrix: outer shape fixed per row; shading by column; the dot steps 90° clockwise
#        round the inside along each row, each row starting one step further on
SH23 = ['circle', 'square', 'hexagon']
F23 = ['white', 'light', 'mid']
DOT = [(50, 30), (70, 50), (50, 70), (30, 50)]   # top, right, bottom, left


def c23(r, c, pos=None):
    p = DOT[(r + c) % 4] if pos is None else DOT[pos]
    return [Item(SH23[r], r=36, fill=F23[c]), Item('dot', p[0], p[1], 6)]
g = [[c23(r, c) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert a == c23(2, 2, 0)
o = place(a, [c23(2, 2, 3), c23(2, 2, 1), [Item('square', r=36, fill='mid'), Item('dot', 50, 30, 6)],
              [Item('hexagon', r=36, fill='light'), Item('dot', 50, 30, 6)]], 'D')
check_unique(a, o, 'D')
register('m23', p_matrix(g, o), 'D')


# 24 (E) series: dark dot moves 1 place clockwise, white ring 2 places anticlockwise (8 border places)
def c24(d, w):
    (dx, dy), (wx, wy) = EDGE8[d % 8], EDGE8[w % 8]
    return [Item('square', 50, 50, 15, 'light'), Item('circle', wx, wy, 8, 'white'), Item('dot', dx, dy, 7)]
fr = [c24(k, 5 - 2 * k) for k in range(4)]
a = c24(4, 5)
o = place(a, [c24(4, 3), c24(3, 5), c24(4, 7), c24(5, 4)], 'E')
check_unique(a, o, 'E')
register('m24', p_series(fr, o), 'E')

# 25 (A) odd one out: four are the same figure turned; A is a mirror image
base25 = [Item('arrow', 44, 50, 26, 'white'), Item('dot', 76, 26, 7), Item('square', 76, 76, 8, 'dark')]
figs = [turn(base25, 180, mirror=True), turn(base25, 90), turn(base25, 0), turn(base25, 270), turn(base25, 180)]
rots = [turn(base25, k) for k in (0, 90, 180, 270)]
assert [any(same(f, q) for q in rots) for f in figs] == [False, True, True, True, True]
register('m25', p_odd(figs), 'A')


# 26 (B) analogy: outer and inner shapes swap; the inner shape keeps its shading and position
def oi(outer, inner, fill, y=30):
    return [Item(outer, 50, 54, 38, 'white'), Item(inner, 50, y + 6, 11, fill)]
a = oi('hexagon', 'triangle', 'hatch')
o = place(a, [oi('hexagon', 'triangle', 'white'), oi('triangle', 'hexagon', 'hatch'), oi('hexagon', 'hexagon', 'hatch'),
              oi('hexagon', 'triangle', 'hatch', y=60)], 'B')
check_unique(a, o, 'B')
register('m26', p_analogy(oi('circle', 'square', 'dark'), oi('square', 'circle', 'dark'), oi('triangle', 'hexagon', 'hatch'), o), 'B')

# 27 (E) matrix: shape by column; dots = number of sides minus the row number (0, 1, 2);
#        shading cycles along the diagonals
SH27 = ['triangle', 'square', 'pentagon']
NS = {'triangle': 3, 'square': 4, 'pentagon': 5, 'hexagon': 6}
F27 = ['white', 'light', 'mid']


def c27(shape, n, fill):
    return [Item(shape, 50, 52, 40, fill)] + dots(n, r=4, cy=58 if shape == 'triangle' else 52, gap=10)
g = [[c27(SH27[c], NS[SH27[c]] - r, F27[(r + c) % 3]) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert a == c27('pentagon', 3, 'light')
o = place(a, [c27('pentagon', 3, 'white'), c27('pentagon', 2, 'light'), c27('pentagon', 4, 'light'), c27('hexagon', 3, 'light')], 'E')
check_unique(a, o, 'E')
register('m27', p_matrix(g, o), 'E')

# 28 (B) series: the turns shrink: +180, +135, +90, +45 (0 -> 180 -> 315 -> 45 -> 90)
fr = [[Item('arrow', r=30, fill='light', rot=r)] for r in (0, 180, 315, 45)]
a = [Item('arrow', r=30, fill='light', rot=90)]
o = place(a, [[Item('arrow', r=30, fill='light', rot=0)], [Item('arrow', r=30, fill='light', rot=135)],
              [Item('arrow', r=30, fill='light', rot=270)], [Item('arrow', r=30, fill='light', rot=45)]], 'B')
check_unique(a, o, 'B')
register('m28', p_series(fr, o), 'B')

# 29 (E) cube: which symbol is opposite the dark star?
net29 = [(0, 0), (1, 0), (1, 1), (2, 1), (3, 1), (3, 2)]     # a valid net (checked below)
sym29 = ['star', 'circle', 'tri', 'cross', 'hex', 'dots']
faces = fold(net29)
assert faces
opp = {sym29[i]: sym29[[faces[q] for q in net29].index(opposite(faces[net29[i]]))] for i in range(6)}
assert opp['star'] == 'cross', opp
others = ['circle', 'tri', 'hex', 'dots']
a = [SYM['cross'](50, 50, 30)]
o = place(a, [[SYM[k](50, 50, 30)] for k in others], 'E')
check_unique(a, o, 'E')
nsvg = net_svg(net29, sym29, unit=23, x0=0, y0=0)
register('m29', p_custom(nsvg, 4 * 23, o, qh=3 * 23), 'E')

# 30 (C) matrix overlay (cancel) in all three rows
rows30 = [
    ({((0, 0), (2, 0)), ((0, 0), (0, 2)), ((1, 0), (1, 2))}, {((1, 0), (1, 2)), ((0, 2), (2, 2))}),
    ({((0, 0), (2, 2)), ((2, 0), (2, 2))}, {((0, 0), (2, 2)), ((0, 0), (2, 0)), ((0, 1), (2, 1))}),
    ({((0, 0), (0, 2)), ((2, 0), (0, 2)), ((0, 1), (2, 1))}, {((2, 0), (0, 2)), ((2, 0), (2, 2)), ((0, 2), (2, 2))}),
]
g = [[lines(p), lines(q), lines(p ^ q)] for p, q in rows30]
p, q = rows30[2]
ans30 = p ^ q
a = g[2][2]
g[2][2] = None
o = place(a, [lines(p | q), lines(ans30 - {((0, 1), (2, 1))}), lines(ans30 | {((0, 0), (2, 0))}), lines(p & q | {((0, 0), (0, 2))})], 'C')
check_unique(a, o, 'C')
register('m30', p_matrix(g, o), 'C')


# 31 (A) analogy, three changes at once: turns 90° clockwise, light -> dark, one more dot
def c31(kind, rot, fill, n, flip=False):
    return [Item(kind, 50, 38, 24, fill, rot, flip)] + dots(n, r=4.5, cy=84, gap=12, per_row=5)
a = c31('flag', 270, 'dark', 4)
o = place(a, [c31('flag', 270, 'dark', 3), c31('flag', 270, 'light', 4), c31('flag', 90, 'dark', 4),
              c31('flag', 270, 'dark', 4, flip=True)], 'A')
check_unique(a, o, 'A')
register('m31', p_analogy(c31('arrow', 0, 'light', 1), c31('arrow', 90, 'dark', 2), c31('flag', 180, 'light', 3), o), 'A')


# 32 (C) series: dark square clockwise, circle anticlockwise (corners); circle alternates white / hatch
def c32(sq, ci, f):
    (sx, sy), (cx, cy) = CORNER[sq], CORNER[ci]
    return [Item('square', sx, sy, 13, 'dark'), Item('circle', cx, cy, 12, f)]
cw = ['TL', 'TR', 'BR', 'BL']
fr = [c32(cw[k % 4], cw[(1 - k) % 4], ('white', 'hatch')[k % 2]) for k in range(4)]
a = c32('TL', 'TR', 'white')
o = place(a, [c32('TL', 'TR', 'hatch'), c32('TR', 'TL', 'white'), c32('TL', 'BL', 'white'), c32('BR', 'TR', 'white')], 'C')
check_unique(a, o, 'C')
register('m32', p_series(fr, o), 'C')

# 33 (D) odd one out: the straight sides and lines in each figure add up to 8, except D (9)
figs33 = [
    [Item('triangle', 30, 54, 18, 'white'), Item('pentagon', 70, 50, 18, 'light')],
    [Item('hexagon', 50, 50, 26, 'white'), Item('line', 50, 50, 34, rot=90), Item('line', 50, 50, 34, rot=0)],
    [Item('square', 32, 50, 16, 'light'), Item('diamond', 70, 50, 20, 'white')],
    [Item('pentagon', 30, 50, 18, 'white'), Item('square', 72, 50, 15, 'light')],
    [Item('triangle', 30, 40, 16, 'light'), Item('triangle', 70, 40, 16, 'white', rot=180),
     Item('line', 50, 76, 30, rot=90), Item('line', 50, 86, 30, rot=90)],
]
SIDES2 = {'triangle': 3, 'square': 4, 'diamond': 4, 'pentagon': 5, 'hexagon': 6, 'line': 1}
assert [sum(SIDES2[i.kind] for i in f) for f in figs33] == [8, 8, 8, 9, 8]
register('m33', p_odd(figs33), 'D')

# 34 (B) matrix, three rules: shape (Latin), turn 90° clockwise per column, shading (Latin)
SH34 = ['arrow', 'flag', 'triangle']
F34 = ['white', 'light', 'dark']
g = [[[Item(SH34[(r + c) % 3], r=28, fill=F34[(2 * r + c) % 3], rot=90 * c)] for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert a == [Item('flag', r=28, fill='white', rot=180)]
o = place(a, [[Item('flag', r=28, fill='light', rot=180)], [Item('flag', r=28, fill='white', rot=90)],
              [Item('triangle', r=28, fill='white', rot=180)], [Item('flag', r=28, fill='white', rot=180, flip=True)]], 'B')
check_unique(a, o, 'B')
register('m34', p_matrix(g, o), 'B')

# 35 (E) folding twice: top over bottom, then left over right; one hole -> four holes
hole = (70, 66)
strip, qw = fold_strip([('full-h', None), ('bottom-v', None), ('quarter', hole)])
a = holes([(x, y) for x in (hole[0], 100 - hole[0]) for y in (hole[1], 100 - hole[1])])
o = place(a, [holes([hole, (100 - hole[0], hole[1])]),
              holes([hole, (100 - hole[0], hole[1]), (hole[0], 100 - hole[1])]),
              holes([(x, y) for x in (hole[0], hole[0] - 16) for y in (hole[1], hole[1] - 16)]),
              holes([(x, y) for x in (hole[0], 100 - hole[0]) for y in (hole[1], hole[1] - 32 + 16)])], 'E')
check_unique(a, o, 'E')
register('m35', p_custom(strip, qw, o, qh=56), 'E')

# =================================================================== Extension sheet (fix-it bank): 8
# x1 (A) series: two rules at different speeds: shape every 3 (circle, square, triangle), shading every 2
SHX = ['circle', 'square', 'triangle']
fr = [[Item(SHX[i % 3], r=26, fill=('white', 'dark')[i % 2])] for i in range(5)]
a = [Item(SHX[5 % 3], r=26, fill=('white', 'dark')[5 % 2])]
o = place(a, [[Item('triangle', r=26, fill='white')], [Item('circle', r=26, fill='dark')],
              [Item('square', r=26, fill='dark')], [Item('triangle', r=26, fill='light')]], 'A')
check_unique(a, o, 'A')
register('x1', p_series(fr, o), 'A')

# x2 (C) matrix: dots in the third column = first column + second column; square shading by row
FX2 = ['white', 'light', 'mid']


def cx2(n, fill):
    return [Item('square', 50, 50, 40, fill)] + dots(n, r=4.5, gap=12)
rowsx2 = [(1, 2), (2, 2), (3, 1)]
g = [[cx2(p, FX2[r]), cx2(q, FX2[r]), cx2(p + q, FX2[r])] for r, (p, q) in enumerate(rowsx2)]
a = g[2][2]
g[2][2] = None
o = place(a, [cx2(4, 'light'), cx2(3, 'mid'), cx2(5, 'mid'), cx2(2, 'mid')], 'C')
check_unique(a, o, 'C')
register('x2', p_matrix(g, o), 'C')

# x3 (B) odd one out: in four figures the dot is inside the circle but outside the square; not in B
def cx3(dx, dy, sq=(38, 38)):
    return [Item('circle', 56, 58, 30, 'white'), Item('square', sq[0], sq[1], 20, 'light'), Item('dot', dx, dy, 6)]
figs = [cx3(70, 70), cx3(40, 40), cx3(76, 50), cx3(54, 82), cx3(64, 38)]
inside_c = [math.hypot(f[2].x - 56, f[2].y - 58) < 30 for f in figs]
inside_s = [abs(f[2].x - 38) < 20 * .78 and abs(f[2].y - 38) < 20 * .78 for f in figs]
assert [c and not s_ for c, s_ in zip(inside_c, inside_s)] == [True, False, True, True, True]
register('x3', p_odd(figs), 'B')

# x4 (E) analogy: the figure is reflected top to bottom
A4 = [Item('triangle', 50, 36, 22, 'dark'), Item('dot', 24, 78, 7)]
C4 = [Item('flag', 40, 42, 26, 'white'), Item('square', 76, 78, 9, 'hatch')]
a = flip_v(C4)
o = place(a, [turn(C4, 180), turn(C4, 0, mirror=True), C4, turn(C4, 90)], 'E')
check_unique(a, o, 'E')
register('x4', p_analogy(A4, flip_v(A4), C4, o), 'E')

# x5 (A) rotation: turned 180°
base = [Item('L', 46, 46, 28, 'mid'), Item('dot', 80, 20, 6)]
a = turn(base, 180)
o = place(a, [turn(base, 0, mirror=True), flip_v(base), turn(base, 90), turn(base, 270)], 'A')
check_unique(a, o, 'A')
register('x5', p_given(base, '⟳ 180°', o), 'A')

# x6 (C) series: one more side each step AND shading cycles every 2 (triangle..hexagon)
fr = [[Item(k, r=30, fill=f)] for k, f in (('triangle', 'light'), ('square', 'dark'), ('pentagon', 'light'))]
a = [Item('hexagon', r=30, fill='dark')]
o = place(a, [[Item('hexagon', r=30, fill='light')], [Item('pentagon', r=30, fill='dark')],
              [Item('octagon', r=30, fill='dark')], [Item('square', r=30, fill='dark')]], 'C')
check_unique(a, o, 'C')
register('x6', p_series(fr, o), 'C')

# x7 (D) folding: fold top over bottom, punch two holes, unfold
h1, h2 = (30, 70), (66, 78)
strip, qw = fold_strip([('full-h', None), ('bottom', None)])
# draw the holes on the second frame by hand
k = 56 / 100
xoff = 56 + 18
strip += ''.join(f'<circle cx="{xoff + x * k:.1f}" cy="{y * k:.1f}" r="{5.5 * k:.1f}" fill="#fff" stroke="{INK}" stroke-width="1.6"/>' for x, y in (h1, h2))
a = holes([h1, h2, (h1[0], 100 - h1[1]), (h2[0], 100 - h2[1])])
o = place(a, [holes([h1, h2]), holes([h1, h2, (100 - h1[0], h1[1]), (100 - h2[0], h2[1])]),
              holes([h1, h2, (100 - h1[0], 100 - h1[1]), (100 - h2[0], 100 - h2[1])]),
              holes([h1, h2, (h1[0], 100 - h1[1])])], 'D')
check_unique(a, o, 'D')
register('x7', p_custom(strip, qw, o, qh=56), 'D')

# x8 (B) cube: which symbol is opposite the dark star? (cross-shaped net, star not in the middle)
netx8 = [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (1, 3)]
symx8 = ['star', 'circle', 'arrow', 'tri', 'hex', 'diamond']
faces = fold(netx8)
assert faces
fl = [faces[q] for q in netx8]
oppx8 = symx8[fl.index(opposite(fl[0]))]
assert oppx8 == 'hex', oppx8
a = [SYM['hex'](50, 50, 30)]
o = place(a, [[SYM[k](50, 50, 30)] for k in ('circle', 'arrow', 'tri', 'diamond')], 'B')
check_unique(a, o, 'B')
register('x8', p_custom(net_svg(netx8, symx8, unit=18), 3 * 18, o, qh=4 * 18), 'B')

# =================================================================== Home set: 6
# h1 (E) series: star steps one place clockwise round the 8 border places; shading cycles dark, white, hatch
def ch1(p, f):
    x, y = EDGE8[p % 8]
    return [Item('star', x, y, 13, f)]
FH = ['dark', 'white', 'mid']
fr = [ch1(k, FH[k % 3]) for k in range(4)]
a = ch1(4, FH[4 % 3])
o = place(a, [ch1(4, 'dark'), ch1(5, 'white'), ch1(3, 'white'), ch1(0, 'white')], 'E')
check_unique(a, o, 'E')
register('h1', p_series(fr, o), 'E')

# h2 (A) matrix: in each row the third box = the first box turned 180°; middle box = first turned 90°
base_rows = [[Item('flag', r=26, fill='white')], [Item('arrow', r=26, fill='light', rot=45)], [Item('L', r=26, fill='dark')]]
g = [[b, turn(b, 90), turn(b, 180)] for b in base_rows]
a = g[2][2]
g[2][2] = None
o = place(a, [turn(base_rows[2], 270), turn(base_rows[2], 0, mirror=True), base_rows[2], flip_v(base_rows[2])], 'A')
check_unique(a, o, 'A')
register('h2', p_matrix(g, o), 'A')

# h3 (D) analogy: number of sides doubles; shading moves from outside to inside? keep simple: sides double, light -> dark
a = [Item('octagon', r=30, fill='dark')]
o = place(a, [[Item('hexagon', r=30, fill='dark')], [Item('octagon', r=30, fill='light')],
              [Item('star', r=30, fill='dark')], [Item('square', r=30, fill='dark')]], 'D')
check_unique(a, o, 'D')
register('h3', p_analogy([Item('triangle', r=30, fill='light')], [Item('hexagon', r=30, fill='dark')],
                         [Item('square', r=30, fill='light')], o), 'D')

# h4 (C) odd one out: each figure has exactly two dark parts, except C (three)
figs = [
    [Item('circle', 30, 30, 12, 'dark'), Item('circle', 70, 30, 12, 'white'), Item('circle', 30, 70, 12, 'white'), Item('circle', 70, 70, 12, 'dark')],
    [Item('square', 30, 50, 14, 'dark'), Item('triangle', 70, 50, 16, 'dark'), Item('circle', 50, 20, 9, 'white')],
    [Item('triangle', 30, 34, 14, 'dark'), Item('triangle', 70, 34, 14, 'dark'), Item('square', 50, 72, 13, 'dark')],
    [Item('hexagon', 50, 50, 34, 'white'), Item('dot', 38, 50, 7), Item('dot', 62, 50, 7)],
    [Item('diamond', 30, 50, 16, 'white'), Item('diamond', 70, 50, 16, 'dark'), Item('circle', 50, 50, 8, 'dark')],
]
nd = [sum(1 for i in f if i.fill == 'dark' or i.kind == 'dot') for f in figs]
assert nd == [2, 2, 3, 2, 2], nd
register('h4', p_odd(figs), 'C')

# h5 (A) overlay (cancel): lines in both disappear
r1a = {((0, 0), (2, 0)), ((0, 0), (2, 2)), ((0, 2), (2, 2))}
r1b = {((0, 0), (2, 2)), ((2, 0), (2, 2))}
r2a = {((0, 0), (0, 2)), ((0, 1), (2, 1)), ((2, 0), (0, 2))}
r2b = {((0, 1), (2, 1)), ((0, 0), (2, 0)), ((2, 0), (2, 2))}
ans = r2a ^ r2b
g = [[lines(r1a), lines(r1b), lines(r1a ^ r1b)], [lines(r2a), lines(r2b), None]]
a = lines(ans)
o = place(a, [lines(r2a | r2b), lines(ans - {((0, 0), (0, 2))}), lines(r2b), lines(ans | {((0, 2), (2, 2))})], 'A')
check_unique(a, o, 'A')
register('h5', p_matrix(g, o), 'A')

# h6 (B) which net does NOT fold into a cube? (four real nets, one impostor)
netsh6 = [
    [(1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2)],      # cross-type: net
    [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (4, 1)],      # 4-2 staircase: NOT a net (checked below)
    [(0, 0), (0, 1), (1, 1), (2, 1), (3, 1), (2, 2)],      # net
    [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2)],      # staircase: net
    [(0, 1), (1, 1), (2, 1), (3, 1), (0, 0), (3, 2)],      # 1-4-1: net
]
valid = [fold(n) is not None for n in netsh6]
assert valid == [True, False, True, True, True], valid
register('h6', p_odd([net_items(n, unit=18) for n in netsh6], s=60), 'B')

# =================================================================== save rows
order = [f'm{i:02d}' for i in range(1, 36)]
for i in range(0, 35, 2):
    names = order[i:i + 2]
    save_row(f'ar-{i + 1:02d}' + (f'-{i + 2:02d}' if len(names) == 2 else '') + '.svg', names, [str(i + 1 + j) for j in range(len(names))])
for i in range(0, 8, 2):
    save_row(f'ar-x{i + 1}-x{i + 2}.svg', [f'x{i + 1}', f'x{i + 2}'], [f'X{i + 19}', f'X{i + 20}'])
for i in range(0, 6, 2):
    save_row(f'ar-h{i + 1}-h{i + 2}.svg', [f'h{i + 1}', f'h{i + 2}'], [f'{i + 1}', f'{i + 2}'])

mock = ''.join(ANSWERS[n] for n in order)
print('mock 1-35:', mock)
print('bank X19-X26:', ''.join(ANSWERS[f'x{i}'] for i in range(1, 9)))
print('home 1-6:', ''.join(ANSWERS[f'h{i}'] for i in range(1, 7)))
assert mock == 'ABDAEDCBDEACDECDBCACABDEABEBECACDBE'
