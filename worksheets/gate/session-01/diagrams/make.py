"""Session 1 abstract-reasoning diagrams. Run from the repo root:
    python3 worksheets/gate/session-01/diagrams/make.py

  dx-01 … dx-12   Diagnostic Check (GATE-S01-DX): series, matrix, odd one out, analogy, rotation
  ar-worked       Part D worked example (the routine)
  ar-d1 … ar-d5   Part D graded series
  ar-s01 … ar-s12 Part D AR Sprint (12 in 7 min, mixed series rules, drawn smaller)
  ar-g1, ar-g2    Extension Sheet: Challenge
  ar-x1 … ar-x3   Extension Sheet: AR bank
  ar-h1 … ar-h11  Home set AR sprint

Each puzzle asserts that its intended answer is the only matching option (check_unique in
tools/gate_ar.py); rotation items also assert that no distractor is a turn of the figure, and odd-one-out
items assert that exactly one figure breaks the stated rule. The ANSWERS printed at the end must match
answers.md.
"""
import math
import os
import sys
from dataclasses import replace

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import (Item, INK, LETTERS, analogy, cell, check_unique, odd_one_out,  # noqa: E402
                     options_row, same, save, sequence, svg)

OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}
SPRINT = 64  # sprint puzzles are drawn a little smaller

CORNER = {'TL': (25, 25), 'TR': (75, 25), 'BR': (75, 75), 'BL': (25, 75)}
EDGE8 = [(18, 18), (50, 18), (82, 18), (82, 50), (82, 82), (50, 82), (18, 82), (18, 50)]  # clockwise from TL


def dots(n, r=6, fill='dark', cx=50, cy=50, per_row=None, kind='dot', gap=17, rot=0):
    """n marks in neat rows, centred."""
    if n == 0:
        return []
    per_row = per_row or (n if n <= 4 else (3 if n <= 9 else 4))
    rows = [min(per_row, n - i) for i in range(0, n, per_row)]
    out = []
    y0 = cy - (len(rows) - 1) * gap / 2
    for ri, k in enumerate(rows):
        x0 = cx - (k - 1) * gap / 2
        for j in range(k):
            out.append(Item(kind, x0 + j * gap, y0 + ri * gap, r, fill, rot=rot))
    return out


def place(distractors, ans, letter):
    opts = list(distractors)
    opts.insert(LETTERS.index(letter), ans)
    assert len(opts) == 5
    return opts


def spuzzle(name, frames, distractors, ans, letter, size=80):
    opts = place(distractors, ans, letter)
    check_unique(ans, opts, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), sequence(frames, opts, size=size))


# ---------- helpers for rotation items and wide matrices
def turn(items, a):
    """Turn a whole cell a degrees clockwise about its centre."""
    out = []
    t = math.radians(a)
    for it in items:
        dx, dy = it.x - 50, it.y - 50
        out.append(replace(it, x=50 + dx * math.cos(t) - dy * math.sin(t),
                           y=50 + dx * math.sin(t) + dy * math.cos(t), rot=(it.rot + a) % 360))
    return out


def mirror(items):
    """Reflect a whole cell left-right."""
    return [replace(it, x=100 - it.x, flip=not it.flip, rot=(-it.rot) % 360) for it in items]


def is_turn_of(fig, cand):
    return any(same(turn(fig, a), cand) for a in range(0, 360, 15))


def rotation_svg(ref, options, size=72, caption='Figure'):
    """The figure on the left, options A-E to the right."""
    gap = 22
    w = 20 + size + 46 + 5 * size + 4 * gap + 20
    body = [cell(ref, 20, 22, size),
            f'<text x="{20 + size / 2}" y="{22 + size + 20}" text-anchor="middle" font-size="14" '
            f'font-weight="700" fill="{INK}">{caption}</text>',
            f'<line x1="{20 + size + 23}" y1="14" x2="{20 + size + 23}" y2="{22 + size + 24}" stroke="#bdbdbd" stroke-width="1.2"/>']
    row, _ = options_row(options, 22, size, gap, x0=20 + size + 46)
    body.append(row)
    return svg(w, size + 58, '\n'.join(body))


def rpuzzle(name, ref, ans, distractors, letter, size=72):
    """Rotation item: exactly one option is a turn of the figure; the rest are not."""
    opts = place(distractors, ans, letter)
    check_unique(ans, opts, letter)
    hits = [LETTERS[i] for i, o in enumerate(opts) if is_turn_of(ref, o)]
    assert hits == [letter], f'{name}: options that are turns of the figure: {hits}'
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), rotation_svg(ref, opts, size))


def matrix_wide(grid, options, size=58):
    """3 x 3 grid on the left, options A-E to the right (keeps the cells large on the page)."""
    gap = 16
    gx = 20
    gw = 3 * size
    ox = gx + gw + 40
    w = ox + 5 * size + 4 * gap + 20
    top = 10
    body = []
    for r in range(3):
        for c in range(3):
            g = grid[r][c]
            body.append(cell(g, gx + c * size, top + r * size, size, qmark=g is None))
    body.append(f'<line x1="{gx + gw + 20}" y1="{top}" x2="{gx + gw + 20}" y2="{top + gw}" stroke="#bdbdbd" stroke-width="1.2"/>')
    oy = top + (gw - size) / 2 - 8
    row, _ = options_row(options, oy, size, gap, x0=ox)
    body.append(row)
    return svg(w, top + gw + 12, '\n'.join(body))


def mpuzzle(name, rule, distractors, letter, missing=(2, 2)):
    grid = [[rule(r, c) for c in range(3)] for r in range(3)]
    ans = grid[missing[0]][missing[1]]
    grid[missing[0]][missing[1]] = None
    opts = place(distractors, ans, letter)
    check_unique(ans, opts, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), matrix_wide(grid, opts))


def apuzzle(name, a, b, c, ans, distractors, letter):
    opts = place(distractors, ans, letter)
    check_unique(ans, opts, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), analogy(a, b, c, opts))


def opuzzle(name, figures, letter, same_rule):
    """Odd one out: same_rule(fig) must be True for exactly the four others."""
    ok = [same_rule(f) for f in figures]
    assert [LETTERS[i] for i, v in enumerate(ok) if not v] == [letter], f'{name}: odd ones {ok}'
    sigs = [repr(sorted(map(repr, f))) for f in figures]
    assert len(set(sigs)) == 5, f'{name}: two figures alike'
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), odd_one_out(figures))


# =====================================================================================
# DIAGNOSTIC (GATE-S01-DX): 12 puzzles, easy -> hard, mixed types
# =====================================================================================
# dx-01 series: hexagon shading cycles white -> light -> dark
cyc = ['white', 'light', 'dark']
spuzzle('dx-01', [[Item('hexagon', fill=cyc[i % 3])] for i in range(5)],
        [[Item('hexagon', fill='light')], [Item('hexagon', fill='white')],
         [Item('pentagon', fill='dark')], [Item('hexagon', fill='mid')]],
        [Item('hexagon', fill='dark')], 'C')

# dx-02 analogy: large white -> small dark (same shape)
apuzzle('dx-02', [Item('circle', r=32)], [Item('circle', r=16, fill='dark')], [Item('square', r=32)],
        [Item('square', r=16, fill='dark')],
        [[Item('square', r=32, fill='dark')], [Item('square', r=16)], [Item('circle', r=16, fill='dark')],
         [Item('triangle', r=16, fill='dark')]], 'A')

# dx-03 matrix: each row has a circle, a square and a triangle; shading is set by the row
SH3 = ['circle', 'square', 'triangle']
def dx3(r, c, k=None, f=None):
    return [Item(k or SH3[(r + c) % 3], r=22, fill=f or ('white', 'light', 'dark')[r])]
mpuzzle('dx-03', dx3, [dx3(2, 2, f='light'), dx3(2, 2, k='triangle'), dx3(2, 2, k='circle'),
                       dx3(2, 2, f='white')], 'E')

# dx-04 odd one out: the inner shape matches the outer shape, except B
def nest(outer, inner):
    return [Item(outer, r=36), Item(inner, r=14, fill='dark')]
opuzzle('dx-04', [nest('circle', 'circle'), nest('triangle', 'square'), nest('hexagon', 'hexagon'),
                  nest('square', 'square'), nest('pentagon', 'pentagon')], 'B',
        lambda f: f[0].kind == f[1].kind)

# dx-05 series: arrow turns 45° clockwise; shading alternates hatch / white
spuzzle('dx-05', [[Item('arrow', fill=('hatch', 'white')[i % 2], rot=45 * i)] for i in range(4)],
        [[Item('arrow', fill='white', rot=180)], [Item('arrow', fill='hatch', rot=225)],
         [Item('arrow', fill='hatch', rot=135)], [Item('arrow', fill='hatch', rot=0)]],
        [Item('arrow', fill='hatch', rot=180)], 'D')

# dx-06 rotation: which option is the flag turned (not flipped)?
flag = [Item('flag', r=32, fill='mid')]
rpuzzle('dx-06', flag, turn(flag, 90),
        [mirror(flag), mirror(turn(flag, 90)), mirror(turn(flag, 180)), mirror(turn(flag, 270))], 'A')

# dx-07 matrix: dots = row + column + 1; the frame shape is set by the column
FR = ['circle', 'square', 'hexagon']
def dx7(r, c, n=None, k=None):
    return [Item(k or FR[c], r=40)] + dots(r + c + 1 if n is None else n, r=4.5, gap=13, per_row=3)
mpuzzle('dx-07', dx7, [dx7(2, 2, n=4), dx7(2, 2, k='square'), dx7(2, 2, n=6), dx7(2, 2, n=3)], 'C')

# dx-08 analogy: turn 90° clockwise AND light -> dark
apuzzle('dx-08', [Item('arrow', fill='light')], [Item('arrow', fill='dark', rot=90)],
        [Item('L', fill='light')], [Item('L', fill='dark', rot=90)],
        [[Item('L', fill='light', rot=90)], [Item('L', fill='dark', rot=270)],
         [Item('L', fill='dark', rot=90, flip=True)], [Item('L', fill='dark', rot=180)]], 'E')

# dx-09 odd one out: four are the same L turned; B is a mirror image
Lf = [Item('L', fill='hatch', r=32)]
opuzzle('dx-09', [turn(Lf, 0), mirror(turn(Lf, 90)), turn(Lf, 180), turn(Lf, 90), turn(Lf, 270)], 'B',
        lambda f: is_turn_of(Lf, f))

# dx-10 series: dot jumps 3 places clockwise round the edge; centre arrow turns 90° anticlockwise
def dx10(p, rot):
    x, y = EDGE8[p]
    return [Item('arrow', 50, 50, 20, 'light', rot=rot), Item('dot', x, y, 7)]
spuzzle('dx-10', [dx10(p, r) for p, r in ((0, 0), (3, 270), (6, 180), (1, 90))],
        [dx10(4, 90), dx10(5, 0), dx10(2, 0), dx10(4, 180)], dx10(4, 0), 'D')

# dx-11 matrix: column 3 = column 1 and column 2 put together
ROWS11 = [([Item('line', rot=0, r=34)], [Item('line', rot=90, r=34)]),
          ([Item('line', rot=45, r=34)], [Item('line', rot=135, r=34)]),
          ([Item('circle', r=28)], [Item('line', rot=0, r=40)])]
def dx11(r, c):
    a, b = ROWS11[r]
    return a if c == 0 else b if c == 1 else a + b
mpuzzle('dx-11', dx11, [[Item('circle', r=28), Item('line', rot=90, r=40)], [Item('circle', r=28)],
                        [Item('line', rot=0, r=40)],
                        [Item('circle', r=28), Item('line', rot=0, r=40), Item('line', rot=90, r=40)]], 'A')

# dx-12 rotation: a flag with a dot, turned 90° clockwise as one piece
fig12 = [Item('flag', 50, 50, 24, 'dark'), Item('dot', 80, 20, 7)]
ans12 = turn(fig12, 90)
rpuzzle('dx-12', fig12, ans12,
        [mirror(ans12),                                                         # flipped, not turned (MIR)
         [Item('flag', 50, 50, 24, 'dark', rot=90), Item('dot', 80, 20, 7)],    # flag turned, dot left behind (1R)
         mirror(turn(fig12, 180)),                                              # a flipped half-turn (MIR)
         [Item('flag', 50, 50, 24, 'dark', rot=270), Item('dot', 80, 80, 7)]],  # flag turned the wrong way (1R)
        'C')

# =====================================================================================
# WORKSHEET Part D
# =====================================================================================
# Worked example: L turns 90° clockwise, shading alternates dark / light
we = [[Item('L', fill=f, rot=r)] for r, f in ((0, 'dark'), (90, 'light'), (180, 'dark'))]
spuzzle('ar-worked', we, [[Item('L', fill='dark', rot=270)], [Item('L', fill='light', rot=270, flip=True)],
                          [Item('L', fill='light', rot=0)], [Item('L', fill='light', rot=90)]],
        [Item('L', fill='light', rot=270)], 'C')

# D1 ⭐: arrow turns 90° clockwise
spuzzle('ar-d1', [[Item('arrow', fill='dark', rot=r)] for r in (0, 90, 180, 270)],
        [[Item('arrow', fill='dark', rot=r)] for r in (90, 270, 180, 45)], [Item('arrow', fill='dark', rot=0)], 'B')

# D2 ⭐⭐: triangle turns 180° each step; shading cycles white -> mid -> dark
spuzzle('ar-d2', [[Item('triangle', fill=f, rot=r)] for r, f in ((0, 'white'), (180, 'mid'), (0, 'dark'), (180, 'white'))],
        [[Item('triangle', fill='mid', rot=180)], [Item('triangle', fill='white', rot=0)],
         [Item('triangle', fill='dark', rot=0)], [Item('triangle', fill='dark', rot=180)]],
        [Item('triangle', fill='mid', rot=0)], 'D')

# D3 ⭐⭐: dot moves clockwise round the corners; centre alternates circle / square
def d4cell(corner, shape):
    x, y = CORNER[corner]
    return [Item(shape, 50, 50, 16, 'light'), Item('dot', x - 6 if x < 50 else x + 6, y - 6 if y < 50 else y + 6, 7)]
spuzzle('ar-d3', [d4cell(c, s) for c, s in (('TL', 'circle'), ('TR', 'square'), ('BR', 'circle'), ('BL', 'square'))],
        [d4cell('TL', 'square'), d4cell('TR', 'circle'), d4cell('BL', 'circle'), d4cell('BR', 'square')],
        d4cell('TL', 'circle'), 'A')

# D4 ⭐⭐⭐: star steps left -> centre -> right; shading alternates dark / white
xs, fs = [25, 50, 75, 25, 50], ['dark', 'white', 'dark', 'white', 'dark']
spuzzle('ar-d4', [[Item('star', x, 50, 20, f)] for x, f in zip(xs, fs)],
        [[Item('star', 75, 50, 20, 'dark')], [Item('star', 25, 50, 20, 'white')], [Item('star', 50, 50, 20, 'white')],
         [Item('star', 50, 50, 20, 'dark')]], [Item('star', 75, 50, 20, 'white')], 'E')

# D5 ⭐⭐⭐: flag turns 90° clockwise; shading hatch / white; dots 1 / 2 (three rules)
def d8cell(rot, f, n, flip=False):
    return [Item('flag', 50, 44, 26, f, rot=rot, flip=flip)] + dots(n, r=4.5, cy=88)
spuzzle('ar-d5', [d8cell(90 * i, ('hatch', 'white')[i % 2], (1, 2)[i % 2]) for i in range(4)],
        [d8cell(90, 'hatch', 1), d8cell(0, 'hatch', 1, flip=True), d8cell(0, 'white', 1), d8cell(0, 'hatch', 2)],
        d8cell(0, 'hatch', 1), 'C')

# ---------- AR Sprint: 12 in 7 min (smaller)
S = SPRINT
# S1: circle grows by the same step
spuzzle('ar-s01', [[Item('circle', r=r, fill='mid')] for r in (10, 16, 22, 28)],
        [[Item('circle', r=28, fill='mid')], [Item('circle', r=40, fill='mid')], [Item('circle', r=34, fill='light')],
         [Item('circle', r=22, fill='mid')]], [Item('circle', r=34, fill='mid')], 'C', S)
# S2: arrow turns 135° anticlockwise: 0, 225, 90, 315 -> 180
spuzzle('ar-s02', [[Item('arrow', fill='hatch', rot=r)] for r in (0, 225, 90, 315)],
        [[Item('arrow', fill='hatch', rot=r)] for r in (45, 0, 135, 270)], [Item('arrow', fill='hatch', rot=180)], 'A', S)
# S3: one more circle turns dark each step, clockwise from top left
POS4 = [(30, 30), (70, 30), (70, 70), (30, 70)]
def t3cell(darks, f='dark'):
    return [Item('circle', x, y, 15, f if i in darks else 'white') for i, (x, y) in enumerate(POS4)]
spuzzle('ar-s03', [t3cell(set(range(k))) for k in range(4)],
        [t3cell({0, 1, 2}), t3cell({0, 1, 2, 3}, 'light'), t3cell(set()), t3cell({0, 2})], t3cell({0, 1, 2, 3}), 'D', S)
# S4: dot jumps 3 places clockwise round the 8 edge positions: 0, 3, 6, 1 -> 4
def t4cell(p):
    x, y = EDGE8[p]
    return [Item('square', 50, 50, 22, 'light'), Item('dot', x, y, 7)]
spuzzle('ar-s04', [t4cell(p) for p in (0, 3, 6, 1)], [t4cell(p) for p in (2, 5, 6, 3)], t4cell(4), 'B', S)
# S5: each count = the two before added: 1, 1, 2, 3, 5 -> 8
spuzzle('ar-s05', [dots(n) for n in (1, 1, 2, 3, 5)], [dots(n) for n in (6, 7, 9, 13)], dots(8), 'E', S)
# S6: one more side each step
spuzzle('ar-s06', [[Item(k, fill='light')] for k in ('triangle', 'square', 'pentagon')],
        [[Item(k, fill='light')] for k in ('square', 'pentagon', 'octagon', 'star')], [Item('hexagon', fill='light')], 'A', S)
# S7: line turns 45° clockwise; dots count down 4, 3, 2, 1 -> vertical again, no dots
def d5cell(rot, n):
    return [Item('line', 50, 42, 26, rot=rot)] + dots(n, r=4.5, cy=84, per_row=4)
spuzzle('ar-s07', [d5cell(45 * i, 4 - i) for i in range(4)],
        [d5cell(0, 1), d5cell(90, 0), d5cell(45, 0), d5cell(135, 0)], d5cell(180, 0), 'C', S)
# S8: square shrinks by the same step; shading alternates dark / light
spuzzle('ar-s08', [[Item('square', r=r, fill=('dark', 'light')[i % 2])] for i, r in enumerate((34, 28, 22, 16))],
        [[Item('square', r=10, fill='light')], [Item('square', r=16, fill='dark')], [Item('square', r=10)],
         [Item('square', r=22, fill='dark')]], [Item('square', r=10, fill='dark')], 'E', S)
# S9: one more triangle each step; the group flips up / down
def tri(n, rot, fill='mid'):
    return dots(n, r=9, kind='triangle', fill=fill, gap=24, per_row=3, rot=rot)
spuzzle('ar-s09', [tri(n, (0, 180)[i % 2]) for i, n in enumerate((1, 2, 3, 4))],
        [tri(5, 180), tri(4, 0), tri(6, 0), tri(5, 0, 'light')], tri(5, 0), 'B', S)
# S10: triangle turns 90° clockwise; pattern cycles hatch -> dots -> cross
pat = ['hatch', 'dots', 'cross']
spuzzle('ar-s10', [[Item('triangle', fill=pat[i % 3], rot=90 * i, r=32)] for i in range(4)],
        [[Item('triangle', fill='hatch', rot=0, r=32)], [Item('triangle', fill='cross', rot=0, r=32)],
         [Item('triangle', fill='dots', rot=90, r=32)], [Item('triangle', fill='dots', rot=180, r=32)]],
        [Item('triangle', fill='dots', rot=0, r=32)], 'D', S)
# S11: chevron moves down one row (top, middle, bottom, repeat) and turns 90° anticlockwise
def x1cell(y, rot):
    return [Item('chevron', 50, y, 13, 'dark', rot=rot)]
spuzzle('ar-s11', [x1cell(y, r) for y, r in ((22, 0), (50, 270), (78, 180), (22, 90))],
        [x1cell(50, 180), x1cell(78, 0), x1cell(50, 90), x1cell(22, 0)], x1cell(50, 0), 'A', S)
# S12: dark dot moves clockwise round the corners, white ring anticlockwise
def x3cell(d, w):
    (dx, dy), (wx, wy) = CORNER[d], CORNER[w]
    return [Item('circle', wx, wy, 13, 'white'), Item('dot', dx, dy, 6)]
spuzzle('ar-s12', [x3cell(d, w) for d, w in (('TL', 'BR'), ('TR', 'TR'), ('BR', 'TL'), ('BL', 'BL'))],
        [x3cell('BR', 'TL'), x3cell('TL', 'TL'), x3cell('TR', 'BR'), x3cell('TL', 'BL')], x3cell('TL', 'BR'), 'C', S)

# =====================================================================================
# EXTENSION SHEET
# =====================================================================================
# G1 (Challenge): shape cycles every 3 (triangle, circle, square); shading every 2 (white, dark)
shapes = ['triangle', 'circle', 'square']
spuzzle('ar-g1', [[Item(shapes[i % 3], fill=('white', 'dark')[i % 2], r=26)] for i in range(5)],
        [[Item('square', fill='white', r=26)], [Item('triangle', fill='dark', r=26)],
         [Item('circle', fill='dark', r=26)], [Item('square', fill='light', r=26)]], [Item('square', fill='dark', r=26)], 'C')
# G2 (Challenge): the turn grows by 45° each step: +45, +90, +135, +180 -> 90
spuzzle('ar-g2', [[Item('chevron', fill='mid', rot=r)] for r in (0, 45, 135, 270)],
        [[Item('chevron', fill='mid', rot=r)] for r in (0, 180, 315, 225)], [Item('chevron', fill='mid', rot=90)], 'D')
# X1 (odd one out): dots = number of sides, except E
def oo(shape, n, r=34):
    return [Item(shape, 50, 50, r, 'white')] + dots(n, r=4, per_row=3, cy=60 if shape == 'triangle' else 50)
SIDES = {'triangle': 3, 'square': 4, 'pentagon': 5, 'diamond': 4, 'hexagon': 6}
opuzzle('ar-x1', [oo('triangle', 3), oo('square', 4), oo('pentagon', 5), oo('diamond', 4), oo('hexagon', 5)], 'E',
        lambda f: SIDES[f[0].kind] == len(f) - 1)
# X2: dark dot moves 1 place clockwise round the edge; white ring moves 2 places anticlockwise
def x2cell(d, w):
    (dx, dy), (wx, wy) = EDGE8[d], EDGE8[w]
    return [Item('circle', wx, wy, 11, 'white'), Item('dot', dx, dy, 6)]
spuzzle('ar-x2', [x2cell(d, w) for d, w in ((0, 4), (1, 2), (2, 0), (3, 6))],
        [x2cell(4, 6), x2cell(5, 4), x2cell(4, 2), x2cell(0, 4)], x2cell(4, 4), 'A')
# X3: the jump grows: 1, 2, 4, 7, 11 dots (+1, +2, +3, +4) -> 16
spuzzle('ar-x3', [dots(n, r=4.5, gap=13) for n in (1, 2, 4, 7, 11)],
        [dots(n, r=4.5, gap=13) for n in (14, 15, 18, 22)], dots(16, r=4.5, gap=13), 'B')

# =====================================================================================
# HOME SET sprint (11, smaller)
# =====================================================================================
h1 = [[Item('square', fill=f, rot=r, r=30)] for r, f in ((0, 'white'), (45, 'light'), (0, 'dark'), (45, 'white'))]
spuzzle('ar-h1', h1, [[Item('square', fill='light', rot=45, r=30)], [Item('square', fill='white', rot=0, r=30)],
                      [Item('square', fill='dark', rot=0, r=30)], [Item('square', fill='dark', rot=45, r=30)]],
        [Item('square', fill='light', rot=0, r=30)], 'B', S)
spuzzle('ar-h2', [dots(n) for n in (9, 7, 5, 3)], [dots(n) for n in (2, 0, 3, 4)], dots(1), 'D', S)
spuzzle('ar-h3', [[Item('semicircle', fill='hatch', rot=r)] for r in (0, 90, 180, 270)],
        [[Item('semicircle', fill='hatch', rot=r)] for r in (90, 180, 270, 45)], [Item('semicircle', fill='hatch', rot=0)], 'A', S)
def h4cell(sq_left, sq_fill, c_fill='light'):
    sx, cx = (28, 72) if sq_left else (72, 28)
    return [Item('square', sx, 50, 19, sq_fill), Item('circle', cx, 50, 15, c_fill)]
spuzzle('ar-h4', [h4cell(i % 2 == 0, ('dark', 'white')[i % 2]) for i in range(4)],
        [h4cell(True, 'white'), h4cell(False, 'dark'), h4cell(False, 'white'), h4cell(True, 'dark', 'dark')],
        h4cell(True, 'dark'), 'D', S)
spuzzle('ar-h5', [[Item('L', fill='mid', rot=r)] for r in (0, 270, 180, 90)],
        [[Item('L', fill='mid', rot=90)], [Item('L', fill='mid', rot=0, flip=True)], [Item('L', fill='mid', rot=180)],
         [Item('L', fill='mid', rot=270)]], [Item('L', fill='mid', rot=0)], 'E', S)
def spokes(n):
    return [Item('line', 50, 50, 32, rot=180 * k / n) for k in range(n)]
spuzzle('ar-h6', [spokes(n) for n in (1, 2, 3, 4)], [spokes(4), spokes(6), [Item('star', fill='white', r=32)], spokes(3)],
        spokes(5), 'C', S)
def h7cell(p, f):
    x, y = EDGE8[p]
    return [Item('triangle', 50, 54, 22, f), Item('dot', x, y, 7)]
spuzzle('ar-h7', [h7cell(p, ('light', 'dark')[i % 2]) for i, p in enumerate((0, 2, 4, 6))],
        [h7cell(0, 'dark'), h7cell(6, 'light'), h7cell(2, 'light'), h7cell(7, 'light')], h7cell(0, 'light'), 'E', S)
spuzzle('ar-h8', [[Item('arrow', fill='light', r=r, rot=rot)] for r, rot in ((16, 0), (22, 90), (28, 180), (34, 270))],
        [[Item('arrow', fill='light', r=34, rot=0)], [Item('arrow', fill='light', r=40, rot=90)],
         [Item('arrow', fill='light', r=40, rot=180)], [Item('arrow', fill='light', r=28, rot=0)]],
        [Item('arrow', fill='light', r=40, rot=0)], 'C', S)
# H9 (odd one out, re-test of the diagnostic): the dots sit inside the shape, except in A
def h9fig(shape, inside=True):
    n = SIDES[shape]
    d = dots(n, r=4, per_row=3, cy=58 if shape == 'triangle' else 50) if inside else \
        [Item('dot', 50 - (n - 1) * 5 + 10 * k, 92, 4) for k in range(n)]
    return [Item(shape, 50, 50 if inside else 44, 30 if inside else 26, 'light')] + d
opuzzle('ar-h9', [h9fig('square', False), h9fig('triangle'), h9fig('hexagon'), h9fig('square'), h9fig('pentagon')],
        'A', lambda f: all(abs(i.y - f[0].y) < 20 for i in f[1:]))
# H10 (analogy, re-test of the diagnostic): the outer and inner shapes swap; the inner one stays dark
apuzzle('ar-h10', [Item('square', r=36), Item('circle', r=14, fill='dark')],
        [Item('circle', r=36), Item('square', r=14, fill='dark')],
        [Item('triangle', r=36), Item('hexagon', r=12, fill='dark')],
        [Item('hexagon', r=36), Item('triangle', r=14, fill='dark')],
        [[Item('hexagon', r=36), Item('triangle', r=14)],
         [Item('triangle', r=36), Item('hexagon', r=12)],
         [Item('hexagon', r=36), Item('triangle', r=14, fill='dark', rot=180)],
         [Item('hexagon', r=36), Item('hexagon', r=14, fill='dark')]], 'B')
# H11: one more dot each step AND the frame alternates circle / square
def h11(n, k):
    return [Item(k, r=40)] + dots(n, r=4.5, gap=13, per_row=3)
spuzzle('ar-h11', [h11(n, ('circle', 'square')[i % 2]) for i, n in enumerate((2, 3, 4, 5))],
        [h11(6, 'square'), h11(5, 'circle'), h11(7, 'circle'), h11(6, 'hexagon')], h11(6, 'circle'), 'A', S)

for k, v in ANSWERS.items():
    print(k, v)
