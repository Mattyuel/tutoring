"""Session 5 abstract-reasoning diagrams: two-rule matrices, overlays (adding and subtracting) and
counting elements. Run from the repo root:
    python3 worksheets/gate/session-05/diagrams/make.py
Every puzzle calls check_unique (tools/gate_ar.py): the intended answer is the ONLY matching option
and no two options look alike. Overlay puzzles are built from sets of named line segments, so the
rule (union, "shared lines cancel", subtraction, rotation) is computed in code, not drawn by hand.
The ANSWERS printed at the end must match answers.md.
"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import (Item, sequence, odd_one_out, analogy,  # noqa: E402
                     save, check_unique, LETTERS, cell, svg, options_row, INK)


def matrix(grid, options, size=62, osize=60, gap=14):
    """Compact side-by-side layout (made for this session so 3 x 3 matrices fit the page cap):
    the 3 x 3 grid on the left, options A-E in a row on the right, vertically centred."""
    rows, cols = len(grid), len(grid[0])
    body = []
    for r in range(rows):
        for c in range(cols):
            g = grid[r][c]
            body.append(cell(g, 10 + c * size, 8 + r * size, size, qmark=g is None))
    gx = 10 + cols * size + 22
    body.append(f'<line x1="{gx - 11}" y1="14" x2="{gx - 11}" y2="{8 + rows * size - 6}" stroke="#bdbdbd" stroke-width="1.2"/>')
    oy = 8 + (rows * size - osize) / 2 - 8
    row, total = options_row(options, oy, osize, gap, x0=gx)
    body.append(row)
    w = gx + total + 10
    return svg(w, 8 + rows * size + 10, '\n'.join(body))

OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}


def place(answer, distractors, letter):
    """Put the answer at the given letter among four distractors."""
    opts = list(distractors)
    opts.insert(LETTERS.index(letter), answer)
    assert len(opts) == 5
    return opts


def mat(name, grid, answer, distractors, letter, size=62):
    opts = place(answer, distractors, letter)
    check_unique(answer, opts, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), matrix(grid, opts, size=size))


# ---------- overlay helpers: a figure is a SET of segment names -------------------------------
SEG = {
    'T': (50, 20, 30, 90), 'B': (50, 80, 30, 90), 'L': (20, 50, 30, 0), 'R': (80, 50, 30, 0),
    'V': (50, 50, 30, 0), 'H': (50, 50, 30, 90), 'D1': (50, 50, 42.43, 135), 'D2': (50, 50, 42.43, 45),
}
ROT90 = {'T': 'R', 'R': 'B', 'B': 'L', 'L': 'T', 'V': 'H', 'H': 'V', 'D1': 'D2', 'D2': 'D1'}  # quarter turn clockwise


def fig(keys, dots_n=0):
    out = [Item('line', *SEG[k][:3], rot=SEG[k][3], stroke=2.4) for k in sorted(keys)]
    return out + small_dots(dots_n)


def small_dots(n):
    pos = [(12, 12), (88, 12), (88, 88), (12, 88)][:n]
    return [Item('dot', x, y, 5) for x, y in pos]


def union(a, b): return set(a) | set(b)
def cancel(a, b): return set(a) ^ set(b)          # shared lines cancel (symmetric difference)
def minus(a, b): return set(a) - set(b)
def turn(a): return {ROT90[k] for k in a}


# ---------- dot-grid helpers: 9 places in a 3 x 3 grid, filled (dot) or empty (small ring) ----
GRID9 = [(25 + 25 * (i % 3), 25 + 25 * (i // 3)) for i in range(9)]


def dg(on):
    return [Item('dot', x, y, 8) if i in on else Item('circle', x, y, 4, 'white', stroke=1.4)
            for i, (x, y) in enumerate(GRID9)]


# ---------- small-element helpers ---------------------------------------------------------------
def many(kind, n, fill='dark', r=8):
    """n small marks in neat rows (max 3 per row), centred."""
    rows = [min(3, n - i) for i in range(0, n, 3)]
    gap = 24
    out, y0 = [], 50 - (len(rows) - 1) * gap / 2
    for ri, k in enumerate(rows):
        x0 = 50 - (k - 1) * gap / 2
        for j in range(k):
            out.append(Item(kind, x0 + j * gap, y0 + ri * gap, r, fill))
    return out


CORNER = [(22, 22), (78, 22), (78, 78), (22, 78)]  # TL, TR, BR, BL (clockwise)

# ======================= Part D worked example ==================================================
# Rows decide the SHAPE (circle, hexagon, triangle); columns decide the SHADING (white, dots, dark).
WS = ['circle', 'hexagon', 'triangle']
WF = ['white', 'dots', 'dark']
wgrid = [[[Item(WS[r], r=26, fill=WF[c])] for c in range(3)] for r in range(3)]
wgrid[2][2] = None
w_ans = [Item('triangle', r=26, fill='dark')]
mat('ar-worked', wgrid, w_ans,
    [[Item('triangle', r=26, fill='dots')], [Item('hexagon', r=26, fill='dark')],
     [Item('circle', r=26, fill='dark')], [Item('triangle', r=26, fill='white')]], 'D')
# A triangle dots (column rule broken) · B hexagon dark (row rule broken) · C circle dark · E triangle white

# ======================= Part D practice ========================================================
# D1: rows decide shading (white, mid grey, dark); columns decide how many circles (1, 2, 3)
D1F = ['white', 'mid', 'dark']
g = [[many('circle', c + 1, D1F[r], 9) for c in range(3)] for r in range(3)]
g[2][2] = None
mat('ar-d1', g, many('circle', 3, 'dark', 9),
    [many('circle', 3, 'mid', 9), many('circle', 2, 'dark', 9), many('circle', 4, 'dark', 9),
     many('square', 3, 'dark', 9)], 'B')

# D2: column 3 = column 1 + column 2 (overlay: everything in both boxes)
rows = [({'T', 'L'}, {'D1'}), ({'V'}, {'B', 'R'}), ({'T', 'D2'}, {'H', 'L'})]
g = [[fig(a), fig(b), fig(union(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
ans = union(a, b)  # T, D2, H, L
mat('ar-d2', g, fig(ans),
    [fig({'T', 'D2', 'H'}), fig({'D2', 'H', 'L'}), fig({'T', 'D2', 'H', 'L', 'R'}), fig({'T', 'D1', 'H', 'L'})], 'E')

# D3: rows decide shading (white, mid grey, dark); the arrow turns 90 deg clockwise along a row AND down a column
D3F = ['white', 'mid', 'dark']
g = [[[Item('arrow', r=30, fill=D3F[r], rot=(90 * (r + c)) % 360)] for c in range(3)] for r in range(3)]
g[2][2] = None
mat('ar-d3', g, [Item('arrow', r=30, fill='dark', rot=0)],
    [[Item('arrow', r=30, fill='dark', rot=90)], [Item('arrow', r=30, fill='dark', rot=180)],
     [Item('arrow', r=30, fill='mid', rot=0)], [Item('arrow', r=30, fill='dark', rot=270)]], 'A')

# D4: column 3 = column 1 + column 2, but lines that appear in BOTH cancel out
rows = [({'T', 'V', 'B'}, {'V', 'L'}), ({'D1', 'D2'}, {'D2', 'H'}), ({'L', 'R', 'H'}, {'H', 'T', 'D1'})]
g = [[fig(a), fig(b), fig(cancel(a, b))] for a, b in rows]
for a, b in rows:
    assert a & b, 'every row must share a line, so the cancelling is visible'
a, b = rows[2]
g[2][2] = None
ans = cancel(a, b)  # L, R, T, D1
mat('ar-d4', g, fig(ans),
    [fig(union(a, b)), fig({'L', 'R', 'T'}), fig({'L', 'R', 'D1', 'B'}), fig({'H'})], 'D')
# A union (forgot to cancel) · B dropped D1 · C T replaced by B · E kept ONLY the shared line

# D5: count: column 3 has as many marks as columns 1 and 2 together; rows decide the kind of mark
D5K = [('circle', 'white'), ('triangle', 'mid'), ('square', 'dark')]
counts = [(2, 3), (4, 1), (3, 3)]
g = [[many(k, n, f, 9) for n in (a, b, a + b)] for (k, f), (a, b) in zip(D5K, counts)]
g[2][2] = None
ans = many('square', 6, 'dark', 9)
mat('ar-d5', g, ans,
    [many('square', 5, 'dark', 9), many('triangle', 6, 'mid', 9), many('square', 9, 'dark', 9),
     many('square', 7, 'dark', 9)], 'C')
# A 5 (miscount) · B right count, wrong row kind · D 9 = 3 x 3 (multiplied) · E 7

# D6: subtracting: column 3 = column 1 take away the lines in column 2
rows = [({'T', 'B', 'L', 'R', 'D1'}, {'T', 'B'}), ({'V', 'H', 'D1', 'D2'}, {'D1', 'H'}),
        ({'L', 'R', 'B', 'V', 'D2'}, {'R', 'V'})]
g = [[fig(a), fig(b), fig(minus(a, b))] for a, b in rows]
for a, b in rows:
    assert b <= a
a, b = rows[2]
g[2][2] = None
ans = minus(a, b)  # L, B, D2
mat('ar-d6', g, fig(ans),
    [fig(b), fig({'L', 'B', 'D1'}), fig(a), fig({'L', 'B'})], 'B')
# A only what was removed · C D1 instead of D2 (mirror) · D nothing removed · E removed one too many

# D7: the dot starts one corner further clockwise in each row and moves one corner clockwise along a
#     row; columns decide the size of the centre square (small, medium, large)
SZ = [12, 19, 26]
def d7(corner, size):
    x, y = CORNER[corner % 4]
    return [Item('square', 50, 50, SZ[size], 'mid'), Item('dot', x, y, 7)]
g = [[d7(r + c, c) for c in range(3)] for r in range(3)]
g[2][2] = None
mat('ar-d7', g, d7(0, 2), [d7(3, 2), d7(0, 0), d7(1, 2), d7(2, 2)], 'E')
# A BL (one step short) · B small square · C TR (one too far) · D BR

# D8: dot grids. Column 3 shows a dot where EXACTLY ONE of columns 1 and 2 has a dot (shared dots cancel)
rows = [({0, 4, 8}, {2, 4, 6}), ({0, 1, 2}, {1, 4, 7}), ({0, 3, 4, 5}, {3, 5, 8})]
g = [[dg(a), dg(b), dg(cancel(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
ans = cancel(a, b)  # 0, 4, 8
mat('ar-d8', g, dg(ans),
    [dg(union(a, b)), dg({0, 4}), dg({3, 5}), dg({0, 4, 6})], 'A')
# B union · C dropped 8 · D only the shared dots · E 6 instead of 8

# ======================= Part E mini-test ======================================================
# E9: rows decide the number of sides (triangle, square, pentagon); columns decide shading (light, hatch, dark)
E9S = ['triangle', 'square', 'pentagon']
E9F = ['light', 'hatch', 'dark']
g = [[[Item(E9S[r], r=27, fill=E9F[c])] for c in range(3)] for r in range(3)]
g[2][2] = None
mat('ar-t1', g, [Item('pentagon', r=27, fill='dark')],
    [[Item('pentagon', r=27, fill='hatch')], [Item('hexagon', r=27, fill='dark')],
     [Item('square', r=27, fill='dark')], [Item('pentagon', r=27, fill='light')]], 'E')

# E10: column 3 = column 1 + column 2 (union)
rows = [({'L'}, {'R'}), ({'T', 'B'}, {'V'}), ({'D1', 'L'}, {'D2', 'B'})]
g = [[fig(a), fig(b), fig(union(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
mat('ar-t2', g, fig(union(a, b)),
    [fig({'D1', 'D2'}), fig({'D1', 'L', 'B'}), fig({'D1', 'D2', 'R', 'B'}), fig({'D1', 'D2', 'L', 'B', 'T'})], 'C')

# E11: each row and each column has one circle, one diamond, one star; one white, one dotted, one dark
LS = ['circle', 'diamond', 'star']
LF = ['white', 'dots', 'dark']
g = [[[Item(LS[(r + c) % 3], r=27, fill=LF[(2 * r + c) % 3])] for c in range(3)] for r in range(3)]
g[2][2] = None
e11 = [Item(LS[1], r=27, fill=LF[(4 + 2) % 3])]   # diamond, white
mat('ar-t3', g, e11,
    [[Item('diamond', r=27, fill='dark')], [Item('star', r=27, fill='white')],
     [Item('circle', r=27, fill='white')], [Item('diamond', r=27, fill='dots')]], 'A')
# check the Latin squares really are Latin squares
for r in range(3):
    assert len({LS[(r + c) % 3] for c in range(3)}) == 3 and len({LF[(2 * r + c) % 3] for c in range(3)}) == 3
for c in range(3):
    assert len({LS[(r + c) % 3] for r in range(3)}) == 3 and len({LF[(2 * r + c) % 3] for r in range(3)}) == 3

# E12: shared lines cancel
rows = [({'T', 'D1'}, {'T', 'D2'}), ({'L', 'V', 'R'}, {'V', 'H'}), ({'B', 'H', 'D2'}, {'H', 'T'})]
g = [[fig(a), fig(b), fig(cancel(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
mat('ar-t4', g, fig(cancel(a, b)),   # B, D2, T
    [fig(union(a, b)), fig({'H'}), fig({'B', 'D2'}), fig({'B', 'D1', 'T'})], 'D')

# ======================= Part G challenge =======================================================
# G3: THREE rules. Shape and shading each appear once per row and column (Latin squares), and the
#     number of corner dots goes 1, 2, 3 down each column... (rows decide dots)
G3S = ['hexagon', 'triangle', 'circle']
G3F = ['light', 'cross', 'dark']
def g3(r, c, shape=None, fill=None, n=None):
    return [Item(shape or G3S[(r + 2 * c) % 3], 50, 50, 24, fill or G3F[(r + c) % 3])] + small_dots(n if n is not None else r + 1)
g = [[g3(r, c) for c in range(3)] for r in range(3)]
g[2][2] = None
g3a = g3(2, 2)   # shape G3S[6 % 3 = 0] hexagon, fill G3F[4 % 3 = 1] cross, 3 dots
assert G3S[(2 + 4) % 3] == 'hexagon' and G3F[(2 + 2) % 3] == 'cross'
mat('ar-g1', g, g3a,
    [g3(2, 2, n=2), g3(2, 2, shape='triangle'), g3(2, 2, fill='dark'), g3(2, 2, shape='circle', fill='light')], 'C')

# G4: two stages: cancel the shared lines, THEN turn the result a quarter turn clockwise
rows = [({'T', 'V'}, {'V', 'L'}), ({'D1', 'B', 'R'}, {'R', 'H'}), ({'T', 'D2', 'L'}, {'L', 'V'})]
g = [[fig(a), fig(b), fig(turn(cancel(a, b)))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
g4a = turn(cancel(a, b))  # cancel -> T, D2, V ; turn -> R, D1, H
mat('ar-g2', g, fig(g4a),
    [fig(cancel(a, b)), fig(turn(union(a, b))), fig({'L', 'D1', 'H'}), fig({'R', 'D2', 'H'})], 'A')
# B cancelled but not turned (1R) · C turned the union · D turned anticlockwise · E forgot D1/D2 swap

# ======================= Extension sheet ========================================================
# X6: analogy with overlays: A -> B adds a diagonal (D1) and removes the top line
def x6(s): return fig(s)
A, B = {'T', 'L', 'V'}, {'L', 'V', 'D1'}
C = {'T', 'B', 'H'}
x6a = (C - {'T'}) | {'D1'}
opts = place(fig(x6a), [fig(C | {'D1'}), fig(C - {'T'}), fig((C - {'T'}) | {'D2'}), fig((C - {'B'}) | {'D1'})], 'E')
check_unique(fig(x6a), opts, 'E')
ANSWERS['ar-x1'] = 'E'
save(os.path.join(OUT, 'ar-x1.svg'), analogy(fig(A), fig(B), fig(C), opts, size=72))

# X7: odd one out: sides + dots = 8 in four figures
DOTPOS = [(40, 50), (60, 50), (40, 64), (60, 64), (50, 57)]
def sd(shape, n):
    return [Item(shape, 50, 52, 36, 'white')] + [Item('dot', x, y, 4.5) for x, y in DOTPOS[:n]]
x7 = [sd('triangle', 5), sd('pentagon', 3), sd('hexagon', 3), sd('square', 4), sd('hexagon', 2)]
sides = {'triangle': 3, 'square': 4, 'pentagon': 5, 'hexagon': 6}
totals = [3 + 5, 5 + 3, 6 + 3, 4 + 4, 6 + 2]
assert [t != 8 for t in totals] == [False, False, True, False, False]
ANSWERS['ar-x2'] = 'C'
save(os.path.join(OUT, 'ar-x2.svg'), odd_one_out(x7, size=76))

# X8: two rules: lines: shared lines cancel; dots: column 3 has the dots of columns 1 and 2 added
rows = [(({'T', 'V'}, 1), ({'V', 'B'}, 2)), (({'L', 'H'}, 2), ({'H', 'D1'}, 1)), (({'D1', 'D2', 'R'}, 1), ({'D2', 'T'}, 2))]
g = [[fig(a, m), fig(b, n), fig(cancel(a, b), m + n)] for (a, m), (b, n) in rows]
(a, m), (b, n) = rows[2]
g[2][2] = None
x8a = fig(cancel(a, b), 3)   # D1, R, T + 3 dots
mat('ar-x3', g, x8a,
    [fig(cancel(a, b), 2), fig(union(a, b), 3), fig({'D1', 'R'}, 3), fig({'D2'}, 3)], 'B')
# A lines right, dots not added (1R) · C union (1R) · D dropped T · E kept only the shared line

# ======================= Home set ==============================================================
# H1: rows decide the shape (kite, triangle, chevron); columns decide the turn (0, 90, 180 deg clockwise)
H1S = ['kite', 'triangle', 'chevron']
g = [[[Item(H1S[r], r=28, fill='light', rot=90 * c)] for c in range(3)] for r in range(3)]
g[2][2] = None
mat('ar-h1', g, [Item('chevron', r=28, fill='light', rot=180)],
    [[Item('chevron', r=28, fill='light', rot=90)], [Item('triangle', r=28, fill='light', rot=180)],
     [Item('chevron', r=28, fill='light', rot=0)], [Item('chevron', r=28, fill='dark', rot=180)]], 'C')

# H2: union
rows = [({'H'}, {'V'}), ({'D1'}, {'D2', 'T'}), ({'R', 'B'}, {'D2'})]
g = [[fig(a), fig(b), fig(union(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
mat('ar-h2', g, fig(union(a, b)),
    [fig({'R', 'B'}), fig({'R', 'D2'}), fig({'R', 'B', 'D1'}), fig({'L', 'B', 'D2'})], 'A')

# H3: shared lines cancel
rows = [({'T', 'B'}, {'B', 'V'}), ({'L', 'D1'}, {'D1', 'D2', 'R'}), ({'H', 'V', 'T'}, {'V', 'L'})]
g = [[fig(a), fig(b), fig(cancel(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
mat('ar-h3', g, fig(cancel(a, b)),   # H, T, L
    [fig(union(a, b)), fig({'V'}), fig({'H', 'T'}), fig({'H', 'B', 'L'})], 'E')

# H4: counting by subtraction: column 3 = column 1 minus column 2 (stars)
counts = [(7, 3), (5, 1), (8, 6)]
g = [[many('star', n, 'mid', 9) for n in (a, b, a - b)] for a, b in counts]
g[2][2] = None
mat('ar-h4', g, many('star', 2, 'mid', 9),
    [many('star', 3, 'mid', 9), many('star', 1, 'mid', 9), many('star', 4, 'mid', 9), many('circle', 2, 'mid', 9)], 'B')
# H4 options in order: A 3 · B 2 (answer) · C 1 · D 4 · E 2 circles

# H5: Latin squares (shape and shading)
HS = ['pentagon', 'circle', 'cross']
HF = ['white', 'hatch', 'mid']
g = [[[Item(HS[(2 * r + c) % 3], r=27, fill=HF[(r + c) % 3])] for c in range(3)] for r in range(3)]
g[2][2] = None
h5 = [Item(HS[(4 + 2) % 3], r=27, fill=HF[4 % 3])]   # pentagon, hatch
assert h5[0].kind == 'pentagon' and h5[0].fill == 'hatch'
mat('ar-h5', g, h5,
    [[Item('pentagon', r=27, fill='mid')], [Item('circle', r=27, fill='hatch')],
     [Item('cross', r=27, fill='hatch')], [Item('pentagon', r=27, fill='white')]], 'D')

# H6: dot grids, shared dots cancel
rows = [({1, 3, 5, 7}, {1, 7}), ({0, 2}, {2, 4, 6}), ({2, 4, 8}, {4, 5, 6})]
g = [[dg(a), dg(b), dg(cancel(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
mat('ar-h6', g, dg(cancel(a, b)),   # 2, 5, 6, 8
    [dg(union(a, b)), dg({4}), dg({2, 6, 8}), dg({2, 5, 6})], 'A')

# H7 (retrieval, Session 1 series): flag turns 90 deg clockwise; shading alternates dark / white
h7 = [[Item('flag', r=28, fill=('dark', 'white')[i % 2], rot=90 * i)] for i in range(4)]
h7a = [Item('flag', r=28, fill='dark', rot=0)]
opts = place(h7a, [[Item('flag', r=28, fill='white', rot=0)], [Item('flag', r=28, fill='dark', rot=0, flip=True)],
                   [Item('flag', r=28, fill='dark', rot=90)], [Item('flag', r=28, fill='dark', rot=180)]], 'E')
check_unique(h7a, opts, 'E')
ANSWERS['ar-h7'] = 'E'
save(os.path.join(OUT, 'ar-h7.svg'), sequence(h7, opts, size=72))

# H8 (retrieval, Session 4 reflections): A -> B is a mirror image in a vertical line
A = [Item('L', r=30, fill='hatch', rot=0)]
B = [Item('L', r=30, fill='hatch', rot=0, flip=True)]
C = [Item('flag', 36, 54, 24, 'dark'), Item('dot', 76, 24, 7)]
def mirror(items):
    return [Item(i.kind, 100 - i.x, i.y, i.r, i.fill, rot=(-i.rot) % 360, flip=not i.flip) for i in items]
h8a = mirror(C)   # flag points left at x 64, dot top-left
opts = place(h8a, [C, [Item('flag', 64, 54, 24, 'dark', flip=True), Item('dot', 76, 24, 7)],
                   [Item('flag', 64, 54, 24, 'dark'), Item('dot', 24, 24, 7)],
                   [Item('flag', 64, 54, 24, 'dark', rot=180), Item('dot', 24, 24, 7)]], 'C')
check_unique(h8a, opts, 'C')
ANSWERS['ar-h8'] = 'C'
save(os.path.join(OUT, 'ar-h8.svg'), analogy(A, B, C, opts, size=72))

# H9 (retrieval, Session 3 odd one out): in four figures the small inner shape matches the outer shape
def nest(outer, inner):
    return [Item(outer, 50, 50, 36, 'white'), Item(inner, 50, 50, 13, 'dark')]
h9 = [nest('hexagon', 'hexagon'), nest('square', 'pentagon'), nest('triangle', 'triangle'),
      nest('circle', 'circle'), nest('pentagon', 'pentagon')]
ANSWERS['ar-h9'] = 'B'
save(os.path.join(OUT, 'ar-h9.svg'), odd_one_out(h9, size=76))

for k, v in ANSWERS.items():
    print(k, v)
