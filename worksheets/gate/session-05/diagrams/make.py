"""Session 5 abstract-reasoning diagrams: two-rule matrices, overlays (adding, cancelling and
subtracting) and counting elements, plus mixed AR Sprints that revisit Sessions 1-4 (series,
one-rule matrices, odd one out, analogies, rotations and reflections). Run from the repo root:
    python3 worksheets/gate/session-05/diagrams/make.py
Every puzzle calls check_unique (tools/gate_ar.py): the intended answer is the ONLY matching option
and no two options look alike. Odd-one-out puzzles assert their rule in code instead. Overlay
puzzles are built from sets of named line segments, so the rule (union, "shared lines cancel",
subtraction, rotation) is computed in code, not drawn by hand.
The ANSWERS printed at the end must match answers.md.
Old ar-*.svg files are deleted first, so the folder only ever holds diagrams this script draws
(plus graphs.py's swamp-depth.svg and qr-rain.svg, and the hand-drawn qr-venn.svg).
"""
import glob
import os
import re
import sys
from dataclasses import replace

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import (Item, sequence, odd_one_out, analogy, same,  # noqa: E402
                     save, check_unique, LETTERS, cell, svg, options_row, INK)

OUT = os.path.dirname(os.path.abspath(__file__))
for old in glob.glob(os.path.join(OUT, 'ar-*.svg')):
    os.remove(old)
ANSWERS = {}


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


def place(answer, distractors, letter):
    """Put the answer at the given letter among four distractors."""
    opts = list(distractors)
    opts.insert(LETTERS.index(letter), answer)
    assert len(opts) == 5
    return opts


def mat(name, grid, answer, distractors, letter, size=62, osize=60, write=True):
    opts = place(answer, distractors, letter)
    check_unique(answer, opts, letter)
    ANSWERS[name] = letter
    s = matrix(grid, opts, size=size, osize=osize)
    if write:
        save(os.path.join(OUT, f'{name}.svg'), s)
    return s


def seq(name, frames, answer, distractors, letter, size=60):
    opts = place(answer, distractors, letter)
    check_unique(answer, opts, letter)
    ANSWERS[name] = letter
    return sequence(frames, opts, size=size)


def ana(name, a, b, c, answer, distractors, letter, size=60):
    opts = place(answer, distractors, letter)
    check_unique(answer, opts, letter)
    ANSWERS[name] = letter
    return analogy(a, b, c, opts, size=size)


def odd(name, figures, letter, size=62):
    ANSWERS[name] = letter
    return odd_one_out(figures, size=size)


def pair(name, parts):
    """Put two puzzles side by side in one SVG, each with a bold label (S1, S2...) above it and a
    dashed divider between them. Used for the AR Sprints, which may be drawn a little smaller."""
    inner, x, h, starts = [], 0, 0, []
    for label, s in parts:
        w0, h0 = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups())
        body = s[s.index('>') + 1:s.rindex('</svg>')]
        starts.append(x)
        inner.append(f'<text x="{x + 6}" y="20" font-size="19" font-weight="800" fill="{INK}">{label}</text>')
        inner.append(f'<svg x="{x}" y="26" width="{w0}" height="{h0}" viewBox="0 0 {w0} {h0}">{body}</svg>')
        x += w0 + 30
        h = max(h, h0)
    for sx in starts[1:]:
        inner.append(f'<line x1="{sx - 15}" y1="8" x2="{sx - 15}" y2="{h + 22}" stroke="#9a9a9a" '
                     f'stroke-width="1.5" stroke-dasharray="5 4"/>')
    save(os.path.join(OUT, f'{name}.svg'), svg(x - 30, h + 30, '\n'.join(inner)))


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


# ---------- whole-cell transformations (marks move as well as turn) ----------------------------
def rot90(items, k=1):
    """Turn a whole cell k quarter-turns clockwise about its centre."""
    out = []
    for it in items:
        x, y = it.x - 50, it.y - 50
        for _ in range(k % 4):
            x, y = -y, x
        out.append(replace(it, x=50 + x, y=50 + y, rot=(it.rot + 90 * k) % 360))
    return out


def hmirror(items):
    """Mirror image in a vertical mirror line (left and right swap)."""
    return [replace(i, x=100 - i.x, rot=(-i.rot) % 360, flip=not i.flip) for i in items]


def vmirror(items):
    """Mirror image in a horizontal mirror line (top and bottom swap)."""
    return [replace(i, y=100 - i.y, rot=(180 - i.rot) % 360, flip=not i.flip) for i in items]


SWAP = {'dark': 'white', 'white': 'dark'}
def swap_fill(items): return [replace(i, fill=SWAP.get(i.fill, i.fill)) for i in items]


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
SP = dict(size=50, osize=48)   # sprint matrices: a little smaller

# ======================= Part D worked example ==================================================
# Rows decide the SHAPE (circle, hexagon, triangle); columns decide the SHADING (white, dots, dark).
WS = ['circle', 'hexagon', 'triangle']
WF = ['white', 'dots', 'dark']
wgrid = [[[Item(WS[r], r=26, fill=WF[c])] for c in range(3)] for r in range(3)]
wgrid[2][2] = None
mat('ar-worked', wgrid, [Item('triangle', r=26, fill='dark')],
    [[Item('triangle', r=26, fill='dots')], [Item('hexagon', r=26, fill='dark')],
     [Item('circle', r=26, fill='dark')], [Item('triangle', r=26, fill='white')]], 'D')
# A triangle dots (column rule broken) · B hexagon dark (row rule broken) · C circle dark · E triangle white

# ======================= Part D graded puzzles D1-D5 ===========================================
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
mat('ar-d2', g, fig(union(a, b)),   # T, D2, H, L
    [fig({'T', 'D2', 'H'}), fig({'D2', 'H', 'L'}), fig({'T', 'D2', 'H', 'L', 'R'}), fig({'T', 'D1', 'H', 'L'})], 'E')

# D3: column 3 = column 1 + column 2, but lines that appear in BOTH cancel out
rows = [({'T', 'V', 'B'}, {'V', 'L'}), ({'D1', 'D2'}, {'D2', 'H'}), ({'L', 'R', 'H'}, {'H', 'T', 'D1'})]
for a, b in rows:
    assert a & b, 'every row must share a line, so the cancelling is visible'
g = [[fig(a), fig(b), fig(cancel(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
mat('ar-d3', g, fig(cancel(a, b)),   # L, R, T, D1
    [fig(union(a, b)), fig({'L', 'R', 'T'}), fig({'L', 'R', 'D1', 'B'}), fig({'H'})], 'D')
# A union (forgot to cancel) · B dropped D1 · C T replaced by B · E kept ONLY the shared line

# D4: count: column 3 has as many marks as columns 1 and 2 together; rows decide the kind of mark
D5K = [('circle', 'white'), ('triangle', 'mid'), ('square', 'dark')]
counts = [(2, 3), (4, 1), (3, 3)]
g = [[many(k, n, f, 9) for n in (a, b, a + b)] for (k, f), (a, b) in zip(D5K, counts)]
g[2][2] = None
mat('ar-d4', g, many('square', 6, 'dark', 9),
    [many('square', 5, 'dark', 9), many('triangle', 6, 'mid', 9), many('square', 9, 'dark', 9),
     many('square', 7, 'dark', 9)], 'C')
# A 5 (miscount) · B right count, wrong row kind · D 9 = 3 x 3 (multiplied) · E 7

# D5: dot grids. Column 3 shows a dot where EXACTLY ONE of columns 1 and 2 has a dot (shared dots cancel)
rows = [({0, 4, 8}, {2, 4, 6}), ({0, 1, 2}, {1, 4, 7}), ({0, 3, 4, 5}, {3, 5, 8})]
g = [[dg(a), dg(b), dg(cancel(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
mat('ar-d5', g, dg(cancel(a, b)),   # 0, 4, 8
    [dg(union(a, b)), dg({0, 4}), dg({3, 5}), dg({0, 4, 6})], 'A')
# B union · C dropped 8 · D only the shared dots · E 6 instead of 8

# ======================= Part D AR Sprint S1-S12 (mixed, earlier sessions too) =================
sprint = []

# S1 (Session 1 series): the arrow turns 45 deg clockwise each step; shading cycles white, mid, dark
SF = ['white', 'mid', 'dark']
frames = [[Item('arrow', r=28, fill=SF[i % 3], rot=45 * i)] for i in range(4)]
sprint.append(('S1', seq('S1', frames, [Item('arrow', r=28, fill='mid', rot=180)],
                         [[Item('arrow', r=28, fill='dark', rot=180)], [Item('arrow', r=28, fill='mid', rot=135)],
                          [Item('arrow', r=28, fill='white', rot=180)], [Item('arrow', r=28, fill='mid', rot=225)]], 'C')))

# S2 (Session 2 one-rule matrix): each row and each column has one hexagon, one diamond, one circle
LS2 = ['hexagon', 'diamond', 'circle']
g = [[[Item(LS2[(r + c) % 3], r=27, fill='hatch')] for c in range(3)] for r in range(3)]
g[2][2] = None
sprint.append(('S2', mat('S2', g, [Item('diamond', r=27, fill='hatch')],
                         [[Item('hexagon', r=27, fill='hatch')], [Item('circle', r=27, fill='hatch')],
                          [Item('square', r=27, fill='hatch')], [Item('diamond', r=27, fill='white')]], 'D',
                         write=False, **SP)))

# S3 (overlay, add): column 3 = column 1 + column 2
rows = [({'T'}, {'D2', 'B'}), ({'L', 'H'}, {'R'}), ({'V', 'D1'}, {'T', 'L'})]
g = [[fig(a), fig(b), fig(union(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
sprint.append(('S3', mat('S3', g, fig(union(a, b)),   # V, D1, T, L
                         [fig({'V', 'D1', 'T'}), fig({'V', 'D2', 'T', 'L'}), fig({'V', 'D1', 'T', 'L', 'B'}),
                          fig({'D1', 'T', 'L'})], 'A', write=False, **SP)))
# B lost L · C other diagonal · D extra bottom · E lost V

# S4 (Session 3 odd one out + Session 4 mirror): four are the same figure turned; one is a mirror image
base = [Item('flag', 46, 54, 26, 'light'), Item('dot', 76, 24, 6)]
turned = {k: rot90(base, k) for k in range(4)}
s4 = [turned[1], turned[3], turned[0], turned[2], hmirror(turned[1])]
assert not any(same(s4[4], t) for t in turned.values()), 'the mirror image must not be a turn'
sprint.append(('S4', odd('S4', s4, 'E')))

# S5 (Session 3 analogy): one more side, and light becomes dark
sprint.append(('S5', ana('S5', [Item('triangle', r=28, fill='light')], [Item('square', r=28, fill='dark')],
                         [Item('pentagon', r=28, fill='light')], [Item('hexagon', r=28, fill='dark')],
                         [[Item('hexagon', r=28, fill='light')], [Item('pentagon', r=28, fill='dark')],
                          [Item('square', r=28, fill='dark')], [Item('octagon', r=28, fill='dark')]], 'B')))

# S6 (two rules): rows decide shading; the arrow turns 90 deg clockwise along a row AND down a column
D3F = ['white', 'mid', 'dark']
g = [[[Item('arrow', r=30, fill=D3F[r], rot=(90 * (r + c)) % 360)] for c in range(3)] for r in range(3)]
g[2][2] = None
sprint.append(('S6', mat('S6', g, [Item('arrow', r=30, fill='dark', rot=0)],
                         [[Item('arrow', r=30, fill='dark', rot=90)], [Item('arrow', r=30, fill='dark', rot=180)],
                          [Item('arrow', r=30, fill='mid', rot=0)], [Item('arrow', r=30, fill='dark', rot=270)]], 'A',
                         write=False, **SP)))

# S7 (Session 4 reflection): A -> B is a mirror image in a HORIZONTAL line (top and bottom swap)
A7 = [Item('flag', 50, 54, 26, 'white'), Item('dot', 78, 22, 6)]
C7 = [Item('L', 46, 50, 26, 'mid'), Item('dot', 80, 22, 6)]
sprint.append(('S7', ana('S7', A7, vmirror(A7), C7, vmirror(C7),
                         [rot90(C7, 2), hmirror(C7), C7, [vmirror(C7)[0], C7[1]]], 'D')))
# A turned 180 (MIR) · B mirrored the wrong way · C unchanged · E L mirrored but dot left behind

# S8 (overlay, subtract): column 3 = column 1 take away the lines in column 2
rows = [({'T', 'B', 'L', 'R', 'D1'}, {'T', 'B'}), ({'V', 'H', 'D1', 'D2'}, {'D1', 'H'}),
        ({'L', 'R', 'B', 'V', 'D2'}, {'R', 'V'})]
for a, b in rows:
    assert b <= a
g = [[fig(a), fig(b), fig(minus(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
sprint.append(('S8', mat('S8', g, fig(minus(a, b)),   # L, B, D2
                         [fig(b), fig({'L', 'B', 'D1'}), fig(a), fig({'L', 'B'})], 'B', write=False, **SP)))
# A only what was removed · C D1 instead of D2 · D nothing removed · E removed one too many

# S9 (dot grids, shared dots cancel)
rows = [({0, 1, 2, 4}, {1, 4, 7}), ({3, 6}, {6, 7, 8}), ({2, 5, 8}, {0, 5})]
g = [[dg(a), dg(b), dg(cancel(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
sprint.append(('S9', mat('S9', g, dg(cancel(a, b)),   # 0, 2, 8
                         [dg(union(a, b)), dg({5}), dg({0, 2, 6}), dg({2, 8})], 'C', write=False, **SP)))
# A union · B only the shared dot · D 6 instead of 8 · E dropped 0

# S10 (Session 4 rotation): A -> B is a quarter turn clockwise of the whole box
A10 = [Item('flag', 50, 56, 24, 'white'), Item('triangle', 22, 22, 9, 'dark')]
C10 = [Item('L', 48, 50, 26, 'dark'), Item('circle', 78, 78, 8, 'white')]
sprint.append(('S10', ana('S10', A10, rot90(A10), C10, rot90(C10),
                          [rot90(C10, 3), rot90(C10, 2), hmirror(C10), [rot90(C10)[0], C10[1]]], 'E')))
# A anticlockwise · B half turn · C mirror image (MIR) · D L turned but circle not moved

# S11 (two rules): the dot moves one corner clockwise along a row, each row starting one corner on;
#      columns decide the size of the centre square
SZ = [12, 19, 26]
def d7(corner, size):
    x, y = CORNER[corner % 4]
    return [Item('square', 50, 50, SZ[size], 'mid'), Item('dot', x, y, 7)]
g = [[d7(r + c, c) for c in range(3)] for r in range(3)]
g[2][2] = None
sprint.append(('S11', mat('S11', g, d7(0, 2), [d7(3, 2), d7(0, 0), d7(1, 2), d7(2, 2)], 'B',
                          write=False, **SP)))
# A BL (one step short) · C small square · D TR (one too far) · E BR

# S12 (two rules, Latin squares): shape and shading each appear once in every row and column
LS12 = ['triangle', 'pentagon', 'circle']
LF12 = ['light', 'dark', 'dots']
g = [[[Item(LS12[(2 * r + c) % 3], r=27, fill=LF12[(r + c) % 3])] for c in range(3)] for r in range(3)]
for r in range(3):
    assert len({LS12[(2 * r + c) % 3] for c in range(3)}) == 3 and len({LS12[(2 * c + r) % 3] for c in range(3)}) == 3
g[2][2] = None
assert LS12[6 % 3] == 'triangle' and LF12[4 % 3] == 'dark'
sprint.append(('S12', mat('S12', g, [Item('triangle', r=27, fill='dark')],
                          [[Item('triangle', r=27, fill='light')], [Item('pentagon', r=27, fill='dark')],
                           [Item('triangle', r=27, fill='dots')], [Item('circle', r=27, fill='dark')]], 'A',
                          write=False, **SP)))

for i in range(0, 12, 2):
    pair(f'ar-sprint-{i // 2 + 1}', sprint[i:i + 2])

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
for r in range(3):
    assert len({LS[(r + c) % 3] for c in range(3)}) == 3 and len({LF[(2 * r + c) % 3] for c in range(3)}) == 3
for c in range(3):
    assert len({LS[(r + c) % 3] for r in range(3)}) == 3 and len({LF[(2 * r + c) % 3] for r in range(3)}) == 3
g = [[[Item(LS[(r + c) % 3], r=27, fill=LF[(2 * r + c) % 3])] for c in range(3)] for r in range(3)]
g[2][2] = None
mat('ar-t3', g, [Item('diamond', r=27, fill='white')],
    [[Item('diamond', r=27, fill='dark')], [Item('star', r=27, fill='white')],
     [Item('circle', r=27, fill='white')], [Item('diamond', r=27, fill='dots')]], 'A')

# E12: shared lines cancel
rows = [({'T', 'D1'}, {'T', 'D2'}), ({'L', 'V', 'R'}, {'V', 'H'}), ({'B', 'H', 'D2'}, {'H', 'T'})]
g = [[fig(a), fig(b), fig(cancel(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
mat('ar-t4', g, fig(cancel(a, b)),   # B, D2, T
    [fig(union(a, b)), fig({'H'}), fig({'B', 'D2'}), fig({'B', 'D1', 'T'})], 'D')

# ======================= Part G challenge =======================================================
# G3: THREE rules. Shape and shading each appear once per row and column (Latin squares), and the
#     number of corner dots matches the row (1, 2, 3).
G3S = ['hexagon', 'triangle', 'circle']
G3F = ['light', 'cross', 'dark']
def g3(r, c, shape=None, fill=None, n=None):
    return [Item(shape or G3S[(r + 2 * c) % 3], 50, 50, 24, fill or G3F[(r + c) % 3])] + small_dots(n if n is not None else r + 1)
g = [[g3(r, c) for c in range(3)] for r in range(3)]
g[2][2] = None
assert G3S[(2 + 4) % 3] == 'hexagon' and G3F[(2 + 2) % 3] == 'cross'
mat('ar-g1', g, g3(2, 2),
    [g3(2, 2, n=2), g3(2, 2, shape='triangle'), g3(2, 2, fill='dark'), g3(2, 2, shape='circle', fill='light')], 'C')

# G4: two stages: cancel the shared lines, THEN turn the result a quarter turn clockwise
rows = [({'T', 'V'}, {'V', 'L'}), ({'D1', 'B', 'R'}, {'R', 'H'}), ({'T', 'D2', 'L'}, {'L', 'V'})]
g = [[fig(a), fig(b), fig(turn(cancel(a, b)))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
mat('ar-g2', g, fig(turn(cancel(a, b))),   # cancel -> T, D2, V ; turn -> R, D1, H
    [fig(cancel(a, b)), fig(turn(union(a, b))), fig({'L', 'D1', 'H'}), fig({'R', 'D2', 'H'})], 'A')
# B cancelled but not turned (1R) · C turned the union · D turned anticlockwise · E forgot D1/D2 swap

# ======================= Extension sheet ========================================================
# X11: analogy with overlays: A -> B adds a diagonal (D1) and removes the top line
A, B, C = {'T', 'L', 'V'}, {'L', 'V', 'D1'}, {'T', 'B', 'H'}
x1a = (C - {'T'}) | {'D1'}
save(os.path.join(OUT, 'ar-x1.svg'), ana('ar-x1', fig(A), fig(B), fig(C), fig(x1a),
     [fig(C | {'D1'}), fig(C - {'T'}), fig((C - {'T'}) | {'D2'}), fig((C - {'B'}) | {'D1'})], 'E', size=72))

# X12: odd one out: sides + dots = 8 in four figures
DOTPOS = [(40, 50), (60, 50), (40, 64), (60, 64), (50, 57)]
def sd(shape, n):
    return [Item(shape, 50, 52, 36, 'white')] + [Item('dot', x, y, 4.5) for x, y in DOTPOS[:n]]
x2 = [sd('triangle', 5), sd('pentagon', 3), sd('hexagon', 3), sd('square', 4), sd('hexagon', 2)]
totals = [3 + 5, 5 + 3, 6 + 3, 4 + 4, 6 + 2]
assert [t != 8 for t in totals] == [False, False, True, False, False]
save(os.path.join(OUT, 'ar-x2.svg'), odd('ar-x2', x2, 'C', size=76))

# X13: two rules: lines: shared lines cancel; dots: column 3 has the dots of columns 1 and 2 added
rows = [(({'T', 'V'}, 1), ({'V', 'B'}, 2)), (({'L', 'H'}, 2), ({'H', 'D1'}, 1)), (({'D1', 'D2', 'R'}, 1), ({'D2', 'T'}, 2))]
g = [[fig(a, m), fig(b, n), fig(cancel(a, b), m + n)] for (a, m), (b, n) in rows]
(a, m), (b, n) = rows[2]
g[2][2] = None
mat('ar-x3', g, fig(cancel(a, b), 3),   # D1, R, T + 3 dots
    [fig(cancel(a, b), 2), fig(union(a, b), 3), fig({'D1', 'R'}, 3), fig({'D2'}, 3)], 'B')

# X14: series with THREE rules: the circle's shading alternates mid / white; the line turns 45 deg
#      each step; the dot moves one corner ANTICLOCKWISE each step
def x4(i, fill=None, rot=None, corner=None):
    x, y = CORNER[(-i) % 4 if corner is None else corner]
    return [Item('circle', 50, 50, 18, fill or ('mid', 'white')[i % 2]),
            Item('line', 50, 50, 31, rot=(45 * i) % 180 if rot is None else rot), Item('dot', x, y, 6)]
save(os.path.join(OUT, 'ar-x4.svg'), seq('ar-x4', [x4(i) for i in range(4)], x4(4),
     [x4(4, corner=1), x4(4, rot=90), x4(4, fill='white'), x4(4, rot=45)], 'A', size=66))
assert x4(4)[2].x == 22 and x4(4)[2].y == 22 and x4(4)[1].rot == 0
# B dot not moved on (TR) · C horizontal line · D shading not alternated (1R) · E line turned wrongly

# X15: analogy with TWO changes: mirror image in a vertical line AND dark <-> white swap
A5 = [Item('flag', 44, 54, 26, 'dark'), Item('circle', 76, 24, 8, 'white')]
C5 = [Item('L', 50, 50, 26, 'white'), Item('triangle', 24, 78, 9, 'dark')]
x5a = swap_fill(hmirror(C5))
save(os.path.join(OUT, 'ar-x5.svg'), ana('ar-x5', A5, swap_fill(hmirror(A5)), C5, x5a,
     [hmirror(C5), swap_fill(C5), swap_fill(rot90(C5, 2)), swap_fill(vmirror(C5))], 'D', size=72))
# A mirrored, not swapped (1R) · B swapped, not mirrored (1R) · C turned 180 (MIR) · E wrong mirror line

# ======================= Home set AR sprint H1-H12 ==============================================
hw = []
# H1: rows decide the shape (kite, triangle, chevron); columns decide the turn (0, 90, 180 deg clockwise)
H1S = ['kite', 'triangle', 'chevron']
g = [[[Item(H1S[r], r=28, fill='light', rot=90 * c)] for c in range(3)] for r in range(3)]
g[2][2] = None
hw.append(('H1', mat('H1', g, [Item('chevron', r=28, fill='light', rot=180)],
                     [[Item('chevron', r=28, fill='light', rot=90)], [Item('triangle', r=28, fill='light', rot=180)],
                      [Item('chevron', r=28, fill='light', rot=0)], [Item('chevron', r=28, fill='dark', rot=180)]], 'C',
                     write=False, **SP)))

# H2: union
rows = [({'H'}, {'V'}), ({'D1'}, {'D2', 'T'}), ({'R', 'B'}, {'D2'})]
g = [[fig(a), fig(b), fig(union(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
hw.append(('H2', mat('H2', g, fig(union(a, b)),
                     [fig({'R', 'B'}), fig({'R', 'D2'}), fig({'R', 'B', 'D1'}), fig({'L', 'B', 'D2'})], 'A',
                     write=False, **SP)))

# H3: shared lines cancel
rows = [({'T', 'B'}, {'B', 'V'}), ({'L', 'D1'}, {'D1', 'D2', 'R'}), ({'H', 'V', 'T'}, {'V', 'L'})]
g = [[fig(a), fig(b), fig(cancel(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
hw.append(('H3', mat('H3', g, fig(cancel(a, b)),   # H, T, L
                     [fig(union(a, b)), fig({'V'}), fig({'H', 'T'}), fig({'H', 'B', 'L'})], 'E', write=False, **SP)))

# H4: counting by subtraction: column 3 = column 1 minus column 2 (stars)
counts = [(7, 3), (5, 1), (8, 6)]
g = [[many('star', n, 'mid', 9) for n in (a, b, a - b)] for a, b in counts]
g[2][2] = None
hw.append(('H4', mat('H4', g, many('star', 2, 'mid', 9),
                     [many('star', 3, 'mid', 9), many('star', 1, 'mid', 9), many('star', 4, 'mid', 9),
                      many('circle', 2, 'mid', 9)], 'B', write=False, **SP)))

# H5: Latin squares (shape and shading)
HS = ['pentagon', 'circle', 'cross']
HF = ['white', 'hatch', 'mid']
g = [[[Item(HS[(2 * r + c) % 3], r=27, fill=HF[(r + c) % 3])] for c in range(3)] for r in range(3)]
g[2][2] = None
assert HS[(4 + 2) % 3] == 'pentagon' and HF[4 % 3] == 'hatch'
hw.append(('H5', mat('H5', g, [Item('pentagon', r=27, fill='hatch')],
                     [[Item('pentagon', r=27, fill='mid')], [Item('circle', r=27, fill='hatch')],
                      [Item('cross', r=27, fill='hatch')], [Item('pentagon', r=27, fill='white')]], 'D',
                     write=False, **SP)))

# H6: dot grids, shared dots cancel
rows = [({1, 3, 5, 7}, {1, 7}), ({0, 2}, {2, 4, 6}), ({2, 4, 8}, {4, 5, 6})]
g = [[dg(a), dg(b), dg(cancel(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
hw.append(('H6', mat('H6', g, dg(cancel(a, b)),   # 2, 5, 6, 8
                     [dg(union(a, b)), dg({4}), dg({2, 6, 8}), dg({2, 5, 6})], 'A', write=False, **SP)))

# H7 (Session 1 series): flag turns 90 deg clockwise; shading alternates dark / white
h7 = [[Item('flag', r=28, fill=('dark', 'white')[i % 2], rot=90 * i)] for i in range(4)]
hw.append(('H7', seq('H7', h7, [Item('flag', r=28, fill='dark', rot=0)],
                     [[Item('flag', r=28, fill='white', rot=0)], [Item('flag', r=28, fill='dark', rot=0, flip=True)],
                      [Item('flag', r=28, fill='dark', rot=90)], [Item('flag', r=28, fill='dark', rot=180)]], 'E')))

# H8 (Session 4 reflections): A -> B is a mirror image in a vertical line
A8 = [Item('L', r=30, fill='hatch')]
C8 = [Item('flag', 36, 54, 24, 'dark'), Item('dot', 76, 24, 7)]
hw.append(('H8', ana('H8', A8, hmirror(A8), C8, hmirror(C8),
                     [C8, [Item('flag', 64, 54, 24, 'dark', flip=True), Item('dot', 76, 24, 7)],
                      [Item('flag', 64, 54, 24, 'dark'), Item('dot', 24, 24, 7)],
                      [Item('flag', 64, 54, 24, 'dark', rot=180), Item('dot', 24, 24, 7)]], 'C')))

# H9 (Session 3 odd one out): in four figures the small inner shape matches the outer shape
def nest(outer, inner):
    return [Item(outer, 50, 50, 36, 'white'), Item(inner, 50, 50, 13, 'dark')]
hw.append(('H9', odd('H9', [nest('hexagon', 'hexagon'), nest('square', 'pentagon'), nest('triangle', 'triangle'),
                            nest('circle', 'circle'), nest('pentagon', 'pentagon')], 'B')))

# H10 (Session 4 rotation): A -> B is a half turn (180 deg) of the whole box
A10h = [Item('flag', 46, 54, 24, 'white'), Item('dot', 78, 22, 6)]
C10h = [Item('arrow', 42, 56, 24, 'hatch', rot=90), Item('square', 78, 22, 8, 'dark')]
hw.append(('H10', ana('H10', A10h, rot90(A10h, 2), C10h, rot90(C10h, 2),
                      [hmirror(C10h), vmirror(C10h), rot90(C10h, 1), [rot90(C10h, 2)[0], C10h[1]]], 'D')))
# A mirror (left-right) · B mirror (top-bottom): MIR · C quarter turn · E arrow turned, square not moved

# H11 (overlay, subtract)
rows = [({'T', 'B', 'V', 'D2'}, {'V'}), ({'L', 'R', 'H', 'D1'}, {'L', 'D1'}), ({'T', 'L', 'D1', 'D2', 'B'}, {'D1', 'B'})]
for a, b in rows:
    assert b <= a
g = [[fig(a), fig(b), fig(minus(a, b))] for a, b in rows]
a, b = rows[2]
g[2][2] = None
hw.append(('H11', mat('H11', g, fig(minus(a, b)),   # T, L, D2
                      [fig(b), fig(a), fig({'T', 'L', 'D1'}), fig({'T', 'L'})], 'C', write=False, **SP)))
# A only what was removed · B nothing removed · D wrong diagonal · E removed one too many

# H12 (Session 1 series, two rules): the dot moves one corner clockwise; the line turns 45 deg
def h12(i, corner=None, rot=None):
    x, y = CORNER[i % 4 if corner is None else corner]
    return [Item('line', 50, 50, 24, rot=(45 * i) % 180 if rot is None else rot), Item('dot', x, y, 7)]
hw.append(('H12', seq('H12', [h12(i) for i in range(4)], h12(4),
                      [h12(4, rot=90), h12(4, corner=1), h12(4, corner=3), h12(4, rot=135)], 'A')))

for i in range(0, 12, 2):
    pair(f'ar-hw-{i // 2 + 1}', hw[i:i + 2])

for k, v in ANSWERS.items():
    print(k, v)
