"""Session 2 abstract-reasoning diagrams (3 x 3 matrices). Run from the repo root:
    python3 worksheets/gate/session-02/diagrams/make.py
Each puzzle asserts that its intended answer is the only matching option (see tools/gate_ar.py),
and each matrix also asserts that the answer cell obeys the stated rule (the grid is generated from
the rule, then one cell is hidden). The ANSWERS printed at the end must match answers.md.
"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import Item, sequence, matrix, save, check_unique, LETTERS  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}
CORNER = {'TL': (22, 22), 'TR': (78, 22), 'BR': (78, 78), 'BL': (22, 78)}
EDGE8 = [(16, 16), (50, 16), (84, 16), (84, 50), (84, 84), (50, 84), (16, 84), (16, 50)]  # clockwise from TL


def marks(n, kind='dot', fill='dark', r=6, cx=50, cy=50, per_row=None, gap=17):
    """n small marks in neat centred rows."""
    if n == 0:
        return []
    per_row = per_row or (n if n <= 3 else (2 if n == 4 else 3))
    rows = [min(per_row, n - i) for i in range(0, n, per_row)]
    out = []
    y0 = cy - (len(rows) - 1) * gap / 2
    for ri, k in enumerate(rows):
        x0 = cx - (k - 1) * gap / 2
        for j in range(k):
            out.append(Item(kind, x0 + j * gap, y0 + ri * gap, r, fill))
    return out


def build(rule, missing):
    """3 x 3 grid from rule(r, c); returns (grid with None at missing, answer cell)."""
    grid = [[rule(r, c) for c in range(3)] for r in range(3)]
    ans = grid[missing[0]][missing[1]]
    grid[missing[0]][missing[1]] = None
    return grid, ans


def place(distractors, ans, letter):
    opts = list(distractors)
    opts.insert(LETTERS.index(letter), ans)
    assert len(opts) == 5
    return opts


def mpuzzle(name, rule, missing, distractors, letter):
    grid, ans = build(rule, missing)
    opts = place(distractors, ans, letter)
    check_unique(ans, opts, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), matrix(grid, opts))


def spuzzle(name, frames, distractors, ans, letter):
    opts = place(distractors, ans, letter)
    check_unique(ans, opts, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), sequence(frames, opts))


SH3 = ['white', 'light', 'dark']

# ---------- Worked example: one of each shape in every row and column (Latin square); shading by row
def w_rule(r, c):
    return [Item(['circle', 'square', 'triangle'][(r + c) % 3], r=24 if (r + c) % 3 != 1 else 27,
                 fill=SH3[r])]
def wsh(k, f):
    return [Item(k, r=24 if k != 'square' else 27, fill=f)]
mpuzzle('ar-worked', w_rule, (2, 2),
        [wsh('square', 'light'), wsh('circle', 'dark'), wsh('triangle', 'dark'), wsh('square', 'white')], 'B')

# ---------- Part D practice
# D1: number of marks = column number (1, 2, 3); the kind of mark is fixed for each row
D1K = [('dot', 'dark', 8), ('square', 'light', 9), ('triangle', 'white', 11)]
def d1(r, c, n=None, row=None):
    k, f, s = D1K[r if row is None else row]
    return marks(c + 1 if n is None else n, k, f, s, gap=27)
mpuzzle('ar-d1', d1, (2, 2), [d1(2, 2, n=2), d1(2, 2, n=4), d1(2, 2, row=1), d1(2, 2, row=0)], 'D')

# D2: arrow turns 90 deg clockwise along each row AND down each column (rot = 90(r + c))
def d2(r, c, rot=None, fill='dark'):
    return [Item('arrow', r=30, fill=fill, rot=90 * (r + c) if rot is None else rot)]
mpuzzle('ar-d2', d2, (2, 0), [d2(0, 0, rot=0), d2(0, 0, rot=90), d2(0, 0, rot=270), d2(0, 0, rot=225)], 'A')

# D3: shape fixed in each column; shading is "one of each" in every row and column
D3S = ['circle', 'hexagon', 'triangle']
def d3(r, c, f=None, k=None):
    return [Item(D3S[c] if k is None else k, r=28, fill=SH3[(r + c) % 3] if f is None else f)]
mpuzzle('ar-d3', d3, (1, 1), [d3(1, 1, f='light'), d3(1, 1, f='white'), d3(1, 1, k='circle'), d3(1, 1, k='triangle')], 'C')

# D4: shape is a Latin square AND shading is a Latin square (every shape-shading pair appears once)
D4S = ['square', 'star', 'circle']
D4F = ['white', 'hatch', 'dark']
def d4(r, c, k=None, f=None):
    kk = D4S[(r + c) % 3] if k is None else k
    return [Item(kk, r=27 if kk != 'square' else 30, fill=D4F[(r + 2 * c) % 3] if f is None else f)]
# answer (0, 2): circle, hatch
mpuzzle('ar-d4', d4, (0, 2), [d4(0, 2, f='white'), d4(0, 2, f='dark'), d4(0, 2, k='star'), d4(0, 2, k='square')], 'E')

# D5: size set by column (small, medium, large); shape and shading set by row
D5S = [('pentagon', 'mid'), ('diamond', 'white'), ('octagon', 'dots')]
D5R = [15, 23, 32]
def d5(r, c, size=None, row=None):
    k, f = D5S[r if row is None else row]
    return [Item(k, r=D5R[c] if size is None else size, fill=f)]
mpuzzle('ar-d5', d5, (2, 1), [d5(2, 1, size=15), d5(2, 1, size=32), d5(2, 1, row=1), [Item('octagon', r=23, fill='mid')]], 'B')

# D6: line angle is "one of each" (0, 45, 90 deg) in every row and column; number of dots = column number
D6A = [0, 45, 90]
def d6(r, c, ang=None, n=None):
    return [Item('line', 50, 40, 25, rot=D6A[(r + 2 * c) % 3] if ang is None else ang)] + \
        marks(c + 1 if n is None else n, 'dot', 'dark', 4.5, cy=84, per_row=3, gap=14)
# answer (1, 2): angle (1 + 4) % 3 = 2 -> 90, 3 dots
mpuzzle('ar-d6', d6, (1, 2), [d6(1, 2, ang=45), d6(1, 2, ang=0), d6(1, 2, n=2), d6(1, 2, ang=135)], 'A')

# D7: number of squares = row + column + 1 (1..5); their shading is "one of each" in each row and column
def d7(r, c, n=None, f=None):
    return marks(r + c + 1 if n is None else n, 'square', SH3[(r + 2 * c) % 3] if f is None else f, 7.5,
                 per_row=3, gap=19)
# answer (2, 2): 5 squares, shading (2 + 4) % 3 = 0 -> white
mpuzzle('ar-d7', d7, (2, 2), [d7(2, 2, n=4), d7(2, 2, n=6), d7(2, 2, f='dark'), d7(2, 2, f='light')], 'E')

# D8: flag turns 90 deg clockwise along rows and down columns; shading fixed for each row
D8F = ['hatch', 'white', 'dark']
def d8(r, c, rot=None, f=None, flip=False):
    return [Item('flag', r=28, fill=D8F[r] if f is None else f, rot=90 * (r + c) if rot is None else rot, flip=flip)]
# answer (2, 1): rot 270, dark
mpuzzle('ar-d8', d8, (2, 1), [d8(2, 1, flip=True), d8(2, 1, rot=90), d8(2, 1, f='hatch'), d8(2, 1, rot=180)], 'C')

# ---------- Part E mini-test
# E9: shading fixed per column; shape fixed per row
E9S = ['triangle', 'square', 'octagon']
E9F = ['white', 'dark', 'hatch']
def e9(r, c, k=None, f=None):
    kk = E9S[r] if k is None else k
    return [Item(kk, r=28 if kk != 'square' else 30, fill=E9F[c] if f is None else f)]
mpuzzle('ar-t1', e9, (1, 1), [e9(1, 1, f='white'), e9(1, 1, k='triangle'), e9(1, 1, f='hatch'), e9(1, 1, k='octagon')], 'B')

# E10: dot in a corner, "one of each" of TL, TR, BR across rows and columns; centre shape fixed per row
E10C = ['TL', 'TR', 'BR']
E10S = [('circle', 'light'), ('diamond', 'light'), ('hexagon', 'light')]
def e10(r, c, corner=None, row=None):
    k, f = E10S[r if row is None else row]
    x, y = CORNER[E10C[(r + c) % 3] if corner is None else corner]
    return [Item(k, 50, 50, 18, f), Item('dot', x, y, 7)]
# answer (2, 0): BR, hexagon
mpuzzle('ar-t2', e10, (2, 0), [e10(2, 0, corner='BL'), e10(2, 0, corner='TL'), e10(2, 0, row=1), e10(2, 0, corner='TR')], 'D')

# E11: number of lines through the centre is "one of each" (1, 2, 3); ring shading fixed per column
E11F = ['white', 'light', 'dots']
def e11(r, c, n=None, f=None):
    nn = ((r + c) % 3) + 1 if n is None else n
    return [Item('circle', r=36, fill=E11F[c] if f is None else f)] + \
        [Item('line', 50, 50, 30, rot=180 * k / nn) for k in range(nn)]
# answer (1, 2): n = 1, dots ring
mpuzzle('ar-t3', e11, (1, 2), [e11(1, 2, n=2), e11(1, 2, f='light'), e11(1, 2, n=3), e11(1, 2, n=1, f='white')], 'A')

# E12: kind of mark fixed per column; number of marks "one of each" (1, 2, 3) in rows and columns
E12K = [('dot', 'dark', 8), ('triangle', 'mid', 11), ('star', 'white', 12)]
def e12(r, c, n=None, col=None):
    k, f, s = E12K[c if col is None else col]
    return marks(((r + 2 * c) % 3) + 1 if n is None else n, k, f, s, gap=24)
# answer (2, 1): n = (2 + 2) % 3 + 1 = 2 triangles
mpuzzle('ar-t4', e12, (2, 1), [e12(2, 1, n=1), e12(2, 1, n=3), e12(2, 1, col=2), e12(2, 1, col=0)], 'E')

# ---------- Part G challenge
# G3: shape Latin, shading Latin, AND number of shapes fixed per row (row 1: 1, row 2: 2, row 3: 3)
G3S = ['circle', 'triangle', 'diamond']
G3F = ['white', 'mid', 'dark']
def g3(r, c, k=None, f=None, n=None):
    return marks(r + 1 if n is None else n, G3S[(r + c) % 3] if k is None else k,
                 G3F[(r + 2 * c) % 3] if f is None else f, 11, gap=26, per_row=3)
# answer (2, 2): triangle, white, 3
mpuzzle('ar-g1', g3, (2, 2), [g3(2, 2, n=2), g3(2, 2, f='mid'), g3(2, 2, k='diamond'), g3(2, 2, k='circle')], 'C')

# G4: an L turns 90 deg clockwise along each row and 90 deg ANTIclockwise down each column, so every
#     top-left to bottom-right diagonal points the same way; shading is "one of each" (r + c)
G4F = ['white', 'hatch', 'dark']
def g4(r, c, rot=None, f=None, flip=False):
    return [Item('L', r=28, fill=G4F[(r + c) % 3] if f is None else f,
                 rot=90 * (c - r) % 360 if rot is None else rot, flip=flip)]
# answer (2, 0): rot 180, shading (2) -> dark
mpuzzle('ar-g2', g4, (2, 0), [g4(2, 0, rot=0), g4(2, 0, f='white'), g4(2, 0, flip=True), g4(2, 0, rot=90)], 'D')

# ---------- Extension sheet
# X8: outer shape fixed per row; inner shape fixed per column; inner shading "one of each"
X8O = ['circle', 'square', 'hexagon']
X8I = ['triangle', 'circle', 'star']
def x8(r, c, outer=None, inner=None, f=None):
    o = X8O[r] if outer is None else outer
    i = X8I[c] if inner is None else inner
    return [Item(o, r=38 if o != 'square' else 44, fill='white'),
            Item(i, r=15, fill=SH3[(r + c) % 3] if f is None else f)]
# answer (1, 1): square with circle inside, shading (2) dark
mpuzzle('ar-x1', x8, (1, 1), [x8(1, 1, f='light'), x8(1, 1, inner='star'), x8(1, 1, outer='hexagon'), x8(1, 1, f='white')], 'B')

# X9: dot on the border moves 2 places clockwise along each row; each row starts 3 places on
def x9(r, c, p=None):
    x, y = EDGE8[(3 * r + 2 * c) % 8 if p is None else p]
    return [Item('square', 50, 50, 20, 'hatch'), Item('dot', x, y, 7)]
# answer (2, 2): (6 + 4) % 8 = 2 -> top right
mpuzzle('ar-x2', x9, (2, 2), [x9(0, 0, p=1), x9(0, 0, p=0), x9(0, 0, p=3), x9(0, 0, p=4)], 'D')

# X10: in each row, the dots in column 3 = dots in column 1 + dots in column 2
X10 = [[1, 2, 3], [2, 2, 4], [3, 1, 4]]
def x10(r, c, n=None, f='dark'):
    return [Item('hexagon', r=40, fill='white')] + marks(X10[r][c] if n is None else n, 'dot', f, 5.5, per_row=3, gap=15)
assert all(row[0] + row[1] == row[2] for row in X10)
# answer (2, 2): 4 dots (dark)
mpuzzle('ar-x3', x10, (2, 2), [x10(2, 2, n=3), x10(2, 2, n=2), x10(2, 2, n=5), x10(2, 2, f='mid')], 'C')

# ---------- Home set
# H1: shape fixed per row; shading fixed per column
H1S = ['kite', 'pentagon', 'circle']
H1F = ['hatch', 'white', 'mid']
def h1(r, c, k=None, f=None):
    return [Item(H1S[r] if k is None else k, r=28, fill=H1F[c] if f is None else f)]
mpuzzle('ar-h1', h1, (2, 2), [h1(2, 2, f='white'), h1(2, 2, k='pentagon'), h1(2, 2, f='hatch'), h1(2, 2, k='kite')], 'C')

# H2: number of dots "one of each" (1, 2, 3) in every row and column
def h2(r, c, n=None):
    return marks(((r + c) % 3) + 1 if n is None else n, 'dot', 'dark', 7, gap=22)
# answer (0, 1): 2 dots
mpuzzle('ar-h2', h2, (0, 1), [marks(1, 'dot', 'dark', 7, gap=22), marks(3, 'dot', 'dark', 7, gap=22),
                               marks(4, 'dot', 'dark', 7, gap=22), marks(2, 'dot', 'mid', 7, gap=22)], 'A')

# H3: arrow direction "one of each" (up, right, down) in every row and column
def h3(r, c, rot=None):
    return [Item('arrow', r=30, fill='hatch', rot=90 * ((r + 2 * c) % 3) if rot is None else rot)]
# answer (1, 1): (1 + 2) % 3 = 0 -> up
mpuzzle('ar-h3', h3, (1, 1), [h3(0, 0, rot=90), h3(0, 0, rot=180), h3(0, 0, rot=270), [Item('arrow', r=30, fill='white', rot=0)]], 'E')

# H4: size fixed per row (small, medium, large); shading "one of each"
H4R = [14, 22, 31]
def h4(r, c, size=None, f=None):
    return [Item('hexagon', r=H4R[r] if size is None else size, fill=SH3[(r + c) % 3] if f is None else f)]
# answer (2, 1): large, shading (3 % 3 = 0) white
mpuzzle('ar-h4', h4, (2, 1), [h4(2, 1, size=22), h4(2, 1, f='dark'), h4(2, 1, f='light'), h4(2, 1, size=14)], 'B')

# H5: shape "one of each"; number fixed per column (1, 2, 3)
H5S = ['triangle', 'circle', 'square']
def h5(r, c, k=None, n=None):
    return marks(c + 1 if n is None else n, H5S[(r + c) % 3] if k is None else k, 'light', 10, gap=26)
# answer (1, 0): circle, 1
mpuzzle('ar-h5', h5, (1, 0), [h5(1, 0, k='triangle'), h5(1, 0, n=2), h5(1, 0, k='square'), h5(1, 0, n=3)], 'D')

# H6: position (left, centre, right) "one of each"; shading fixed per row
H6X = [27, 50, 73]
H6F = ['dark', 'white', 'cross']
def h6(r, c, x=None, f=None):
    return [Item('star', H6X[(r + 2 * c) % 3] if x is None else x, 50, 16, H6F[r] if f is None else f)]
# answer (2, 2): x index (2 + 4) % 3 = 0 -> left, cross
mpuzzle('ar-h6', h6, (2, 2), [h6(2, 2, x=50), h6(2, 2, x=76), h6(2, 2, f='white'), h6(2, 2, f='dark')], 'A')

# H7 (series, retrieval of S01): one more side each step; shading alternates dark / white
H7K = ['triangle', 'square', 'pentagon']
# 3, 4, 5 sides -> 6 sides (hexagon), shading dark, white, dark -> white
h7f = [[Item(k, r=28 if k != 'square' else 30, fill=('dark', 'white')[i % 2])] for i, k in enumerate(H7K)]
spuzzle('ar-h7', h7f, [[Item('hexagon', r=28, fill='dark')], [Item('octagon', r=28, fill='white')],
                       [Item('pentagon', r=28, fill='white')], [Item('square', r=30, fill='white')]],
        [Item('hexagon', r=28, fill='white')], 'E')

# H8: dot jumps 3 places clockwise round the 8 border positions: 0, 3, 6, 1 -> 4
def h8(p):
    x, y = EDGE8[p]
    return [Item('circle', 50, 50, 18, 'light'), Item('dot', x, y, 7)]
spuzzle('ar-h8', [h8(p) for p in (0, 3, 6, 1)], [h8(2), h8(5), h8(7), h8(3)], h8(4), 'C')

# H9: chevron turns 45 deg anticlockwise; dots below go up by one
def h9(rot, n):
    return [Item('chevron', 50, 40, 22, 'mid', rot=rot)] + marks(n, 'dot', 'dark', 4.5, cy=84, per_row=5, gap=13)
spuzzle('ar-h9', [h9(r, n) for r, n in ((0, 1), (315, 2), (270, 3), (225, 4))],
        [h9(135, 5), h9(180, 4), h9(270, 5), h9(0, 5)], h9(180, 5), 'B')

# ---------- Writing stimulus (not a puzzle): a packed skate park beside an empty, fenced-off one
def stimulus():
    import random
    rng = random.Random(7)
    INK = '#262626'
    o = []
    A = o.append
    W, H = 700, 450
    # background: a low line of roofs and two gum trees, very light
    for x in (10, 120, 250, 520, 610):
        A(f'<path d="M{x},150 v-30 l40,-24 l40,24 v30" fill="#f2f2f2" stroke="#9a9a9a" stroke-width="1.4"/>')
    for tx in (205, 470):
        A(f'<path d="M{tx},200 C{tx-4},170 {tx+6},150 {tx},120" stroke="#9a9a9a" stroke-width="5" fill="none"/>')
        for dx, dy, r in ((-22, -12, 22), (14, -22, 24), (0, -40, 20), (26, 0, 16), (-30, 8, 14)):
            A(f'<circle cx="{tx+dx}" cy="{120+dy}" r="{r}" fill="#f2f2f2" stroke="#9a9a9a" stroke-width="1.4"/>')
    # ground
    A(f'<rect x="0" y="200" width="{W}" height="{H-200}" fill="#ffffff"/>')
    A(f'<line x1="0" y1="200" x2="{W}" y2="200" stroke="#9a9a9a" stroke-width="1.5"/>')
    # LEFT park: worn concrete slab
    A('<path d="M10,215 L330,215 L345,420 L0,420 Z" fill="#e6e6e6" stroke="#555" stroke-width="2"/>')
    # cracks and stains on the old slab
    for d in ('M60,300 l18,14 l-6,20', 'M250,380 l14,-10 l12,8', 'M170,240 l-8,16'):
        A(f'<path d="{d}" stroke="#777" stroke-width="1.2" fill="none"/>')
    # quarter pipe on the left
    A('<path d="M12,218 L12,330 L95,330 C55,330 30,300 26,218 Z" fill="#9a9a9a" stroke="#333" stroke-width="2.2"/>')
    A('<line x1="8" y1="218" x2="34" y2="218" stroke="#333" stroke-width="4"/>')
    # funbox
    A('<path d="M150,330 L180,300 L250,300 L280,330 Z" fill="#c8c8c8" stroke="#333" stroke-width="2.2"/>')
    A('<line x1="196" y1="300" x2="196" y2="285" stroke="#333" stroke-width="2"/><line x1="236" y1="300" x2="236" y2="285" stroke="#333" stroke-width="2"/><line x1="190" y1="285" x2="242" y2="285" stroke="#333" stroke-width="3"/>')
    # graffiti-style scribble tag on funbox side (abstract)
    A('<path d="M170,322 q8,-10 14,0 t14,0 t14,0" stroke="#555" stroke-width="1.4" fill="none"/>')
    # bin overflowing
    A('<rect x="300" y="226" width="22" height="30" fill="#9a9a9a" stroke="#333" stroke-width="2"/><path d="M298,226 l6,-8 l8,5 l7,-7 l5,10" fill="#e6e6e6" stroke="#333" stroke-width="1.4"/>')
    A('<path d="M290,262 l9,3 l-2,6 l-9,-3 Z" fill="#fff" stroke="#333" stroke-width="1.2"/>')

    def board(x, y, rot=0):
        return (f'<g transform="translate({x},{y}) rotate({rot})"><rect x="-13" y="-2.5" width="26" height="5" rx="2.5" fill="#262626"/>'
                f'<circle cx="-8" cy="4.5" r="2.6" fill="#fff" stroke="#262626" stroke-width="1.4"/>'
                f'<circle cx="8" cy="4.5" r="2.6" fill="#fff" stroke="#262626" stroke-width="1.4"/></g>')

    def person(x, y, pose='stand', top='#9a9a9a', s=1.0, helmet=False, facing=1):
        """y = feet level."""
        g = []
        k = s
        st = f'stroke="{INK}" stroke-width="{2.4*k:.1f}" stroke-linecap="round" fill="none"'
        if pose == 'sit':     # sitting on an edge, legs dangling
            hip = (x, y - 4 * k)
            g.append(f'<path d="M{hip[0]},{hip[1]} l{9*k*facing},0 l{2*k*facing},{14*k}" {st}/>')
            g.append(f'<path d="M{hip[0]},{hip[1]} l{6*k*facing},{1*k} l{5*k*facing},{14*k}" {st}/>')
            sh = (x, y - 24 * k)
        else:
            bend = 6 * k if pose in ('skate', 'air') else 0
            hip = (x, y - 20 * k + bend)
            if pose == 'air':
                g.append(f'<path d="M{x-6*k},{y-4*k} L{x-4*k},{hip[1]-2*k} L{x+5*k},{y-6*k}" {st}/>')
            else:
                g.append(f'<path d="M{x-5*k},{y} L{hip[0]},{hip[1]} L{x+5*k},{y}" {st}/>')
            sh = (x + (3 * k * facing if pose == 'skate' else 0), hip[1] - 18 * k)
        # torso
        g.append(f'<path d="M{hip[0]-5*k},{hip[1]} L{sh[0]-6*k},{sh[1]} L{sh[0]+6*k},{sh[1]} L{hip[0]+5*k},{hip[1]} Z" fill="{top}" stroke="{INK}" stroke-width="{1.8*k:.1f}" stroke-linejoin="round"/>')
        # arms
        if pose in ('skate', 'air'):
            g.append(f'<path d="M{sh[0]-5*k},{sh[1]+3*k} l{-12*k},{-6*k} M{sh[0]+5*k},{sh[1]+3*k} l{12*k},{4*k}" {st}/>')
        elif pose == 'cheer':
            g.append(f'<path d="M{sh[0]-5*k},{sh[1]+2*k} l{-6*k},{-14*k} M{sh[0]+5*k},{sh[1]+2*k} l{6*k},{-14*k}" {st}/>')
        elif pose == 'fence':  # hands up holding the fence (facing right)
            g.append(f'<path d="M{sh[0]+4*k},{sh[1]+3*k} l{12*k},{-4*k} M{sh[0]+3*k},{sh[1]+7*k} l{13*k},{2*k}" {st}/>')
        else:
            g.append(f'<path d="M{sh[0]-5*k},{sh[1]+3*k} l{-3*k},{15*k} M{sh[0]+5*k},{sh[1]+3*k} l{3*k},{15*k}" {st}/>')
        # head
        hx, hy = sh[0], sh[1] - 8 * k
        g.append(f'<circle cx="{hx}" cy="{hy}" r="{7*k:.1f}" fill="#fff" stroke="{INK}" stroke-width="{1.8*k:.1f}"/>')
        if helmet:
            g.append(f'<path d="M{hx-7.5*k},{hy} a{7.5*k},{7.5*k} 0 0 1 {15*k},0 Z" fill="#262626"/>')
        return '\n'.join(g)

    # people in the left park (crowded): skaters, sitters on the quarter-pipe deck, a queue, scooter kids
    A(board(70, 296, -35)); A(person(70, 290, 'skate', '#262626', helmet=True))          # dropping in
    A(board(215, 262, 8)); A(person(215, 255, 'air', '#e6e6e6', helmet=True))            # air over funbox
    A(board(130, 352)); A(person(130, 346, 'skate', '#9a9a9a', facing=-1))
    A(board(300, 372)); A(person(300, 366, 'skate', '#262626', helmet=True))
    A(person(42, 206, 'sit', '#e6e6e6', s=.85)); A(person(58, 210, 'stand', '#9a9a9a', s=.85))  # on deck
    for i, (qx, top) in enumerate(((95, '#262626'), (112, '#e6e6e6'), (129, '#9a9a9a'), (146, '#262626'), (163, '#e6e6e6'))):
        A(person(qx, 236 + (i % 2) * 2, 'stand', top, s=.9, helmet=i % 2 == 0))         # queue at the back
        A(board(qx + 2, 244 + (i % 2) * 2, 90)) if i in (1, 3) else None
    A(person(260, 410, 'cheer', '#e6e6e6')); A(person(235, 408, 'stand', '#9a9a9a'))
    # scooter kid
    A('<path d="M60,400 l26,0 M84,400 l-4,-30 l-6,0 m6,0 l6,0" stroke="#262626" stroke-width="2.4" fill="none"/>'
      '<circle cx="62" cy="403" r="3.5" fill="#fff" stroke="#262626" stroke-width="1.6"/><circle cx="84" cy="403" r="3.5" fill="#fff" stroke="#262626" stroke-width="1.6"/>')
    A(person(70, 397, 'stand', '#262626', s=.8, helmet=True))
    A(board(165, 402, -6)); A(person(165, 396, 'skate', '#e6e6e6', helmet=True, facing=-1))
    A(person(288, 322, 'sit', '#262626', s=.85)); A(person(108, 318, 'stand', '#e6e6e6', s=.9))
    A(person(318, 300, 'stand', '#9a9a9a', s=.9)); A(board(326, 306, 80))
    # a near-collision: board loose on the slab
    A(board(190, 392, 20))

    # path between the parks
    A('<path d="M340,200 L372,200 L392,450 L348,450 Z" fill="#ffffff" stroke="#9a9a9a" stroke-width="1.4"/>')
    # a kid on the path, hands on the fence, looking in
    A(person(368, 345, 'fence', '#9a9a9a', facing=1, helmet=True)); A(board(356, 352, 0))

    # RIGHT park: new smooth concrete, empty
    A('<path d="M385,215 L690,215 L700,420 L392,420 Z" fill="#f7f7f7" stroke="#555" stroke-width="2"/>')
    # empty bowl
    A('<ellipse cx="560" cy="300" rx="95" ry="38" fill="#e6e6e6" stroke="#333" stroke-width="2.2"/>')
    A('<path d="M470,300 C480,328 640,328 650,300" fill="none" stroke="#9a9a9a" stroke-width="1.6"/>')
    A('<ellipse cx="560" cy="306" rx="55" ry="18" fill="#c8c8c8" stroke="#555" stroke-width="1.4"/>')
    # clean ramp and rail
    A('<path d="M600,250 L680,250 L680,226 C660,226 625,236 600,250 Z" fill="#c8c8c8" stroke="#333" stroke-width="2"/>')
    A('<line x1="430" y1="380" x2="520" y2="380" stroke="#333" stroke-width="3"/><line x1="440" y1="380" x2="440" y2="395" stroke="#333" stroke-width="2"/><line x1="510" y1="380" x2="510" y2="395" stroke="#333" stroke-width="2"/>')
    # weeds pushing through the expansion joints
    for wx, wy in ((470, 360), (610, 395), (660, 340), (540, 245)):
        A(f'<path d="M{wx},{wy} l-4,-10 M{wx},{wy} l0,-13 M{wx},{wy} l5,-9" stroke="#555" stroke-width="1.4" fill="none"/>')
    # a single magpie on the rail
    A('<path d="M488,380 c-2,-8 6,-14 14,-12 l8,-2 l-4,5 c2,6 -4,9 -18,9 Z" fill="#262626"/><path d="M490,372 l-10,2" stroke="#262626" stroke-width="2.4"/>')
    # chain-link fence across the front and side of the right park
    A('<defs><pattern id="mesh" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
      '<rect width="10" height="10" fill="none"/><path d="M0,0 V10 M0,0 H10" stroke="#555" stroke-width="0.9"/></pattern></defs>')
    A('<rect x="378" y="250" width="318" height="130" fill="url(#mesh)" stroke="none" opacity="0.9"/>')
    for px in range(378, 700, 53):
        A(f'<line x1="{px}" y1="246" x2="{px}" y2="384" stroke="#262626" stroke-width="3.2"/>')
    A('<line x1="378" y1="250" x2="698" y2="250" stroke="#262626" stroke-width="2.6"/>')
    # gate with chain and padlock
    A('<path d="M431,300 q8,10 0,20 q-8,10 0,20" stroke="#262626" stroke-width="3" fill="none"/>')
    A('<rect x="424" y="336" width="14" height="12" rx="2" fill="#262626"/><path d="M427,336 v-5 a4,4 0 0 1 8,0 v5" stroke="#262626" stroke-width="2.2" fill="none"/>')
    # sign on the fence
    A('<rect x="500" y="262" width="130" height="58" fill="#ffffff" stroke="#262626" stroke-width="2.4"/>')
    A('<text x="565" y="285" text-anchor="middle" font-size="17" font-weight="800" fill="#262626">CLOSED</text>')
    A('<text x="565" y="302" text-anchor="middle" font-size="10.5" fill="#262626">until further notice</text>')
    A('<text x="565" y="314" text-anchor="middle" font-size="9" fill="#555">By order of the Shire</text>')
    body = '\n'.join(x for x in o if x)
    svg_text = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 70 {W} {H-70}" width="{W}" height="{H-70}" '
                f'font-family="Inter, Arial, sans-serif">\n<rect y="70" width="{W}" height="{H-70}" fill="#ffffff"/>\n{body}\n</svg>\n')
    save(os.path.join(OUT, 'stimulus-skate-parks-large.svg'), svg_text)


stimulus()


for k, v in ANSWERS.items():
    print(k, v)
