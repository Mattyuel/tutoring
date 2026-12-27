"""Session 1 abstract-reasoning diagrams (series). Run from the repo root:
    python3 worksheets/gate/session-01/diagrams/make.py
Each puzzle asserts that its intended answer is the only matching option (see tools/gate_ar.py).
The ANSWERS dict printed at the end must match answers.md.
"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import Item, sequence, odd_one_out, save, check_unique  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}

CORNER = {'TL': (25, 25), 'TR': (75, 25), 'BR': (75, 75), 'BL': (25, 75)}
EDGE8 = [(18, 18), (50, 18), (82, 18), (82, 50), (82, 82), (50, 82), (18, 82), (18, 50)]  # clockwise from TL


def dots(n, r=6, fill='dark', cx=50, cy=50, per_row=None):
    """n dots in neat rows, centred."""
    if n == 0:
        return []
    per_row = per_row or (n if n <= 4 else (3 if n <= 9 else 4))
    rows = [min(per_row, n - i) for i in range(0, n, per_row)]
    gap = 17
    out = []
    y0 = cy - (len(rows) - 1) * gap / 2
    for ri, k in enumerate(rows):
        x0 = cx - (k - 1) * gap / 2
        for j in range(k):
            out.append(Item('dot', x0 + j * gap, y0 + ri * gap, r, fill))
    return out


def puzzle(name, frames, options, answer, letter, kind='seq'):
    check_unique(answer, options, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), sequence(frames, options))


# ---------- Worked example (Part D): L-shape turns 90° clockwise, shading alternates dark/light
we = [[Item('L', fill=f, rot=r)] for r, f in ((0, 'dark'), (90, 'light'), (180, 'dark'))]
we_ans = [Item('L', fill='light', rot=270)]
we_opts = [[Item('L', fill='dark', rot=270)], [Item('L', fill='light', rot=270, flip=True)],
           we_ans, [Item('L', fill='light', rot=0)], [Item('L', fill='light', rot=90)]]
puzzle('ar-worked', we, we_opts, we_ans, 'C')

# ---------- Part D practice
# D1: arrow turns 90° clockwise each step
puzzle('ar-d1', [[Item('arrow', fill='dark', rot=r)] for r in (0, 90, 180, 270)],
       [[Item('arrow', fill='dark', rot=r)] for r in (90, 0, 270, 180, 45)],
       [Item('arrow', fill='dark', rot=0)], 'B')

# D2: one more side each step
d2 = [[Item(k, fill='light')] for k in ('triangle', 'square', 'pentagon')]
d2o = [[Item(k, fill='light')] for k in ('square', 'pentagon', 'hexagon', 'octagon', 'star')]
puzzle('ar-d2', d2, d2o, [Item('hexagon', fill='light')], 'C')

# D3: triangle flips up/down (turns 180°) and shading cycles white -> mid -> dark
d3 = [[Item('triangle', fill=f, rot=r)] for r, f in ((0, 'white'), (180, 'mid'), (0, 'dark'), (180, 'white'))]
d3a = [Item('triangle', fill='mid', rot=0)]
d3o = [[Item('triangle', fill='mid', rot=180)], [Item('triangle', fill='white', rot=0)],
       [Item('triangle', fill='dark', rot=0)], d3a, [Item('triangle', fill='dark', rot=180)]]
puzzle('ar-d3', d3, d3o, d3a, 'D')

# D4: dot moves clockwise around the corners; centre shape alternates circle / square
def d4cell(corner, shape):
    x, y = CORNER[corner]
    return [Item(shape, 50, 50, 16, 'light'), Item('dot', x - 6 if x < 50 else x + 6, y - 6 if y < 50 else y + 6, 7)]
d4 = [d4cell(c, s) for c, s in (('TL', 'circle'), ('TR', 'square'), ('BR', 'circle'), ('BL', 'square'))]
d4a = d4cell('TL', 'circle')
d4o = [d4cell('TL', 'square'), d4a, d4cell('TR', 'circle'), d4cell('BL', 'circle'), d4cell('BR', 'square')]
puzzle('ar-d4', d4, d4o, d4a, 'B')

# D5: line turns 45° clockwise; dots count down 4, 3, 2, 1 -> line back to vertical, no dots
def d5cell(rot, n):
    return [Item('line', 50, 42, 26, rot=rot)] + dots(n, r=4.5, cy=84, per_row=4)
d5 = [d5cell(45 * i, 4 - i) for i in range(4)]
d5a = d5cell(180, 0)
d5o = [d5cell(0, 1), d5cell(90, 0), d5a, d5cell(45, 0), d5cell(135, 0)]
puzzle('ar-d5', d5, d5o, d5a, 'C')

# D6: star steps left -> centre -> right (repeat); shading alternates dark / white
xs = [25, 50, 75, 25, 50]
fs = ['dark', 'white', 'dark', 'white', 'dark']
d6 = [[Item('star', x, 50, 20, f)] for x, f in zip(xs, fs)]
d6a = [Item('star', 75, 50, 20, 'white')]
d6o = [[Item('star', 75, 50, 20, 'dark')], [Item('star', 25, 50, 20, 'white')], [Item('star', 50, 50, 20, 'white')],
       [Item('star', 50, 50, 20, 'dark')], d6a]
puzzle('ar-d6', d6, d6o, d6a, 'E')

# D7: 1, 1, 2, 3, 5 dots -> 8 (each = sum of the two before)
d7 = [dots(n) for n in (1, 1, 2, 3, 5)]
d7o = [dots(n) for n in (6, 7, 8, 9, 10)]
puzzle('ar-d7', d7, d7o, dots(8), 'C')

# D8: flag turns 90° clockwise; shading alternates hatch / white; dots alternate 1, 2
def d8cell(rot, f, n):
    return [Item('flag', 50, 44, 26, f, rot=rot)] + dots(n, r=4.5, cy=88)
d8 = [d8cell(90 * i, ('hatch', 'white')[i % 2], (1, 2)[i % 2]) for i in range(4)]
d8a = d8cell(0, 'hatch', 1)
d8o = [d8cell(90, 'hatch', 1), [Item('flag', 50, 44, 26, 'hatch', rot=0, flip=True)] + dots(1, r=4.5, cy=88),
       d8cell(0, 'white', 1), d8a, d8cell(0, 'hatch', 2)]
puzzle('ar-d8', d8, d8o, d8a, 'D')

# ---------- Part E mini-test
# E-AR1: circle grows by the same step each time
puzzle('ar-t1', [[Item('circle', r=r, fill='mid')] for r in (10, 16, 22, 28)],
       [[Item('circle', r=28, fill='mid')], [Item('circle', r=40, fill='mid')], [Item('circle', r=34, fill='light')],
        [Item('circle', r=34, fill='mid')], [Item('circle', r=22, fill='mid')]],
       [Item('circle', r=34, fill='mid')], 'D')

# E-AR2: arrow turns 135° anticlockwise each step: 0, 225, 90, 315 -> 180
puzzle('ar-t2', [[Item('arrow', fill='hatch', rot=r)] for r in (0, 225, 90, 315)],
       [[Item('arrow', fill='hatch', rot=r)] for r in (0, 45, 180, 135, 270)],
       [Item('arrow', fill='hatch', rot=180)], 'C')

# E-AR3: four circles; one more becomes dark each step, filling clockwise from top left
POS4 = [(30, 30), (70, 30), (70, 70), (30, 70)]
def t3cell(darks):
    return [Item('circle', x, y, 15, 'dark' if i in darks else 'white') for i, (x, y) in enumerate(POS4)]
t3 = [t3cell(set(range(k))) for k in range(4)]
t3a = t3cell({0, 1, 2, 3})
t3o = [t3cell({0, 1, 2}), t3a, [Item('circle', x, y, 15, 'light') for x, y in POS4], t3cell(set()), t3cell({0, 2})]
puzzle('ar-t3', t3, t3o, t3a, 'B')

# E-AR4: dot jumps 3 places clockwise around 8 edge positions: 0, 3, 6, 1 -> 4 (bottom right)
def t4cell(p):
    x, y = EDGE8[p]
    return [Item('square', 50, 50, 22, 'light'), Item('dot', x, y, 7)]
puzzle('ar-t4', [t4cell(p) for p in (0, 3, 6, 1)], [t4cell(p) for p in (2, 6, 5, 4, 3)], t4cell(4), 'D')

# ---------- Part G challenge
# G1: shape cycles triangle -> circle -> square (every 3); shading alternates white / dark (every 2)
shapes = ['triangle', 'circle', 'square']
g1 = [[Item(shapes[i % 3], fill=('white', 'dark')[i % 2], r=26)] for i in range(5)]
g1a = [Item('square', fill='dark', r=26)]
g1o = [[Item('square', fill='white', r=26)], [Item('triangle', fill='dark', r=26)], g1a,
       [Item('circle', fill='dark', r=26)], [Item('square', fill='light', r=26)]]
puzzle('ar-g1', g1, g1o, g1a, 'C')

# G2: the turn grows by 45° each step: 0, +45 -> 45, +90 -> 135, +135 -> 270, +180 -> 450 = 90
puzzle('ar-g2', [[Item('chevron', fill='mid', rot=r)] for r in (0, 45, 135, 270)],
       [[Item('chevron', fill='mid', rot=r)] for r in (0, 180, 315, 90, 225)],
       [Item('chevron', fill='mid', rot=90)], 'D')

# ---------- Extension sheet
# X1: chevron turns 90° anticlockwise AND moves down one row (top, middle, bottom, repeat)
def x1cell(y, rot):
    return [Item('chevron', 50, y, 13, 'dark', rot=rot)]
x1 = [x1cell(y, r) for y, r in ((22, 0), (50, 270), (78, 180), (22, 90))]
x1a = x1cell(50, 0)
x1o = [x1cell(50, 180), x1cell(78, 0), x1a, x1cell(50, 90), x1cell(22, 0)]
puzzle('ar-x1', x1, x1o, x1a, 'C')

# X2 (odd one out): the number of dots equals the number of sides, except one
def oo(shape, n, r=34):
    return [Item(shape, 50, 50, r, 'white')] + dots(n, r=4, per_row=3, cy=60 if shape == 'triangle' else 50)
x2 = [oo('triangle', 3), oo('square', 4), oo('hexagon', 5), oo('pentagon', 5), oo('diamond', 4)]
ANSWERS['ar-x2'] = 'C'
save(os.path.join(OUT, 'ar-x2.svg'), odd_one_out(x2))

# X3: dark dot moves clockwise round the corners, white ring moves anticlockwise; both start opposite
def x3cell(d, w):
    (dx, dy), (wx, wy) = CORNER[d], CORNER[w]
    return [Item('circle', wx, wy, 13, 'white'), Item('dot', dx, dy, 6)]
x3 = [x3cell(d, w) for d, w in (('TL', 'BR'), ('TR', 'TR'), ('BR', 'TL'), ('BL', 'BL'))]
x3a = x3cell('TL', 'BR')
x3o = [x3cell('BR', 'TL'), x3cell('TL', 'TL'), x3cell('TR', 'BR'), x3a, x3cell('TL', 'BL')]
puzzle('ar-x3', x3, x3o, x3a, 'D')

# ---------- Home set (8 timed series)
# H1: square turns 45° each step (square, diamond, ...); shading cycles white, light, dark
h1 = [[Item('square', fill=f, rot=r, r=30)] for r, f in ((0, 'white'), (45, 'light'), (0, 'dark'), (45, 'white'))]
h1a = [Item('square', fill='light', rot=0, r=30)]
h1o = [[Item('square', fill='light', rot=45, r=30)], h1a, [Item('square', fill='white', rot=0, r=30)],
       [Item('square', fill='dark', rot=0, r=30)], [Item('square', fill='dark', rot=45, r=30)]]
puzzle('ar-h1', h1, h1o, h1a, 'B')

# H2: dots go down by 2: 9, 7, 5, 3 -> 1
puzzle('ar-h2', [dots(n) for n in (9, 7, 5, 3)], [dots(n) for n in (2, 0, 3, 1, 4)], dots(1), 'D')

# H3: semicircle turns 90° clockwise each step: 0, 90, 180, 270 -> 0
puzzle('ar-h3', [[Item('semicircle', fill='hatch', rot=r)] for r in (0, 90, 180, 270)],
       [[Item('semicircle', fill='hatch', rot=r)] for r in (0, 90, 180, 270, 45)],
       [Item('semicircle', fill='hatch', rot=0)], 'A')

# H4: the two shapes swap sides each step; the square alternates dark / white; the circle stays light
def h4cell(sq_left, sq_fill):
    sx, cx = (28, 72) if sq_left else (72, 28)
    return [Item('square', sx, 50, 19, sq_fill), Item('circle', cx, 50, 15, 'light')]
h4 = [h4cell(i % 2 == 0, ('dark', 'white')[i % 2]) for i in range(4)]
h4a = h4cell(True, 'dark')
h4o = [h4cell(True, 'white'), h4cell(False, 'dark'), h4cell(False, 'white'), h4a,
       [Item('square', 28, 50, 19, 'dark'), Item('circle', 72, 50, 15, 'dark')]]
puzzle('ar-h4', h4, h4o, h4a, 'D')

# H5: L turns 90° anticlockwise: 0, 270, 180, 90 -> 0 (the mirror image is a trap)
puzzle('ar-h5', [[Item('L', fill='mid', rot=r)] for r in (0, 270, 180, 90)],
       [[Item('L', fill='mid', rot=90)], [Item('L', fill='mid', rot=0, flip=True)], [Item('L', fill='mid', rot=180)],
        [Item('L', fill='mid', rot=270)], [Item('L', fill='mid', rot=0)]],
       [Item('L', fill='mid', rot=0)], 'E')

# H6: spokes: 1, 2, 3, 4 lines through the centre, evenly spaced -> 5 lines
def spokes(n):
    return [Item('line', 50, 50, 32, rot=180 * k / n) for k in range(n)]
puzzle('ar-h6', [spokes(n) for n in (1, 2, 3, 4)],
       [spokes(4), spokes(6), spokes(5), [Item('star', fill='white', r=32)], spokes(3)], spokes(5), 'C')

# H7: dot jumps 2 places clockwise round the edge; triangle alternates light / dark
def h7cell(p, f):
    x, y = EDGE8[p]
    return [Item('triangle', 50, 54, 22, f), Item('dot', x, y, 7)]
h7 = [h7cell(p, ('light', 'dark')[i % 2]) for i, p in enumerate((0, 2, 4, 6))]
h7a = h7cell(0, 'light')
h7o = [h7cell(0, 'dark'), h7cell(6, 'light'), h7cell(2, 'light'), h7cell(7, 'light'), h7a]
puzzle('ar-h7', h7, h7o, h7a, 'E')

# H8: arrow turns 90° clockwise and grows each step
h8 = [[Item('arrow', fill='light', r=r, rot=rot)] for r, rot in ((16, 0), (22, 90), (28, 180), (34, 270))]
h8a = [Item('arrow', fill='light', r=40, rot=0)]
h8o = [[Item('arrow', fill='light', r=34, rot=0)], [Item('arrow', fill='light', r=40, rot=90)], h8a,
       [Item('arrow', fill='light', r=40, rot=180)], [Item('arrow', fill='light', r=28, rot=0)]]
puzzle('ar-h8', h8, h8o, h8a, 'C')

for k, v in ANSWERS.items():
    print(k, v)
