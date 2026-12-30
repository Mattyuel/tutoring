"""Session 11 (Mock B, a second full original mock ASET) abstract-reasoning diagrams. Run from the
repo root:
    python3 worksheets/gate/session-11/diagrams/make.py

35 mock puzzles (series, matrices, odd one out, analogies, rotation/reflection, overlays, nets,
cube faces, paper folding) + 6 for the Extension Sheet (last-week fix-it bank) + 4 for the home set.
All are new (none is a copy of a Session 9 puzzle). The layout helpers are copied from Session 9's
make.py so that the two mocks look alike; puzzles are drawn small and two to a row.

Every puzzle checks its intended answer in code:
  * series / matrix / analogy / rotation / overlay / folding / cube faces: check_unique (exactly
    one option looks like the answer, and no two options look alike);
  * odd one out: the rule is tested on every figure and only the intended one breaks it;
  * nets: a rolling-cube simulation (verified to find exactly 11 cube nets among the 35 hexominoes).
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




def sides_of(it):
    return {'triangle': 3, 'square': 4, 'diamond': 4, 'pentagon': 5, 'hexagon': 6, 'octagon': 8,
            'line': 1, 'rect': 4, 'trapezium': 4, 'kite': 4}[it.kind]


# =================================================================== THE MOCK: 35 puzzles
# 1 (B) series: the arrow turns 45° anticlockwise each step: 0, 315, 270, 225 -> 180
fr = [[Item('arrow', r=30, fill='light', rot=r)] for r in (0, 315, 270, 225)]
a = [Item('arrow', r=30, fill='light', rot=180)]
o = place(a, [[Item('arrow', r=30, fill='light', rot=r)] for r in (135, 0, 90, 225)], 'B')
check_unique(a, o, 'B')
register('m01', p_series(fr, o), 'B')


# 2 (A) series: four circles in a row; the dark one moves one place right each step and wraps round
def c02(k):
    return [Item('circle', 17 + 22 * i, 50, 9, 'dark' if i == k % 4 else 'white') for i in range(4)]
fr = [c02(k) for k in range(4)]
a = c02(4)
o = place(a, [c02(3), c02(1), c02(2), [Item('circle', 17 + 22 * i, 50, 9, 'dark') for i in range(4)]], 'A')
check_unique(a, o, 'A')
register('m02', p_series(fr, o), 'A')

# 3 (C) odd one out: every figure has four marks, except C (five)
figs = [
    [Item('square', 30, 30, 10, 'white'), Item('square', 70, 30, 10, 'white'), Item('circle', 30, 70, 10, 'dark'), Item('circle', 70, 70, 10, 'white')],
    [Item('triangle', 50, 26, 12, 'dark'), Item('dot', 25, 60, 6), Item('dot', 50, 74, 6), Item('dot', 75, 60, 6)],
    [Item('circle', 30, 30, 9, 'white'), Item('circle', 70, 30, 9, 'white'), Item('circle', 50, 50, 9, 'dark'), Item('circle', 30, 70, 9, 'white'), Item('circle', 70, 70, 9, 'white')],
    [Item('line', 50, 25, 26, rot=90), Item('line', 50, 42, 26, rot=90), Item('line', 50, 59, 26, rot=90), Item('dot', 50, 78, 7)],
    [Item('diamond', 28, 50, 13, 'light'), Item('diamond', 50, 50, 13, 'white'), Item('diamond', 72, 50, 13, 'light'), Item('dot', 50, 22, 6)],
]
assert [len(f) != 4 for f in figs] == [False, False, True, False, False]
register('m03', p_odd(figs), 'C')


# 4 (C) analogy: a shape becomes that many dots (square -> 4 dots); triangle -> 3 dots
a = dots(3, r=6, gap=18)
o = place(a, [dots(4, r=6, gap=18), dots(2, r=6, gap=18), [Item('triangle', r=30, fill='white')] + dots(3, r=4, cy=58, gap=11), dots(6, r=6, gap=18)], 'C')
check_unique(a, o, 'C')
register('m04', p_analogy([Item('square', r=30, fill='white')], dots(4, r=6, gap=18), [Item('triangle', r=30, fill='white')], o), 'C')


# 5 (B) matrix: shape fixed in each row; the number of copies is 1, 2, 3 along each row
def copies(kind, n, fill='white', r=11):
    xs = {1: [50], 2: [32, 68], 3: [22, 50, 78]}[n]
    return [Item(kind, x, 50, r, fill) for x in xs]
SH5 = ['circle', 'triangle', 'hexagon']
g = [[copies(SH5[r], c + 1) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
o = place(a, [copies('hexagon', 2), copies('triangle', 3), copies('hexagon', 3, 'dark'),
              [Item('hexagon', x, y, 10, 'white') for x in (30, 70) for y in (30, 70)]], 'B')
check_unique(a, o, 'B')
register('m05', p_matrix(g, o), 'B')


# 6 (E) series: the big square alternates dark / white; the dot moves anticlockwise round the corners
ACW = ['TL', 'BL', 'BR', 'TR']


def c06(k, fill=None, corner=None):
    x, y = CORNER[corner or ACW[k % 4]]
    return [Item('square', 50, 50, 18, fill or ('dark', 'white')[k % 2]), Item('dot', x + (-8 if x < 50 else 8), y + (-8 if y < 50 else 8), 7)]
fr = [c06(k) for k in range(4)]
a = c06(4)
o = place(a, [c06(4, 'white'), c06(4, corner='TR'), c06(4, corner='BL'), c06(4, 'white', 'BL')], 'E')
check_unique(a, o, 'E')
register('m06', p_series(fr, o), 'E')

# 7 (B) reflection in the dashed (vertical) mirror line
base7 = [Item('flag', 38, 50, 28, 'light'), Item('circle', 78, 22, 8, 'white'), Item('dot', 76, 78, 7)]
a = turn(base7, 0, mirror=True)
o = place(a, [turn(base7, 180), turn(base7, 0, mirror=True)[:1] + [Item('circle', 22, 78, 8, 'white'), Item('dot', 24, 22, 7)],
              flip_v(base7), turn(base7, 90)], 'B')
check_unique(a, o, 'B')
register('m07', p_given(base7, '', o, mirror_line=True), 'B')


# 8 (E) matrix: the arrows point the same way in each row (up, right, down); 1, 2, 3 arrows along each row
def arrows(n, rot, fill='dark'):
    xs = {1: [50], 2: [34, 66], 3: [22, 50, 78]}[n]
    return [Item('arrow', x, 50, 10, fill, rot=rot) for x in xs]
g = [[arrows(c + 1, 90 * r) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
o = place(a, [arrows(2, 180), arrows(3, 0), arrows(3, 90), arrows(3, 180, 'white')], 'E')
check_unique(a, o, 'E')
register('m08', p_matrix(g, o), 'E')


# 9 (D) series: the circle inside grows small, medium, large, then starts again; the square alternates light / white
SZ9 = [8, 15, 22]


def c09(k, size=None, fill=None):
    return [Item('square', 50, 50, 40, fill or ('light', 'white')[k % 2]), Item('circle', 50, 50, size or SZ9[k % 3], 'dark')]
fr = [c09(k) for k in range(4)]
a = c09(4)
o = place(a, [c09(4, size=8), c09(4, fill='white'), c09(4, size=22), c09(4, size=8, fill='white')], 'D')
check_unique(a, o, 'D')
register('m09', p_series(fr, o), 'D')

# 10 (C) odd one out: four are the same figure turned; C is a mirror image
base10 = [Item('trapezium', 44, 56, 26, 'mid'), Item('dot', 80, 20, 7)]
figs = [turn(base10, 90), turn(base10, 180), turn(base10, 0, mirror=True), turn(base10, 0), turn(base10, 270)]
rots = [turn(base10, k) for k in (0, 90, 180, 270)]
assert [any(same(f, q) for q in rots) for f in figs] == [True, True, False, True, True]
register('m10', p_odd(figs), 'C')

# 11 (E) analogy: the figure is reflected top to bottom
A11 = [Item('arrow', 36, 44, 22, 'white'), Item('square', 76, 24, 9, 'dark')]
C11 = [Item('L', 42, 44, 24, 'light'), Item('dot', 78, 22, 7), Item('triangle', 76, 74, 10, 'white')]
a = flip_v(C11)
o = place(a, [turn(C11, 180), turn(C11, 0, mirror=True), C11, turn(C11, 90)], 'E')
check_unique(a, o, 'E')
register('m11', p_analogy(A11, flip_v(A11), C11, o), 'E')

# 12 (A) overlay (keep): box 1 + box 2 = box 3; a line in both boxes stays
r1a = {((0, 0), (0, 2)), ((0, 0), (2, 2))}
r1b = {((0, 0), (2, 2)), ((0, 2), (2, 2))}          # shares the diagonal: it stays (keep, not cancel)
r2a = {((1, 0), (1, 2)), ((0, 0), (2, 0))}
r2b = {((0, 0), (2, 0)), ((0, 1), (2, 1)), ((2, 0), (0, 2))}
ans12 = r2a | r2b
g = [[lines(r1a), lines(r1b), lines(r1a | r1b)], [lines(r2a), lines(r2b), None]]
a = lines(ans12)
o = place(a, [lines(r2a ^ r2b), lines(r2b), lines(ans12 | {((2, 0), (2, 2))}), lines(ans12 - {((0, 1), (2, 1))})], 'A')
check_unique(a, o, 'A')
register('m12', p_matrix(g, o), 'A')

# 13 (C) matrix: every row and column has diamond, pentagon, circle and white, hatched, dark once
SH13 = ['diamond', 'pentagon', 'circle']
F13 = ['white', 'hatch', 'dark']
g = [[[Item(SH13[(r + c) % 3], r=26, fill=F13[(2 * r + c) % 3])] for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert a == [Item('pentagon', r=26, fill='white')]
o = place(a, [[Item('pentagon', r=26, fill='dark')], [Item('diamond', r=26, fill='white')],
              [Item('pentagon', r=26, fill='hatch')], [Item('circle', r=26, fill='white')]], 'C')
check_unique(a, o, 'C')
register('m13', p_matrix(g, o), 'C')


# 14 (B) series: on the 8 border places the dark dot moves 1 place clockwise; the white square moves 3 places clockwise
def c14(d, w):
    (dx, dy), (wx, wy) = EDGE8[d % 8], EDGE8[w % 8]
    return [Item('square', wx, wy, 9, 'white'), Item('dot', dx, dy, 7)]
fr = [c14(k, 5 + 3 * k) for k in range(4)]
assert all(k % 8 != (5 + 3 * k) % 8 for k in range(5))   # never on the same place
a = c14(4, 17)
o = place(a, [c14(4, 16), c14(5, 17), c14(3, 17), c14(1, 4)], 'B')
check_unique(a, o, 'B')
register('m14', p_series(fr, o), 'B')

# 15 (B) rotation: the figure turned 90° anticlockwise
base15 = [Item('arrow', 40, 54, 26, 'white'), Item('square', 78, 22, 8, 'dark')]
a = turn(base15, 270)
o = place(a, [turn(base15, 90), turn(base15, 180), turn(base15, 270, mirror=True), turn(base15, 90, mirror=True)], 'B')
check_unique(a, o, 'B')
register('m15', p_given(base15, '⟲ 90° anticlockwise', o), 'B')

# 16 (A) which net folds to make a cube?
nets16 = [
    [(0, 0), (1, 0), (1, 1), (2, 1), (3, 1), (2, 2)],          # 2-3-1: a real net
    [(0, 0), (1, 0), (2, 0), (3, 0), (1, 1), (2, 1)],          # 4 + 2 underneath: contains a 2 x 2 block
    [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (1, 2)],          # faces collide
    [(1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1)],          # five in a row
    [(0, 0), (1, 0), (2, 0), (2, 1), (3, 1), (3, 2)],          # 3-2-1 staircase variant: check below
]
valid = [fold(n) is not None for n in nets16]
assert valid == [True, False, False, False, False], valid
register('m16', p_odd([net_items(n, unit=17) for n in nets16], s=60), 'A')


# 17 (E) odd one out: the number of dots equals the number of sides, except E
def sd(shape, n, r=34):
    cy = 58 if shape == 'triangle' else 50
    return [Item(shape, 50, 50, r, 'white')] + dots(n, r=4, cy=cy, gap=11)
spec17 = [('pentagon', 5), ('triangle', 3), ('hexagon', 6), ('square', 4), ('diamond', 3)]
SIDES = {'triangle': 3, 'square': 4, 'diamond': 4, 'pentagon': 5, 'hexagon': 6}
assert [SIDES[s_] != n for s_, n in spec17] == [False, False, False, False, True]
register('m17', p_odd([sd(s_, n) for s_, n in spec17]), 'E')

# 18 (C) matrix: dots = row number x column number (1 2 3 / 2 4 6 / 3 6 ?)
g = [[dots((r + 1) * (c + 1), r=4.5, gap=12) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
o = place(a, [dots(n, r=4.5, gap=12) for n in (6, 8)] + [dots(n, r=4.5, gap=12) for n in (12, 7)], 'C')
check_unique(a, o, 'C')
register('m18', p_matrix(g, o), 'C')


# 19 (C) analogy: the outer and inner shapes swap shadings; nothing else changes
def io(outer, inner, fo, fi):
    return [Item(outer, 50, 50, 38, fo), Item(inner, 50, 50, 15, fi)]
a = io('pentagon', 'circle', 'dark', 'white')
o = place(a, [io('pentagon', 'circle', 'white', 'dark'), io('circle', 'pentagon', 'dark', 'white'),
              io('pentagon', 'circle', 'dark', 'dark'), io('pentagon', 'circle', 'hatch', 'white')], 'C')
check_unique(a, o, 'C')
register('m19', p_analogy(io('square', 'triangle', 'white', 'dark'), io('square', 'triangle', 'dark', 'white'),
                          io('pentagon', 'circle', 'white', 'dark'), o), 'C')

# 20 (E) series: the turns grow by 45° each time: +45, +90, +135, then +180 (0 -> 45 -> 135 -> 270 -> 90)
fr = [[Item('arrow', r=30, fill='dark', rot=r)] for r in (0, 45, 135, 270)]
a = [Item('arrow', r=30, fill='dark', rot=90)]
o = place(a, [[Item('arrow', r=30, fill='dark', rot=r)] for r in (315, 0, 270, 45)], 'E')
check_unique(a, o, 'E')
register('m20', p_series(fr, o), 'E')

# 21 (A) overlay (cancel): box 1 + box 2 = box 3, but lines that are in BOTH boxes disappear
r1a = {((0, 0), (2, 0)), ((0, 2), (2, 2)), ((1, 0), (1, 2))}
r1b = {((1, 0), (1, 2)), ((0, 0), (0, 2))}                    # middle upright shared -> vanishes
r2a = {((0, 0), (2, 2)), ((2, 0), (2, 2)), ((0, 1), (2, 1))}
r2b = {((0, 1), (2, 1)), ((2, 0), (0, 2)), ((0, 0), (2, 0))}  # middle bar shared
ans21 = r2a ^ r2b
g = [[lines(r1a), lines(r1b), lines(r1a ^ r1b)], [lines(r2a), lines(r2b), None]]
a = lines(ans21)
o = place(a, [lines(r2a | r2b), lines(ans21 - {((2, 0), (2, 2))}), lines(r2a), lines(ans21 | {((0, 2), (2, 2))})], 'A')
check_unique(a, o, 'A')
register('m21', p_matrix(g, o), 'A')

# 22 (B) folding: fold the top half down over the bottom, punch one hole, unfold
hole = (66, 70)
strip, qw = fold_strip([('full-h', None), ('bottom', hole)])
a = holes([hole, (hole[0], 100 - hole[1])])
o = place(a, [holes([hole]), holes([hole, (100 - hole[0], hole[1])]), holes([hole, (100 - hole[0], 100 - hole[1])]),
              holes([hole, (hole[0], hole[1] - 16)])], 'B')
check_unique(a, o, 'B')
register('m22', p_custom(strip, qw, o, qh=56), 'B')

# 23 (A) matrix: shape by column, shading by row, and the dot steps 90° clockwise along each row
SH23 = ['square', 'hexagon', 'circle']
F23 = ['white', 'light', 'mid']
DOT = [(50, 30), (70, 50), (50, 70), (30, 50)]   # top, right, bottom, left


def c23(r, c, pos=None, shape=None, fill=None):
    p = DOT[(2 * r + c) % 4] if pos is None else DOT[pos]
    return [Item(shape or SH23[c], r=36, fill=fill or F23[r]), Item('dot', p[0], p[1], 6)]
g = [[c23(r, c) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert a == c23(2, 2, 2)
o = place(a, [c23(2, 2, 0), c23(2, 2, shape='hexagon'), c23(2, 2, fill='light'), c23(2, 2, 3)], 'A')
check_unique(a, o, 'A')
register('m23', p_matrix(g, o), 'A')


# 24 (D) series: dark dot moves 2 places clockwise, white square 1 place anticlockwise (8 border places)
def c24(d, w):
    (dx, dy), (wx, wy) = EDGE8[d % 8], EDGE8[w % 8]
    return [Item('circle', 50, 50, 14, 'light'), Item('square', wx, wy, 8, 'white'), Item('dot', dx, dy, 7)]
fr = [c24(2 * k, 7 - k) for k in range(4)]
assert all((2 * k) % 8 != (7 - k) % 8 for k in range(5))
a = c24(8, 3)
o = place(a, [c24(8, 5), c24(7, 3), c24(3, 8), c24(6, 3)], 'D')
check_unique(a, o, 'D')
register('m24', p_series(fr, o), 'D')

# 25 (D) odd one out: the straight sides and lines in each figure add up to 7, except D (8)
figs25 = [
    [Item('triangle', 30, 54, 18, 'white'), Item('square', 70, 50, 15, 'light')],
    [Item('pentagon', 50, 44, 24, 'white'), Item('line', 30, 84, 14, rot=90), Item('line', 70, 84, 14, rot=90)],
    [Item('hexagon', 50, 50, 28, 'light'), Item('line', 50, 50, 22, rot=0)],
    [Item('square', 30, 50, 15, 'white'), Item('diamond', 70, 50, 19, 'light')],
    [Item('triangle', 30, 40, 16, 'light'), Item('line', 70, 30, 16, rot=90), Item('line', 70, 50, 16, rot=90),
     Item('line', 70, 70, 16, rot=90), Item('line', 30, 80, 16, rot=90)],
]
assert [sum(sides_of(i) for i in f) for f in figs25] == [7, 7, 7, 8, 7]
register('m25', p_odd(figs25), 'D')


# 26 (B) analogy: the number of dots doubles and the shape turns 90° clockwise
def c26(kind, rot, n):
    return [Item(kind, 50, 36, 22, 'light', rot)] + dots(n, r=4.5, cy=82, gap=11, per_row=6)
a = c26('flag', 90, 6)
o = place(a, [c26('flag', 90, 4), c26('flag', 270, 6), c26('flag', 0, 6), c26('flag', 90, 5)], 'B')
check_unique(a, o, 'B')
register('m26', p_analogy(c26('arrow', 0, 1), c26('arrow', 90, 2), c26('flag', 0, 3), o), 'B')


# 27 (C) matrix: box 3 takes its SHAPE from box 1 and its SHADING from box 2
def sh(kind, fill):
    return [Item(kind, r=27, fill=fill)]
rows27 = [(('triangle', 'white'), ('circle', 'dark')), (('square', 'cross'), ('hexagon', 'white')), (('kite', 'light'), ('pentagon', 'hatch'))]
g = [[sh(*p), sh(*q), sh(p[0], q[1])] for p, q in rows27]
a = g[2][2]
g[2][2] = None
o = place(a, [sh('kite', 'light'), sh('pentagon', 'light'), sh('pentagon', 'hatch'), sh('kite', 'dark')], 'C')
check_unique(a, o, 'C')
register('m27', p_matrix(g, o), 'C')

# 28 (E) series: shape cycles every 3 (square, triangle, circle), shading every 2 (light, dark): 5 frames
SHX = ['square', 'triangle', 'circle']
fr = [[Item(SHX[i % 3], r=26, fill=('light', 'dark')[i % 2])] for i in range(5)]
a = [Item(SHX[5 % 3], r=26, fill=('light', 'dark')[5 % 2])]
assert a == [Item('circle', r=26, fill='dark')]
o = place(a, [[Item('circle', r=26, fill='light')], [Item('square', r=26, fill='dark')],
              [Item('triangle', r=26, fill='light')], [Item('circle', r=26, fill='white')]], 'E')
check_unique(a, o, 'E')
register('m28', p_series(fr, o, s=36), 'E')

# 29 (A) cube: which symbol is opposite the dark star?
net29 = [(0, 1), (1, 1), (2, 1), (2, 0), (3, 0), (4, 0)]     # 3-3 staircase: a real net
sym29 = ['circle', 'star', 'arrow', 'tri', 'dots', 'diamond']
faces = fold(net29)
assert faces
fl = [faces[q] for q in net29]
opp29 = sym29[fl.index(opposite(fl[sym29.index('star')]))]
assert opp29 == 'dots', opp29
a = [SYM['dots'](50, 50, 30)]
o = place(a, [[SYM[k](50, 50, 30)] for k in ('circle', 'arrow', 'tri', 'diamond')], 'A')
check_unique(a, o, 'A')
register('m29', p_custom(net_svg(net29, sym29, unit=21), 5 * 21, o, qh=2 * 21), 'A')

# 30 (A) matrix: the dots in each row add up to 9
rows30 = [(2, 3, 4), (4, 1, 4), (3, 5, 1)]
assert all(sum(r) == 9 for r in rows30)
g = [[dots(n, r=5, gap=13) for n in row] for row in rows30]
a = g[2][2]
g[2][2] = None
o = place(a, [dots(n, r=5, gap=13) for n in (2, 3, 4, 5)], 'A')
check_unique(a, o, 'A')
register('m30', p_matrix(g, o), 'A')


# 31 (D) analogy, three changes at once: turns 180°, white -> hatched, the dot moves from left to right
def c31(kind, rot, fill, side, flip=False):
    return [Item(kind, 50, 42, 24, fill, rot, flip), Item('dot', 18 if side == 'L' else 82, 84, 6)]
a = c31('L', 180, 'hatch', 'R')
o = place(a, [c31('L', 180, 'hatch', 'L'), c31('L', 180, 'white', 'R'), c31('L', 0, 'hatch', 'R', flip=True), c31('L', 90, 'hatch', 'R')], 'D')
check_unique(a, o, 'D')
register('m31', p_analogy(c31('triangle', 0, 'white', 'L'), c31('triangle', 180, 'hatch', 'R'), c31('L', 0, 'white', 'L'), o), 'D')


# 32 (D) series: the triangle moves one corner clockwise each step and gains one dot each step
def c32(corner, n, rot=0):
    x, y = CORNER[corner]
    return [Item('triangle', x, y, 15, 'mid', rot)] + dots(n, r=4, gap=10)
cw = ['TL', 'TR', 'BR', 'BL']
fr = [c32(cw[k], k) for k in range(4)]
a = c32('TL', 4)
o = place(a, [c32('TL', 3), c32('TR', 4), c32('BL', 4), c32('TL', 4, 180)], 'D')
check_unique(a, o, 'D')
register('m32', p_series(fr, o), 'D')

# 33 (E) odd one out: the dark shape has MORE sides than the white shape, except in E
figs33 = [
    [Item('hexagon', 32, 50, 17, 'dark'), Item('square', 72, 50, 14, 'white')],
    [Item('triangle', 30, 54, 17, 'white'), Item('pentagon', 70, 50, 17, 'dark')],
    [Item('pentagon', 32, 50, 17, 'dark'), Item('triangle', 70, 54, 17, 'white')],
    [Item('square', 30, 50, 14, 'white'), Item('octagon', 70, 50, 18, 'dark')],
    [Item('square', 30, 50, 14, 'dark'), Item('hexagon', 70, 50, 17, 'white')],
]
rule = [sides_of([i for i in f if i.fill == 'dark'][0]) > sides_of([i for i in f if i.fill == 'white'][0]) for f in figs33]
assert rule == [True, True, True, True, False]
register('m33', p_odd(figs33), 'E')

# 34 (D) matrix, three rules: shape (each once per row and column), 90° clockwise per column, shading (each once)
SH34 = ['kite', 'chevron', 'trapezium']
F34 = ['white', 'light', 'dark']
g = [[[Item(SH34[(r + c) % 3], r=28, fill=F34[(2 * r + c) % 3], rot=90 * c)] for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
assert a == [Item('chevron', r=28, fill='white', rot=180)]
o = place(a, [[Item('chevron', r=28, fill='dark', rot=180)], [Item('chevron', r=28, fill='white', rot=90)],
              [Item('trapezium', r=28, fill='white', rot=180)], [Item('kite', r=28, fill='white', rot=180)]], 'D')
check_unique(a, o, 'D')
register('m34', p_matrix(g, o), 'D')

# 35 (D) folding twice: right half over left, then the top down over the bottom; one hole -> four holes
def fold_step_b(kind, s, x, y, hole=None):
    """Extra frames for this session: 'left-h' (left half, horizontal fold, top over bottom) and
    'quarter-bl' (bottom-left quarter). Other kinds go to Session 9's fold_step_svg."""
    if kind not in ('left-h', 'quarter-bl'):
        return fold_step_svg(kind, s, x, y, hole)
    k = s / 100
    X = lambda v: x + v * k
    Y = lambda v: y + v * k
    out = [f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="#fff" stroke="{INK}" stroke-width="1.4" rx="3"/>']
    paper = f'fill="#e6e6e6" stroke="{INK}" stroke-width="1.6"'
    if kind == 'left-h':
        out.append(f'<rect x="{X(10)}" y="{Y(10)}" width="{40 * k}" height="{80 * k}" {paper}/>')
        out.append(f'<line x1="{X(4)}" y1="{Y(50)}" x2="{X(56)}" y2="{Y(50)}" stroke="{INK}" stroke-width="1.6" stroke-dasharray="4 3"/>')
        out.append(f'<path d="M{X(38)},{Y(26)} Q{X(64)},{Y(50)} {X(38)},{Y(74)}" fill="none" stroke="{INK}" stroke-width="1.6"/>'
                   f'<path d="M{X(38)},{Y(74)} l{9 * k},{1 * k} M{X(38)},{Y(74)} l{4 * k},{-8 * k}" stroke="{INK}" stroke-width="1.6"/>')
    else:
        out.append(f'<rect x="{X(10)}" y="{Y(50)}" width="{40 * k}" height="{40 * k}" {paper}/>')
    if hole:
        out.append(f'<circle cx="{X(hole[0])}" cy="{Y(hole[1])}" r="{5.5 * k}" fill="#fff" stroke="{INK}" stroke-width="1.6"/>')
    return '\n'.join(out)


def fold_strip_b(steps, s=56):
    out, x = [], 0
    for i, (kind, hole) in enumerate(steps):
        out.append(fold_step_b(kind, s, x, 0, hole))
        x += s
        if i < len(steps) - 1:
            out.append(f'<text x="{x + 9}" y="{s / 2 + 6}" text-anchor="middle" font-size="16" fill="{INK}">→</text>')
            x += 18
    return '\n'.join(out), x


hole = (30, 66)
strip, qw = fold_strip_b([('full-v', None), ('left-h', None), ('quarter-bl', hole)])
a = holes([(x, y) for x in (hole[0], 100 - hole[0]) for y in (hole[1], 100 - hole[1])])
o = place(a, [holes([hole, (hole[0], 100 - hole[1])]),
              holes([hole, (100 - hole[0], hole[1]), (hole[0], 100 - hole[1])]),
              holes([(x, y) for x in (hole[0], hole[0] + 16) for y in (hole[1], hole[1] + 16)]),
              holes([(x, y) for x in (hole[0], 100 - hole[0]) for y in (hole[1], hole[1] - 16)])], 'D')
check_unique(a, o, 'D')
register('m35', p_custom(strip, qw, o, qh=56), 'D')

# =================================================================== Extension sheet (fix-it bank): 6
# x1 (C) [1R] series with two rules: one more dot each step AND the hexagon alternates white / light
def cx1(n, fill):
    return [Item('hexagon', r=36, fill=fill)] + dots(n, r=4.5, gap=11)
fr = [cx1(k + 1, ('white', 'light')[k % 2]) for k in range(4)]
a = cx1(5, 'white')
o = place(a, [cx1(5, 'light'), cx1(4, 'white'), cx1(6, 'white'), cx1(4, 'light')], 'C')
check_unique(a, o, 'C')
register('x1', p_series(fr, o), 'C')

# x2 (A) [MIR] rotation: the figure turned 180° (not reflected)
base = [Item('flag', 44, 48, 26, 'dark'), Item('circle', 80, 80, 8, 'white')]
a = turn(base, 180)
o = place(a, [turn(base, 0, mirror=True), flip_v(base), turn(base, 90), turn(base, 270)], 'A')
check_unique(a, o, 'A')
register('x2', p_given(base, '⟳ 180°', o), 'A')

# x3 (E) [1R] overlay: keep or cancel? Check row 1 first (here a shared line DISAPPEARS)
r1a = {((0, 0), (2, 0)), ((2, 0), (0, 2))}
r1b = {((2, 0), (0, 2)), ((0, 2), (2, 2))}
r2a = {((0, 0), (0, 2)), ((0, 1), (2, 1)), ((0, 0), (2, 2))}
r2b = {((0, 0), (2, 2)), ((2, 0), (2, 2))}
ans = r2a ^ r2b
g = [[lines(r1a), lines(r1b), lines(r1a ^ r1b)], [lines(r2a), lines(r2b), None]]
a = lines(ans)
o = place(a, [lines(r2a | r2b), lines(r2a), lines(ans - {((0, 1), (2, 1))}), lines(r2b)], 'E')
check_unique(a, o, 'E')
register('x3', p_matrix(g, o), 'E')

# x4 (B) which net does NOT fold into a cube?
netsx4 = [
    [(0, 1), (1, 1), (2, 1), (3, 1), (1, 0), (2, 2)],      # 1-4-1: net
    [(0, 0), (1, 0), (2, 0), (1, 1), (1, 2), (2, 2)],      # T with a foot: check below
    [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2)],      # staircase: net
    [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2), (3, 2)],      # net
    [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (1, 3)],      # cross: net
]
valid = [fold(n) is not None for n in netsx4]
assert valid == [True, False, True, True, True], valid
register('x4', p_odd([net_items(n, unit=17) for n in netsx4], s=60), 'B')

# x5 (D) matrix: shape by row; shading by column; the inner line turns 45° clockwise each step along a row
SHX5 = ['circle', 'square', 'hexagon']
FX5 = ['white', 'light', 'mid']


def cx5(r, c, rot=None, fill=None):
    return [Item(SHX5[r], r=34, fill=fill or FX5[c]), Item('line', 50, 50, 22, rot=(45 * c if rot is None else rot))]
g = [[cx5(r, c) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
o = place(a, [cx5(2, 2, rot=45), cx5(2, 2, fill='light'), cx5(2, 2, rot=135), [Item('square', r=34, fill='mid'), Item('line', 50, 50, 22, rot=90)]], 'D')
check_unique(a, o, 'D')
register('x5', p_matrix(g, o), 'D')

# x6 (C) folding: fold the right half over the left, punch two holes, unfold
h1, h2 = (34, 28), (20, 70)
strip, qw = fold_strip([('full-v', None), ('left', None)])
k = 56 / 100
xoff = 56 + 18
strip += ''.join(f'<circle cx="{xoff + x * k:.1f}" cy="{y * k:.1f}" r="{5.5 * k:.1f}" fill="#fff" stroke="{INK}" stroke-width="1.6"/>' for x, y in (h1, h2))
a = holes([h1, h2, (100 - h1[0], h1[1]), (100 - h2[0], h2[1])])
o = place(a, [holes([h1, h2]), holes([h1, h2, (h1[0], 100 - h1[1]), (h2[0], 100 - h2[1])]),
              holes([h1, h2, (100 - h1[0], 100 - h1[1]), (100 - h2[0], 100 - h2[1])]),
              holes([h1, h2, (100 - h1[0], h1[1])])], 'C')
check_unique(a, o, 'C')
register('x6', p_custom(strip, qw, o, qh=56), 'C')

# =================================================================== Home set: 4
# h1 (D) series: the star moves 3 places clockwise round the 8 border places; it alternates dark / white
def ch1(p, f):
    x, y = EDGE8[p % 8]
    return [Item('star', x, y, 13, f)]
fr = [ch1(3 * k, ('dark', 'white')[k % 2]) for k in range(4)]
a = ch1(12, 'dark')
o = place(a, [ch1(12, 'white'), ch1(13, 'dark'), ch1(11, 'dark'), ch1(0, 'dark')], 'D')
check_unique(a, o, 'D')
register('h1', p_series(fr, o), 'D')

# h2 (B) analogy: the big shape shrinks into the middle, and the small corner shape grows to fill the box
def big_small(big, small, fb, fs, swap=False):
    if swap:
        return [Item(small, 50, 50, 36, fs), Item(big, 50, 50, 13, fb)]
    return [Item(big, 50, 50, 36, fb), Item(small, 80, 20, 10, fs)]
a = big_small('triangle', 'circle', 'light', 'white', swap=True)
o = place(a, [[Item('circle', 50, 50, 36, 'light'), Item('triangle', 50, 50, 13, 'white')],
              [Item('triangle', 50, 50, 36, 'light'), Item('circle', 50, 50, 13, 'white')],
              big_small('triangle', 'circle', 'light', 'white'),
              [Item('circle', 50, 50, 36, 'white'), Item('triangle', 50, 50, 13, 'dark')]], 'B')
check_unique(a, o, 'B')
register('h2', p_analogy(big_small('square', 'hexagon', 'dark', 'white'), big_small('square', 'hexagon', 'dark', 'white', swap=True),
                         big_small('triangle', 'circle', 'light', 'white'), o), 'B')

# h3 (E) odd one out: in four figures the dot is inside the triangle; in E it is outside
def chx(dx, dy):
    return [Item('triangle', 50, 56, 36, 'white'), Item('dot', dx, dy, 6)]
figs = [chx(50, 66), chx(40, 70), chx(58, 56), chx(50, 46), chx(26, 40)]


def in_tri(px, py):
    from gate_ar import SHAPES
    pts = [(50 + x * 36, 56 + y * 36) for x, y in SHAPES['triangle']]
    sgn = []
    for i in range(3):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % 3]
        sgn.append((x2 - x1) * (py - y1) - (y2 - y1) * (px - x1) > 0)
    return all(sgn) or not any(sgn)
assert [in_tri(f[1].x, f[1].y) for f in figs] == [True, True, True, True, False]
register('h3', p_odd(figs), 'E')

# h4 (A) matrix: every row has one, two and three lines; the lines are upright in row 1, level in row 2, slanted in row 3
def bars(n, rot):
    offs = {1: [0], 2: [-10, 10], 3: [-16, 0, 16]}[n]
    if rot == 90:
        return [Item('line', 50, 50 + d, 22, rot=90) for d in offs]
    if rot == 0:
        return [Item('line', 50 + d, 50, 22, rot=0) for d in offs]
    return [Item('line', 50 + d, 50, 20, rot=45) for d in offs]
ROTS = [0, 90, 45]
NUM = [[1, 2, 3], [2, 3, 1], [3, 1, 2]]
g = [[bars(NUM[r][c], ROTS[r]) for c in range(3)] for r in range(3)]
a = g[2][2]
g[2][2] = None
o = place(a, [bars(3, 45), bars(2, 0), bars(1, 45), bars(2, 90)], 'A')
check_unique(a, o, 'A')
register('h4', p_matrix(g, o), 'A')

# =================================================================== save rows
order = [f'm{i:02d}' for i in range(1, 36)]
for i in range(0, 35, 2):
    names = order[i:i + 2]
    save_row(f'ar-{i + 1:02d}' + (f'-{i + 2:02d}' if len(names) == 2 else '') + '.svg', names, [str(i + 1 + j) for j in range(len(names))])
for i in range(0, 6, 2):
    save_row(f'ar-x{i + 1}-x{i + 2}.svg', [f'x{i + 1}', f'x{i + 2}'], [f'X{i + 15}', f'X{i + 16}'])
for i in range(0, 4, 2):
    save_row(f'ar-h{i + 1}-h{i + 2}.svg', [f'h{i + 1}', f'h{i + 2}'], [f'{i + 1}', f'{i + 2}'])

mock = ''.join(ANSWERS[n] for n in order)
print('mock 1-35:', mock)
print('bank:', ''.join(ANSWERS[f'x{i}'] for i in range(1, 7)))
print('home 1-4:', ''.join(ANSWERS[f'h{i}'] for i in range(1, 5)))
assert mock == 'BACCBEBEDCEACBBAECCEABADDBCEAADDEDD', mock
