"""Session 8 abstract-reasoning diagrams (timed mixed set B, traps clinic, home set, extension;
revised Dec 2026: AR bank for the Extension Sheet and an 11-puzzle home sprint).
Run from the repo root:
    python3 worksheets/gate/session-08/diagrams/make.py
Every multiple-choice puzzle asserts that its intended answer is the only matching option
(check_unique from tools/gate_ar.py); odd-one-out puzzles assert their rule in code below.
The ANSWERS printed at the end must match answers.md.

Layout: to fit 20 timed puzzles in the page cap, this script draws each puzzle on ONE compact row
(question on the left, a divider, options A-E on the right) with its own helpers (seq_row,
matrix_row, analogy_row, mirror_row). The drawing primitives come from gate_ar.py unchanged.
"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import Item, cell, svg, save, check_unique, same, odd_one_out, LETTERS, INK  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}

CORNER = {'TL': (25, 25), 'TR': (75, 25), 'BR': (75, 75), 'BL': (25, 75)}
EDGE8 = [(16, 16), (50, 16), (84, 16), (84, 50), (84, 84), (50, 84), (16, 84), (16, 50)]  # clockwise from TL


def dots(n, r=5.5, fill='dark', cx=50, cy=50, per_row=None, gap=16):
    if n == 0:
        return []
    per_row = per_row or (n if n <= 4 else (3 if n <= 9 else 4))
    rows = [min(per_row, n - i) for i in range(0, n, per_row)]
    out = []
    y0 = cy - (len(rows) - 1) * gap / 2
    for ri, k in enumerate(rows):
        x0 = cx - (k - 1) * gap / 2
        for j in range(k):
            out.append(Item('dot', x0 + j * gap, y0 + ri * gap, r, fill))
    return out


# ---------------------------------------------------------------- compact one-row layouts
def _options(options, x0, y, size, gap=12):
    return '\n'.join(cell(o, x0 + i * (size + gap), y, size, label=LETTERS[i]) for i, o in enumerate(options)), \
        5 * size + 4 * gap


def _divider(x, y1, y2):
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="#bdbdbd" stroke-width="1.5"/>'


def seq_row(frames, options, size=64):
    gap = 8
    body = []
    x = 12
    for f in frames:
        body.append(cell(f, x, 8, size))
        x += size + gap
    body.append(cell(None, x, 8, size, qmark=True))
    x += size + 22
    body.append(_divider(x - 11, 4, size + 30))
    row, w = _options(options, x, 8, size)
    body.append(row)
    return svg(x + w + 12, size + 36, '\n'.join(body))


def matrix_row(grid, options, size=54, osize=64):
    body = []
    rows, cols = len(grid), len(grid[0])
    for r in range(rows):
        for c in range(cols):
            g = grid[r][c]
            body.append(cell(g, 12 + c * size, 8 + r * size, size, qmark=g is None))
    x = 12 + cols * size + 26
    h = rows * size + 16
    body.append(_divider(x - 13, 4, h))
    oy = (h - osize) / 2 - 8
    row, w = _options(options, x, oy, osize)
    body.append(row)
    return svg(x + w + 12, h, '\n'.join(body))


def analogy_row(a, b, c, options, size=64):
    body = [cell(a, 12, 8, size)]
    x = 12 + size
    body.append(f'<text x="{x + 12}" y="{8 + size / 2 + 6}" text-anchor="middle" font-size="18" fill="{INK}">→</text>')
    x += 24
    body.append(cell(b, x, 8, size))
    x += size
    body.append(f'<text x="{x + 20}" y="{8 + size / 2 + 5}" text-anchor="middle" font-size="14" font-weight="700" fill="{INK}">as</text>')
    x += 40
    body.append(cell(c, x, 8, size))
    x += size
    body.append(f'<text x="{x + 12}" y="{8 + size / 2 + 6}" text-anchor="middle" font-size="18" fill="{INK}">→</text>')
    x += 24
    body.append(cell(None, x, 8, size, qmark=True))
    x += size + 22
    body.append(_divider(x - 11, 4, size + 30))
    row, w = _options(options, x, 8, size)
    body.append(row)
    return svg(x + w + 12, size + 36, '\n'.join(body))


def mirror_row(fig, options, size=64):
    """A figure with a dashed vertical mirror line on its right, then options."""
    body = [cell(fig, 12, 8, size)]
    mx = 12 + size + 12
    body.append(f'<line x1="{mx}" y1="2" x2="{mx}" y2="{size + 14}" stroke="{INK}" stroke-width="2" stroke-dasharray="5 4"/>')
    body.append(f'<text x="{mx}" y="{size + 30}" text-anchor="middle" font-size="12" fill="{INK}">mirror</text>')
    x = mx + 34
    body.append(_divider(x - 11, 4, size + 30))
    row, w = _options(options, x, 8, size)
    body.append(row)
    return svg(x + w + 12, size + 36, '\n'.join(body))


def ooo_row(figs):
    return odd_one_out(figs, size=64)


def put(name, text, letter):
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), text)


def seq(name, frames, options, answer, letter):
    check_unique(answer, options, letter)
    put(name, seq_row(frames, options), letter)


def mat(name, grid, options, answer, letter):
    check_unique(answer, options, letter)
    put(name, matrix_row(grid, options), letter)


def ana(name, a, b, c, options, answer, letter):
    check_unique(answer, options, letter)
    put(name, analogy_row(a, b, c, options), letter)


def ooo(name, figs, letter, rule):
    """rule(i) -> True if figure i obeys the shared rule; exactly the expected letter must fail."""
    fails = [LETTERS[i] for i in range(5) if not rule(i)]
    assert fails == [letter], f'{name}: expected only {letter} to break the rule, got {fails}'
    sigs = [repr(sorted(map(repr, f))) for f in figs]
    assert len(set(sigs)) == 5
    put(name, ooo_row(figs), letter)


def a(kind, fill='white', rot=0, r=28, x=50, y=50, flip=False):
    return Item(kind, x, y, r, fill, rot=rot, flip=flip)


# ================================================================ Traps lesson: 1R example
# arrow turns 90° clockwise; shading alternates dark / white -> upright, dark
L = [[a('arrow', f, r)] for r, f in ((0, 'dark'), (90, 'white'), (180, 'dark'), (270, 'white'))]
Lo = [[a('arrow', 'white', 0)], [a('arrow', 'dark', 90)], [a('arrow', 'dark', 0)], [a('arrow', 'dark', 270)], [a('arrow', 'hatch', 0)]]
seq('ar-lesson', L, Lo, [a('arrow', 'dark', 0)], 'C')

# ================================================================ Set 3: 20 timed puzzles
# A1 series: arrow turns 45° clockwise -> 180°
seq('ar-a01', [[a('arrow', 'hatch', r)] for r in (0, 45, 90, 135)],
    [[a('arrow', 'hatch', r)] for r in (135, 225, 0, 180, 270)], [a('arrow', 'hatch', 180)], 'D')

# A2 series: dots go up by 2: 1, 3, 5, 7 -> 9
seq('ar-a02', [dots(n) for n in (1, 3, 5, 7)], [dots(n) for n in (8, 9, 10, 11, 6)], dots(9), 'B')

# A3 matrix: each shape once per row and column; shading fixed by column (white, dotted, dark)
SH = ['circle', 'square', 'triangle']
A3rows = [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
CF = ['white', 'dots', 'dark']
g3 = [[[a(SH[A3rows[r][c]], CF[c], r=30)] for c in range(3)] for r in range(3)]
g3[2][2] = None
a3 = [a('square', 'dark', r=30)]
mat('ar-a03', g3, [[a('square', 'dots', r=30)], [a('triangle', 'dark', r=30)], [a('circle', 'dark', r=30)],
                   [a('square', 'white', r=30)], a3], a3, 'E')

# A4 odd one out: four are the same flag turned; A is a mirror image
f4 = [[a('flag', 'mid', 0, flip=True)], [a('flag', 'mid', 0)], [a('flag', 'mid', 90)], [a('flag', 'mid', 180)], [a('flag', 'mid', 270)]]
ooo('ar-a04', f4, 'A', lambda i: any(same(f4[i], [a('flag', 'mid', t)]) for t in range(0, 360, 15)))

# A5 analogy: large white -> small dark, same shape and direction
ana('ar-a05', [a('square', 'white', r=34)], [a('square', 'dark', r=16)], [a('triangle', 'white', r=34)],
    [[a('triangle', 'dark', r=34)], [a('triangle', 'white', r=16)], [a('triangle', 'dark', r=16)],
     [a('square', 'dark', r=16)], [a('triangle', 'dark', 180, r=16)]], [a('triangle', 'dark', r=16)], 'C')

# A6 series (2 rules): triangle turns 180°; shading cycles light -> dark -> hatch
A6 = [(0, 'light'), (180, 'dark'), (0, 'hatch'), (180, 'light')]
seq('ar-a06', [[a('triangle', f, r)] for r, f in A6],
    [[a('triangle', 'dark', 180)], [a('triangle', 'hatch', 0)], [a('triangle', 'light', 0)],
     [a('triangle', 'hatch', 180)], [a('triangle', 'dark', 0)]], [a('triangle', 'dark', 0)], 'E')

# A7 matrix: shape fixed by row (circle, square, hexagon); dots = 1, 2, 3 by column
RS = ['circle', 'square', 'hexagon']
def a7(shape, n):
    return [a(shape, 'white', r=36)] + dots(n, r=6, gap=18)
g7 = [[a7(RS[r], c + 1) for c in range(3)] for r in range(3)]
g7[2][2] = None
mat('ar-a07', g7, [a7('hexagon', 3), a7('hexagon', 2), a7('square', 3), a7('pentagon', 3), a7('hexagon', 4)],
    a7('hexagon', 3), 'A')

# A8 series (3 rules): arrow turns 90° clockwise; shading dark/white; dots 1, 2, 3, 4 -> 5
def a8(rot, f, n):
    return [a('arrow', f, rot, r=24, y=40)] + dots(n, r=4.5, cy=86, per_row=5, gap=12)
seq('ar-a08', [a8(90 * i, ('dark', 'white')[i % 2], i + 1) for i in range(4)],
    [a8(0, 'dark', 4), a8(0, 'white', 5), a8(90, 'dark', 5), a8(0, 'dark', 5), a8(180, 'dark', 5)], a8(0, 'dark', 5), 'D')

# A9 mirror: reflect in a vertical mirror line
fig9 = [a('flag', 'hatch', 0, r=30), Item('dot', 80, 80, 7)]
m9 = [a('flag', 'hatch', 0, r=30, flip=True), Item('dot', 20, 80, 7)]
o9 = [fig9, m9, [a('flag', 'hatch', 180, r=30), Item('dot', 20, 20, 7)],
      [a('flag', 'hatch', 0, r=30, flip=True), Item('dot', 80, 80, 7)],
      [a('flag', 'hatch', 180, r=30, flip=True), Item('dot', 80, 20, 7)]]  # E = top-bottom mirror
check_unique(m9, o9, 'B')
put('ar-a09', mirror_row(fig9, o9), 'B')

# A10 series (2 rules): small square moves clockwise round the corners and grows each step
def a10(c, r, f='light'):
    x, y = CORNER[c]
    return [a('square', f, r=r, x=x, y=y)]
seq('ar-a10', [a10(c, r) for c, r in (('TL', 10), ('TR', 13), ('BR', 16), ('BL', 19))],
    [a10('TL', 19), a10('TR', 22), a10('TL', 22), a10('BL', 22), a10('TL', 22, 'dark')], a10('TL', 22), 'C')

# A11 analogy: turn 90° clockwise and swap dark <-> white
ana('ar-a11', [a('arrow', 'dark', 0)], [a('arrow', 'white', 90)], [a('chevron', 'white', 0)],
    [[a('chevron', 'dark', 90)], [a('chevron', 'white', 90)], [a('chevron', 'dark', 270)],
     [a('chevron', 'dark', 0)], [a('arrow', 'dark', 90)]], [a('chevron', 'dark', 90)], 'A')

# A12 matrix (3 rules): size by row; turn by column (0, 90, 180); shading once per row and column
SZ = [16, 22, 30]
SHD = [['white', 'hatch', 'dark'], ['hatch', 'dark', 'white'], ['dark', 'white', 'hatch']]
g12 = [[[a('arrow', SHD[r][c], 90 * c, r=SZ[r])] for c in range(3)] for r in range(3)]
g12[2][2] = None
a12 = [a('arrow', 'hatch', 180, r=30)]
mat('ar-a12', g12, [[a('arrow', 'dark', 180, r=30)], [a('arrow', 'hatch', 180, r=22)], [a('arrow', 'hatch', 90, r=30)],
                    [a('arrow', 'hatch', 0, r=30)], a12], a12, 'E')

# A13 odd one out: the inner shape has ONE fewer side than the outer shape, except D (8 vs 6)
SIDES = {'triangle': 3, 'square': 4, 'diamond': 4, 'pentagon': 5, 'hexagon': 6, 'octagon': 8}
p13 = [('pentagon', 'square', 'light'), ('square', 'triangle', 'dark'), ('hexagon', 'pentagon', 'hatch'),
       ('octagon', 'hexagon', 'light'), ('diamond', 'triangle', 'dark')]
f13 = [[a(o, 'white', r=40), a(i, f, r=17)] for o, i, f in p13]
ooo('ar-a13', f13, 'D', lambda k: SIDES[p13[k][0]] - SIDES[p13[k][1]] == 1)

# A14 series (2 rules): in a 2x2 grid the dark cell moves clockwise, the ring moves anticlockwise
Q4 = [(30, 30), (70, 30), (70, 70), (30, 70)]  # TL TR BR BL
def a14(dk, ring):
    out = [Item('square', x, y, 25, 'dark' if k == dk else 'white') for k, (x, y) in enumerate(Q4)]
    out.append(Item('circle', Q4[ring][0], Q4[ring][1], 9, 'white'))
    return out
fr14 = [a14(d, r) for d, r in ((1, 3), (2, 2), (3, 1), (0, 0))]
seq('ar-a14', fr14, [a14(1, 1), a14(2, 3), a14(1, 3), a14(0, 3), a14(1, 2)], a14(1, 3), 'C')

# A15 analogy: number of dots -> shape with that many sides
ana('ar-a15', dots(4), [a('square', 'white', r=32)], dots(6),
    [[a('pentagon', 'white', r=32)], [a('hexagon', 'white', r=32)], [a('star', 'white', r=32)],
     [a('octagon', 'white', r=32)], [a('triangle', 'white', r=32)]], [a('hexagon', 'white', r=32)], 'B')

# A16 series (3 rules): chevron moves down a row; turns 90° anticlockwise; shading dark / white
def a16(y, rot, f):
    return [a('chevron', f, rot, r=15, y=y)]
fr16 = [a16(y, r, f) for y, r, f in ((20, 0, 'dark'), (50, 270, 'white'), (80, 180, 'dark'), (20, 90, 'white'))]
seq('ar-a16', fr16, [a16(50, 0, 'white'), a16(80, 0, 'dark'), a16(50, 90, 'dark'), a16(50, 0, 'dark'), a16(20, 0, 'dark')],
    a16(50, 0, 'dark'), 'D')

# A17 matrix (overlay): column 3 = column 1 + column 2 drawn together
V, H = Item('line', 50, 50, 32, rot=0), Item('line', 50, 50, 32, rot=90)
D1, D2 = Item('line', 50, 50, 32, rot=45), Item('line', 50, 50, 32, rot=135)
C17, P17 = Item('circle', 50, 50, 30, 'white'), Item('dot', 50, 50, 7)
g17 = [[[V], [H], [V, H]], [[C17], [P17], [C17, P17]], [[D1], [D2], None]]
mat('ar-a17', g17, [[D1, D2], [D1], [V, H, D1, D2], [V, H], [C17, D1, D2]], [D1, D2], 'A')

# A18 odd one out: the arrow points at the dot, except C (points away)
DIR = {0: (50, 12), 90: (88, 50), 180: (50, 88), 270: (12, 50), 45: (84, 16)}
p18 = [(0, 0), (90, 90), (180, 0), (270, 270), (45, 45)]  # (arrow direction, dot direction)
f18 = [[a('arrow', 'light', ar, r=22), Item('dot', *DIR[d], 7)] for ar, d in p18]
ooo('ar-a18', f18, 'C', lambda k: p18[k][0] == p18[k][1])

# A19 series (3 rules): dot jumps 2 places clockwise round the edge; triangle turns 90° clockwise;
# triangle shading cycles white -> hatched -> dark
def a19(p, rot, f):
    x, y = EDGE8[p]
    return [a('triangle', f, rot, r=22), Item('dot', x, y, 6.5)]
fr19 = [a19(2 * i, 90 * i, ('white', 'hatch', 'dark')[i % 3]) for i in range(4)]
seq('ar-a19', fr19, [a19(0, 0, 'dark'), a19(1, 0, 'hatch'), a19(0, 90, 'hatch'), a19(0, 0, 'white'), a19(0, 0, 'hatch')],
    a19(0, 0, 'hatch'), 'E')

# A20 matrix (3 rules): number of shapes = column (1, 2, 3); shape type once per row and column;
# shading once per row and column (a different arrangement)
T20 = [['circle', 'square', 'triangle'], ['triangle', 'circle', 'square'], ['square', 'triangle', 'circle']]
F20 = [['white', 'dark', 'hatch'], ['dark', 'hatch', 'white'], ['hatch', 'white', 'dark']]
POS = {1: [(50, 50)], 2: [(30, 50), (70, 50)], 3: [(50, 27), (27, 70), (73, 70)]}
def a20(shape, n, f):
    return [a(shape, f, r=15, x=x, y=y) for x, y in POS[n]]
g20 = [[a20(T20[r][c], c + 1, F20[r][c]) for c in range(3)] for r in range(3)]
g20[2][2] = None
mat('ar-a20', g20, [a20('circle', 3, 'hatch'), a20('circle', 3, 'dark'), a20('circle', 2, 'dark'),
                    a20('square', 3, 'dark'), a20('triangle', 3, 'dark')], a20('circle', 3, 'dark'), 'B')

# ================================================================ Traps clinic T7
# star steps left -> centre -> right; shading cycles light -> dark -> hatch; dots above alternate 1, 2
def t7(x, f, n):
    return [a('star', f, r=17, x=x, y=60)] + dots(n, r=4.5, cy=18, cx=50)
fr7 = [t7(x, f, n) for x, f, n in ((25, 'light', 1), (50, 'dark', 2), (75, 'hatch', 1), (25, 'light', 2))]
seq('ar-t7', fr7, [t7(50, 'light', 1), t7(75, 'dark', 1), t7(50, 'dark', 2), t7(50, 'dark', 1), t7(25, 'dark', 1)],
    t7(50, 'dark', 1), 'D')

# ================================================================ Home set (8 timed)
# H1 series: semicircle turns 90° clockwise; shading dark / white
seq('ar-h1', [[a('semicircle', f, r)] for r, f in ((0, 'dark'), (90, 'white'), (180, 'dark'), (270, 'white'))],
    [[a('semicircle', 'white', 0)], [a('semicircle', 'dark', 90)], [a('semicircle', 'dark', 0)],
     [a('semicircle', 'dark', 180)], [a('semicircle', 'dark', 270)]], [a('semicircle', 'dark', 0)], 'C')

# H2 matrix: shape by row; shading by column (light, hatch, dark)
HS, HF = ['triangle', 'circle', 'pentagon'], ['light', 'hatch', 'dark']
gh2 = [[[a(HS[r], HF[c], r=30)] for c in range(3)] for r in range(3)]
gh2[2][2] = None
mat('ar-h2', gh2, [[a('pentagon', 'dark', r=30)], [a('pentagon', 'hatch', r=30)], [a('hexagon', 'dark', r=30)],
                   [a('circle', 'dark', r=30)], [a('pentagon', 'light', r=30)]], [a('pentagon', 'dark', r=30)], 'A')

# H3 odd one out: sides + dots = 8, except D (6 + 3 = 9)
p3 = [('triangle', 5), ('square', 4), ('pentagon', 3), ('hexagon', 3), ('diamond', 4)]
def h3(shape, n):
    return [a(shape, 'white', r=40)] + dots(n, r=4, cy=58 if shape == 'triangle' else 50, gap=12)
fh3 = [h3(s, n) for s, n in p3]
ooo('ar-h3', fh3, 'D', lambda k: SIDES[p3[k][0]] + p3[k][1] == 8)

# H4 analogy: turn 180°
ana('ar-h4', [a('flag', 'mid', 0)], [a('flag', 'mid', 180)], [a('L', 'light', 0)],
    [[a('L', 'light', 0, flip=True)], [a('L', 'light', 180)], [a('L', 'light', 90)], [a('flag', 'mid', 180)], [a('L', 'light', 0)]],
    [a('L', 'light', 180)], 'B')

# H5 series: dots go up by 3: 1, 4, 7, 10 -> 13
seq('ar-h5', [dots(n, gap=14, r=5) for n in (1, 4, 7, 10)], [dots(n, gap=14, r=5) for n in (11, 12, 14, 16, 13)],
    dots(13, gap=14, r=5), 'E')

# H6 series: arrow turns 135° clockwise: 0, 135, 270, 45 -> 180
seq('ar-h6', [[a('arrow', 'dark', r)] for r in (0, 135, 270, 45)],
    [[a('arrow', 'dark', r)] for r in (225, 90, 315, 180, 0)], [a('arrow', 'dark', 180)], 'D')

# H7 series (3 rules): circle steps left -> centre -> right; grows; shading dark / white
def h7(x, r, f):
    return [a('circle', f, r=r, x=x)]
seq('ar-h7', [h7(x, r, f) for x, r, f in ((25, 10, 'dark'), (50, 13, 'white'), (75, 16, 'dark'), (25, 19, 'white'))],
    [h7(50, 22, 'dark'), h7(50, 22, 'white'), h7(75, 22, 'dark'), h7(50, 19, 'dark'), h7(25, 22, 'dark')], h7(50, 22, 'dark'), 'A')

# H8 matrix (overlay): column 3 = column 1 + column 2
SQ, DG = Item('square', 50, 50, 34, 'white'), Item('line', 50, 50, 37, rot=45)
CI, VL = Item('circle', 50, 50, 30, 'white'), Item('line', 50, 50, 30, rot=0)
TR, DT = Item('triangle', 50, 55, 36, 'white'), Item('dot', 50, 62, 7)
gh8 = [[[SQ], [DG], [SQ, DG]], [[CI], [VL], [CI, VL]], [[TR], [DT], None]]
mat('ar-h8', gh8, [[TR], [DT], [TR, DT], [TR, DT, Item('line', 50, 50, 30, rot=0)], [Item('square', 50, 50, 34, 'white'), DT]],
    [TR, DT], 'C')

# ================================================================ Extension sheet
# X6 analogy (3 changes): turn 180°, dark -> light, large -> small
ana('ar-x6', [a('triangle', 'dark', 0, r=34)], [a('triangle', 'light', 180, r=18)], [a('arrow', 'dark', 0, r=34)],
    [[a('arrow', 'dark', 180, r=18)], [a('arrow', 'light', 180, r=18)], [a('arrow', 'light', 0, r=18)],
     [a('arrow', 'light', 180, r=34)], [a('triangle', 'light', 180, r=18)]], [a('arrow', 'light', 180, r=18)], 'B')

# X7 series: dot moves 1 corner clockwise; hatched square jumps 2 corners (BR, TL, BR, TL -> BR)
def x7(d, s):
    (dx, dy), (sx, sy) = CORNER[d], CORNER[s]
    return [a('square', 'hatch', r=14, x=sx, y=sy), Item('dot', dx, dy, 7)]
seq('ar-x7', [x7(d, s) for d, s in (('TL', 'BR'), ('TR', 'TL'), ('BR', 'BR'), ('BL', 'TL'))],
    [x7('TL', 'TL'), x7('TR', 'BR'), x7('BL', 'BR'), x7('BR', 'TL'), x7('TL', 'BR')], x7('TL', 'BR'), 'E')

# X8 odd one out: the dark shape has more sides than the white shape, except A
p8 = [('triangle', 'square'), ('pentagon', 'square'), ('hexagon', 'triangle'), ('square', 'triangle'), ('octagon', 'pentagon')]
f8 = [[a(dk, 'dark', r=19, x=30), a(wh, 'white', r=19, x=72)] for dk, wh in p8]
ooo('ar-x8', f8, 'A', lambda k: SIDES[p8[k][0]] > SIDES[p8[k][1]])

# ================================================================ Revised Dec 2026: helpers for the new banks
def turn(items, rot):
    """Rotate a composite figure clockwise by rot (multiple of 90) about the cell centre."""
    out = []
    for it in items:
        x, y = it.x, it.y
        for _ in range(int(rot // 90) % 4):
            x, y = 100 - y, x
        out.append(Item(it.kind, x, y, it.r, it.fill, (it.rot + rot) % 360, it.flip, it.stroke, it.label))
    return out


def mirror(items):
    """Reflect a composite figure in a vertical mirror line through the cell centre."""
    return [Item(it.kind, 100 - it.x, it.y, it.r, it.fill, -it.rot % 360, not it.flip, it.stroke, it.label) for it in items]


def flip_tb(items):
    """Reflect a composite figure in a horizontal mirror line (top to bottom)."""
    return [Item(it.kind, it.x, 100 - it.y, it.r, it.fill, (180 - it.rot) % 360, not it.flip, it.stroke, it.label) for it in items]


def xor(p, q):
    """Overlay in which marks that appear in both figures cancel out."""
    return [i for i in p if not any(same([i], [j]) for j in q)] + [j for j in q if not any(same([j], [i]) for i in p)]


# X9 matrix (3 rules): shape by row; number = column (1, 2, 3); shading once per row and column
K9 = ['triangle', 'square', 'circle']
F9 = [['white', 'dark', 'hatch'], ['hatch', 'white', 'dark'], ['dark', 'hatch', 'white']]
g9 = [[a20(K9[r], c + 1, F9[r][c]) for c in range(3)] for r in range(3)]
ax9 = g9[2][2]
g9[2][2] = None
mat('ar-x9', g9, [a20('circle', 2, 'white'), a20('square', 3, 'white'), ax9, a20('circle', 3, 'dark'),
                  a20('triangle', 3, 'white')], ax9, 'C')

# X10 mirror: reflect a three-part figure in the dashed vertical mirror line
fx10 = [a('L', 'hatch', 0, r=24, x=42, y=52), Item('dot', 80, 20, 6.5), a('triangle', 'dark', 90, r=9, x=80, y=80)]
mx10 = mirror(fx10)
ox10 = [fx10, turn(fx10, 180), flip_tb(fx10), mx10, mirror(fx10[:1]) + fx10[1:]]
check_unique(mx10, ox10, 'D')
put('ar-x10', mirror_row(fx10, ox10), 'D')

# X11 series (3 rules): corner triangle moves anticlockwise round the corners; it alternates dark / white;
# dots in the centre go up by 1
CN = {'TL': (20, 20), 'TR': (80, 20), 'BR': (80, 80), 'BL': (20, 80)}
def x11(c, f, n):
    x, y = CN[c]
    return [a('triangle', f, r=10, x=x, y=y)] + dots(n, r=4.5, gap=13)
seq('ar-x11', [x11(c, f, n) for c, f, n in (('TL', 'dark', 1), ('BL', 'white', 2), ('BR', 'dark', 3), ('TR', 'white', 4))],
    [x11('TL', 'dark', 5), x11('TL', 'white', 5), x11('TR', 'dark', 5), x11('TL', 'dark', 4), x11('BL', 'dark', 5)],
    x11('TL', 'dark', 5), 'A')

# X12 odd one out: the number of dots equals the number of sides, except E (octagon, 7 dots)
p12 = [('triangle', 3), ('square', 4), ('pentagon', 5), ('hexagon', 6), ('octagon', 7)]
f12 = [[a(k, 'white', r=42, y=54 if k == 'triangle' else 50)] + dots(n, r=4, cy=60 if k == 'triangle' else 50, gap=12)
       for k, n in p12]
ooo('ar-x12', f12, 'E', lambda k: SIDES[p12[k][0]] == p12[k][1])

# X13 analogy (2 changes): turn 90 deg clockwise AND the corner dot jumps to the opposite corner
def x13(kind, f, rot, corner):
    x, y = CORNER[corner]
    return [a(kind, f, rot, r=22), Item('dot', x + (-10 if x < 50 else 10), y + (-10 if y < 50 else 10), 6.5)]
ax13 = x13('chevron', 'hatch', 90, 'BL')
ana('ar-x13', x13('arrow', 'white', 0, 'TL'), x13('arrow', 'white', 90, 'BR'), x13('chevron', 'hatch', 0, 'TR'),
    [x13('chevron', 'hatch', 90, 'TR'), x13('chevron', 'hatch', 270, 'BL'), ax13, x13('chevron', 'hatch', 0, 'BL'),
     x13('chevron', 'dark', 90, 'BL')], ax13, 'C')

# H9 mirror (home): reflect a flag-and-square figure in the dashed vertical mirror line
fh9 = [a('flag', 'light', 0, r=26, x=36, y=50), a('square', 'dark', 0, r=8, x=80, y=78), Item('dot', 78, 22, 6)]
mh9 = mirror(fh9)
oh9 = [turn(fh9, 180), mh9, fh9, mirror(fh9[:1]) + fh9[1:], flip_tb(fh9)]
check_unique(mh9, oh9, 'B')
put('ar-h9', mirror_row(fh9, oh9), 'B')

# H10 matrix (cancel overlay): column 3 = columns 1 and 2 overlaid; lines in both boxes disappear
Tl, Bl = Item('line', 50, 18, 30, rot=90), Item('line', 50, 82, 30, rot=90)
Ll, Rl = Item('line', 18, 50, 30, rot=0), Item('line', 82, 50, 30, rot=0)
Dg = Item('line', 50, 50, 30, rot=135)
rh10 = [([Tl, Ll], [Ll, Rl]), ([Dg, Bl], [Bl, Tl]), ([Ll, Rl, Dg], [Rl, Tl, Dg])]
gh10 = [[p, q, xor(p, q)] for p, q in rh10]
ah10 = gh10[2][2]
assert same(ah10, [Ll, Tl])
gh10[2][2] = None
mat('ar-h10', gh10, [[Ll, Rl, Dg, Tl], [Rl, Dg], [Ll], [Ll, Tl, Bl], ah10], ah10, 'E')

# H11 analogy (2 changes): one more side AND white -> dark
ana('ar-h11', [a('square', 'white', r=30)], [a('pentagon', 'dark', r=30)], [a('triangle', 'white', r=30, y=54)],
    [[a('square', 'white', r=30)], [a('square', 'dark', r=30)], [a('triangle', 'dark', r=30, y=54)],
     [a('pentagon', 'dark', r=30)], [a('square', 'hatch', r=30)]], [a('square', 'dark', r=30)], 'B')

for k, v in ANSWERS.items():
    print(k, v)
