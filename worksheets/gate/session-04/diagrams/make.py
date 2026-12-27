"""Session 4 abstract-reasoning diagrams (rotations and reflections). Run from the repo root:
    python3 worksheets/gate/session-04/diagrams/make.py
Each multiple-choice puzzle asserts that its intended answer is the only matching option
(check_unique compares what is drawn). Odd-one-out puzzles assert in code that the four 'same'
figures are rotations of one figure and the odd one is not. The printed letters must match answers.md.

Transform helpers (defined here, not in tools/gate_ar.py):
  mv(cell)      mirror image in a vertical mirror line   (x -> 100 - x; flip toggles; rot -> -rot)
  mh(cell)      mirror image in a horizontal mirror line (y -> 100 - y; flip toggles; rot -> 180 - rot)
  turn(cell, a) the whole cell turned a degrees clockwise about its centre
"""
import math, os, sys
from dataclasses import replace
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import (Item, sequence, matrix, odd_one_out, analogy, figure_row, cell, svg, options_row,  # noqa: E402
                     save, check_unique, same, INK)

OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}


# ---------- transforms ----------
def mv(c):
    return [replace(i, x=100 - i.x, flip=not i.flip, rot=(-i.rot) % 360) for i in c]


def mh(c):
    return [replace(i, y=100 - i.y, flip=not i.flip, rot=(180 - i.rot) % 360) for i in c]


def turn(c, a):
    r = math.radians(a)
    out = []
    for i in c:
        dx, dy = i.x - 50, i.y - 50
        out.append(replace(i, x=50 + dx * math.cos(r) - dy * math.sin(r),
                           y=50 + dx * math.sin(r) + dy * math.cos(r), rot=(i.rot + a) % 360))
    return out


def rotations(c):
    return [turn(c, a) for a in (0, 90, 180, 270)]


# ---------- layouts ----------
def transform_q(given, label, options, mirror=None, size=80):
    """A given figure (with a dashed mirror line if mirror is 'v' or 'h'), an instruction label,
    then options A-E."""
    w = len(options) * (size + 24) - 24 + 40
    g = 74
    gx, gy = 160, 8
    body = [cell(given, gx, gy, g)]
    if mirror == 'v':
        x = gx + g + 12
        body.append(f'<line x1="{x}" y1="{gy - 4}" x2="{x}" y2="{gy + g + 4}" stroke="{INK}" stroke-width="2.4" stroke-dasharray="7 5"/>')
        tx = x + 22
    elif mirror == 'h':
        y = gy + g + 10
        body.append(f'<line x1="{gx - 6}" y1="{y}" x2="{gx + g + 6}" y2="{y}" stroke="{INK}" stroke-width="2.4" stroke-dasharray="7 5"/>')
        tx = gx + g + 22
    else:
        tx = gx + g + 22
    body.append(f'<text x="{tx}" y="{gy + g / 2 + 5}" font-size="15" font-weight="700" fill="{INK}">{label}</text>')
    oy = gy + g + (36 if mirror == 'h' else 28)
    body.append(f'<line x1="20" y1="{oy - 14}" x2="{w - 20}" y2="{oy - 14}" stroke="#bdbdbd" stroke-width="1.2"/>')
    row, _ = options_row(options, oy, size, width=w)
    body.append(row)
    return svg(w, oy + size + 30, '\n'.join(body))


def tq(name, given, label, options, answer, letter, mirror=None):
    check_unique(answer, options, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), transform_q(given, label, options, mirror))


def seq(name, frames, options, answer, letter):
    check_unique(answer, options, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), sequence(frames, options))


def ana(name, a, b, c, options, answer, letter):
    check_unique(answer, options, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), analogy(a, b, c, options))


def mat(name, grid, options, answer, letter):
    check_unique(answer, options, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), matrix(grid, options))


def odd(name, base, figures, letter):
    """Four figures are rotations of base; the one at `letter` must not be."""
    rots = rotations(base)
    for i, f in enumerate(figures):
        is_rot = any(same(f, r) for r in rots)
        assert is_rot == ('ABCDE'[i] != letter), f'{name}: figure {"ABCDE"[i]} rotation={is_rot}'
    sigs = [repr(sorted(map(repr, f))) for f in figures]
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), odd_one_out(figures))


# ---------- building blocks ----------
FLAGDOT = [Item('flag', 46, 54, 26, 'dark'), Item('dot', 78, 22, 7)]
LDOT = [Item('L', 50, 50, 28, 'light'), Item('dot', 76, 24, 7)]
ARROWSQ = [Item('arrow', 42, 52, 26, 'hatch', rot=45), Item('square', 76, 76, 9, 'dark'), Item('dot', 24, 80, 6)]

# ---------- strategy card (figure_row): one figure, four transformations ----------
card = [FLAGDOT, mv(FLAGDOT), mh(FLAGDOT), turn(FLAGDOT, 90), turn(FLAGDOT, 180)]
save(os.path.join(OUT, 'ar-card.svg'),
     figure_row(card, ['Start', 'Mirror |', 'Mirror —', 'Turn 90° ↻', 'Turn 180°'], size=70,
                caption='Track the dot: it shows where the top-right corner went.'))

# ---------- worked example: turn 90° clockwise ----------
we = [Item('L', 50, 50, 28, 'mid'), Item('dot', 24, 24, 7)]
we_a = turn(we, 90)
tq('ar-worked', we, 'Turn 90° clockwise ↻',
   [turn(we, 270), mv(we_a), we_a, turn(we, 180), [Item('L', 50, 50, 28, 'mid', rot=90), Item('dot', 24, 24, 7)]],
   we_a, 'C')

# ---------- Part D practice ----------
# D1: mirror image of a flag in a vertical mirror line
f1 = [Item('flag', 50, 50, 30, 'dark')]
tq('ar-d1', f1, 'Mirror image', [turn(f1, 180), mv(f1), f1, mh(f1), turn(f1, 90)], mv(f1), 'B', mirror='v')

# D2: turn an L 90° clockwise
l2 = [Item('L', 50, 50, 30, 'hatch')]
tq('ar-d2', l2, 'Turn 90° clockwise ↻',
   [turn(l2, 270), mv(l2), turn(l2, 180), mv(turn(l2, 90)), turn(l2, 90)], turn(l2, 90), 'E')

# D3: flag + corner dot reflected in a horizontal mirror line
f3 = [Item('flag', 44, 54, 26, 'hatch'), Item('dot', 78, 22, 7)]
f3_wrongdot = mh(f3)[:1] + [Item('dot', 78, 22, 7)]
tq('ar-d3', f3, 'Mirror image', [turn(f3, 180), mv(f3), mh(f3), f3_wrongdot, f3], mh(f3), 'C', mirror='h')

# D4: three-part figure turned 180°
d4_shape_only = turn(ARROWSQ[:1], 180) + ARROWSQ[1:]
tq('ar-d4', ARROWSQ, 'Turn 180°',
   [turn(ARROWSQ, 180), mh(ARROWSQ), mv(ARROWSQ), turn(ARROWSQ, 90), d4_shape_only], turn(ARROWSQ, 180), 'A')

# D5: series: whole figure turns 90° clockwise each step; flag shading alternates dark / white
def shade(c, f):
    return [replace(c[0], fill=f)] + c[1:]
d5 = [shade(turn(FLAGDOT, 90 * k), ('dark', 'white')[k % 2]) for k in range(3)]
d5a = shade(turn(FLAGDOT, 270), 'white')
d5_dotstuck = shade(turn(FLAGDOT[:1], 270), 'white') + [Item('dot', 22, 78, 7)]  # flag turned, dot not tracked
seq('ar-d5', d5, [mv(d5a), shade(turn(FLAGDOT, 270), 'dark'), shade(turn(FLAGDOT, 90), 'white'), d5a, d5_dotstuck],
    d5a, 'D')

# D6: odd one out: four are rotations of the same figure, one is a mirror image
d6 = [turn(LDOT, 90), turn(LDOT, 180), mv(turn(LDOT, 90)), LDOT, turn(LDOT, 270)]
odd('ar-d6', LDOT, d6, 'C')

# D7: analogy: first pair is a vertical-mirror reflection
a7 = [Item('chevron', 40, 40, 22, 'dark', rot=30), Item('circle', 76, 76, 9, 'white')]
c7 = [Item('flag', 40, 50, 24, 'light'), Item('dot', 78, 24, 6), Item('line', 76, 74, 12, rot=45)]
ana('ar-d7', a7, mv(a7), c7, [mh(c7), mv(c7), turn(c7, 180), c7, turn(c7, 90)], mv(c7), 'B')

# D8: turn 270° clockwise, with two markers to track
d8 = [Item('flag', 44, 56, 24, 'mid'), Item('dot', 78, 22, 7), Item('triangle', 24, 22, 8, 'dark', rot=180)]
d8a = turn(d8, 270)
d8_dotstuck = turn(d8[:1], 270) + d8[1:]
tq('ar-d8', d8, 'Turn 270° clockwise ↻',
   [turn(d8, 90), mv(d8a), turn(d8, 180), d8_dotstuck, d8a], d8a, 'E')

# ---------- Part E mini-test ----------
# E9: vertical mirror of a tilted flag + small circle
e9 = [Item('flag', 46, 52, 26, 'hatch', rot=315), Item('circle', 80, 80, 8, 'light')]
tq('ar-t1', e9, 'Mirror image', [e9, turn(e9, 90), mh(e9), mv(e9), turn(e9, 180)], mv(e9), 'D', mirror='v')

# E10: turn 90° anticlockwise
e10 = [Item('L', 46, 52, 26, 'dots'), Item('dot', 80, 80, 7)]
tq('ar-t2', e10, 'Turn 90° anticlockwise ↺',
   [turn(e10, 90), mv(turn(e10, 270)), turn(e10, 270), turn(e10, 180), mh(e10)], turn(e10, 270), 'C')

# E11 (retrieval, Session 1 series): arrow turns 45° clockwise; shading cycles white, light, dark
fills = ['white', 'light', 'dark']
e11 = [[Item('arrow', fill=fills[k % 3], rot=45 * k)] for k in range(4)]
e11a = [Item('arrow', fill='light', rot=180)]
seq('ar-t3', e11, [[Item('arrow', fill='white', rot=180)], e11a, [Item('arrow', fill='light', rot=135)],
                   [Item('arrow', fill='dark', rot=180)], [Item('arrow', fill='light', rot=225)]], e11a, 'B')

# E12 (retrieval, Session 2 matrices): each row one shape; each column one shading; the shape turns 90° per column
shapes = ['flag', 'L', 'arrow']
sh = ['white', 'hatch', 'dark']
grid = [[[Item(shapes[r], fill=sh[c], r=26, rot=90 * c)] for c in range(3)] for r in range(3)]
e12a = grid[2][2]
grid[2][2] = None
mat('ar-t4', grid, [[Item('arrow', fill='dark', r=26, rot=0)], [Item('arrow', fill='hatch', r=26, rot=180)],
                    [Item('L', fill='dark', r=26, rot=180)], e12a, [Item('arrow', fill='dark', r=26, rot=90)]], e12a, 'D')

# ---------- Part G challenge ----------
# G3: reflect in a vertical mirror line, THEN turn 90° clockwise
g3 = [Item('flag', 44, 54, 24, 'hatch'), Item('dot', 80, 22, 7), Item('square', 22, 82, 7, 'dark')]
g3a = turn(mv(g3), 90)
tq('ar-g1', g3, 'Mirror |, then turn 90° ↻',
   [turn(g3, 90), mh(g3), turn(mv(g3), 270), mv(g3), g3a], g3a, 'E')

# G4: three rules: chevron turns 45° clockwise; dot moves anticlockwise round the corners; shading alternates
CORNER = {'TL': (20, 20), 'TR': (80, 20), 'BR': (80, 80), 'BL': (20, 80)}
order = ['TL', 'BL', 'BR', 'TR']  # anticlockwise from top left
def g4cell(k, f=None, corner=None, rot=None):
    x, y = CORNER[corner or order[k % 4]]
    return [Item('chevron', 50, 50, 22, f or ('dark', 'light')[k % 2], rot=45 * k if rot is None else rot), Item('dot', x, y, 6)]
g4 = [g4cell(k) for k in range(5)]
g4a = g4cell(5)  # rot 225, light, BL
seq('ar-g2', g4, [g4a, g4cell(5, f='dark'), g4cell(5, corner='TR'), g4cell(5, rot=180), g4cell(5, corner='BR')], g4a, 'A')

# ---------- Extension sheet ----------
# X7: analogy, horizontal mirror line
a = [Item('L', 46, 50, 26, 'dark'), Item('dot', 80, 20, 6)]
c = [Item('arrow', 44, 50, 26, 'light', rot=60), Item('square', 80, 80, 8, 'dark')]
ana('ar-x1', a, mh(a), c, [mv(c), turn(c, 180), c, mh(c), turn(c, 270)], mh(c), 'D')

# X8: odd one out, two markers
base = [Item('flag', 46, 54, 24, 'cross'), Item('dot', 80, 20, 6), Item('circle', 22, 80, 7, 'white')]
x8 = [mh(base), turn(base, 90), base, turn(base, 270), turn(base, 180)]
odd('ar-x2', base, x8, 'A')

# X9: matrix: column 2 = column 1 mirrored in a vertical line; column 3 = column 2 mirrored in a horizontal line
rows = [[Item('flag', 46, 54, 24, 'dark'), Item('dot', 80, 20, 6)],
        [Item('L', 46, 50, 26, 'hatch'), Item('dot', 20, 20, 6)],
        [Item('arrow', 44, 52, 24, 'light', rot=30), Item('square', 80, 80, 7, 'dark')]]
grid = [[r, mv(r), mh(mv(r))] for r in rows]
x9a = grid[2][2]
grid[2][2] = None
r3 = rows[2]
mat('ar-x3', grid, [mv(r3), mh(r3), x9a, r3, turn(r3, 90)], x9a, 'C')

# ---------- Home set (10 timed puzzles) ----------
# H1: vertical mirror
h1 = [Item('L', 46, 50, 28, 'dark'), Item('dot', 22, 22, 6)]
tq('ar-h1', h1, 'Mirror image', [turn(h1, 180), mv(h1), h1, mh(h1), turn(h1, 90)], mv(h1), 'B', mirror='v')
# H2: turn 90° clockwise
h2 = [Item('flag', 46, 54, 26, 'light'), Item('dot', 80, 80, 6)]
tq('ar-h2', h2, 'Turn 90° clockwise ↻', [turn(h2, 270), mv(h2), turn(h2, 180), mv(turn(h2, 90)), turn(h2, 90)],
   turn(h2, 90), 'E')
# H3: horizontal mirror
h3 = [Item('chevron', 46, 44, 24, 'hatch', rot=20), Item('dot', 80, 20, 6)]
tq('ar-h3', h3, 'Mirror image', [mh(h3), turn(h3, 180), mv(h3), h3, turn(h3, 90)], mh(h3), 'A', mirror='h')
# H4: turn 180°
h4 = [Item('arrow', 44, 50, 24, 'dark', rot=30), Item('square', 80, 22, 7, 'white'), Item('dot', 22, 80, 6)]
tq('ar-h4', h4, 'Turn 180°', [mh(h4), mv(h4), turn(h4, 180), turn(h4, 90), turn(h4[:1], 180) + h4[1:]],
   turn(h4, 180), 'C')
# H5: odd one out (mirror among rotations)
h5b = [Item('flag', 46, 54, 26, 'mid'), Item('dot', 80, 22, 6)]
odd('ar-h5', h5b, [turn(h5b, 270), h5b, turn(h5b, 90), mv(h5b), turn(h5b, 180)], 'D')
# H6: series: turns 90° anticlockwise each step
h6 = [Item('L', 46, 50, 26, 'cross'), Item('dot', 80, 80, 6)]
seq('ar-h6', [turn(h6, -90 * k) for k in range(3)],
    [turn(h6, 90), mv(turn(h6, 90)), h6, turn(h6, 180), mh(h6)], turn(h6, 90), 'A')
# H7 (retrieval S01 series): dots + shading
def dots(n, cy=50):
    gap = 17
    x0 = 50 - (n - 1) * gap / 2
    return [Item('dot', x0 + j * gap, cy, 6) for j in range(n)]
h7 = [[Item('square', 50, 36, 18, ('white', 'dark')[k % 2])] + dots(k + 1, 78) for k in range(4)]
h7a = [Item('square', 50, 36, 18, 'white')] + dots(5, 78)
seq('ar-h7', h7, [[Item('square', 50, 36, 18, 'dark')] + dots(5, 78), [Item('square', 50, 36, 18, 'white')] + dots(4, 78),
                  [Item('square', 50, 36, 18, 'light')] + dots(5, 78), [Item('circle', 50, 36, 18, 'white')] + dots(5, 78), h7a],
    h7a, 'E')
# H8 (retrieval S02 matrix): row = number of shapes, column = shape
def row_of(kind, n, f):
    gap = 30
    x0 = 50 - (n - 1) * gap / 2
    return [Item(kind, x0 + j * gap, 50, 12, f) for j in range(n)]
kinds = ['triangle', 'circle', 'square']
fl = ['white', 'dark', 'hatch']
g8 = [[row_of(kinds[c], r + 1, fl[r]) for c in range(3)] for r in range(3)]
h8a = g8[2][2]
g8[2][2] = None
mat('ar-h8', g8, [row_of('square', 2, 'hatch'), h8a, row_of('circle', 3, 'hatch'), row_of('square', 3, 'dark'),
                  row_of('triangle', 3, 'hatch')], h8a, 'B')
# H9 (retrieval S03 odd one out): number of sides = number of dots inside, except one
def sd(kind, n):
    cy = 60 if kind == 'triangle' else 52
    pts = [(-1, -1), (0, -1), (1, -1), (-1, 1), (0, 1), (1, 1)][:3] + [(-0.5, 1), (0.5, 1)] if n == 5 else None
    if n == 3:
        pts = [(-1, 0), (0, 0), (1, 0)]
    elif n == 4:
        pts = [(-0.5, -1), (0.5, -1), (-0.5, 1), (0.5, 1)]
    return [Item(kind, 50, 52, 38, 'white')] + [Item('dot', 50 + px * 11, cy + py * 6, 4) for px, py in pts]
h9 = [sd('square', 4), sd('triangle', 3), sd('pentagon', 5), sd('hexagon', 5), sd('diamond', 4)]
ANSWERS['ar-h9'] = 'D'
save(os.path.join(OUT, 'ar-h9.svg'), odd_one_out(h9))
# H10 (retrieval S03 analogy): shape turns 180° and shading swaps dark <-> white
a10 = [Item('arrow', fill='dark', r=28, rot=0)]
b10 = [Item('arrow', fill='white', r=28, rot=180)]
c10 = [Item('flag', fill='white', r=28, rot=90)]
c10a = [Item('flag', fill='dark', r=28, rot=270)]
ana('ar-h10', a10, b10, c10, [[Item('flag', fill='dark', r=28, rot=90)], [Item('flag', fill='white', r=28, rot=270)], c10a,
                               mv(c10a), [Item('flag', fill='dark', r=28, rot=0)]], c10a, 'C')

for k, v in ANSWERS.items():
    print(k, v)
