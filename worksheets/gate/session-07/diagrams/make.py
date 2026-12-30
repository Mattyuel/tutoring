"""Session 7 abstract-reasoning diagrams (timed mixed practice A; revised Dec 2026: AR banks for the
Extension Sheet and an 11-puzzle home sprint). Run from the repo root:
    python3 worksheets/gate/session-07/diagrams/make.py
Every puzzle asserts that its intended answer is the only matching option (check_unique in
tools/gate_ar.py). The ANSWERS printed at the end must match answers.md.

Session 7 is a timed session, so the puzzles use a COMPACT one-row layout (stem on the left,
options A-E on the right) built here from gate_ar's cell()/svg() helpers, so that 20 puzzles fit
on about three pages. Composite figures are rotated / reflected with transform() below, which moves
each mark's centre about the cell centre and turns the mark itself, so check_unique compares what
is actually drawn.
"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gate_ar  # noqa: E402
from gate_ar import Item, cell, svg, save, check_unique, same, LETTERS, INK, _poly  # noqa: E402

gate_ar.SHAPES['heptagon'] = _poly(7)   # local addition (runtime only; the shared file is untouched)

OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}
S = 60      # stem / option cell size
G = 46      # matrix cell size
CORNER = {'TL': (25, 25), 'TR': (75, 25), 'BR': (75, 75), 'BL': (25, 75)}
EDGE8 = [(18, 18), (50, 18), (82, 18), (82, 50), (82, 82), (50, 82), (18, 82), (18, 50)]  # clockwise from TL


# ---------------------------------------------------------------- helpers
def dots(n, r=5, cx=50, cy=50, per_row=None, gap=15):
    if n == 0:
        return []
    per_row = per_row or (n if n <= 4 else 3)
    rows = [min(per_row, n - i) for i in range(0, n, per_row)]
    y0 = cy - (len(rows) - 1) * gap / 2
    out = []
    for ri, k in enumerate(rows):
        x0 = cx - (k - 1) * gap / 2
        out += [Item('dot', x0 + j * gap, y0 + ri * gap, r) for j in range(k)]
    return out


def transform(items, rot=0, mirror=False):
    """Rotate a composite figure clockwise by rot (multiple of 90) about the cell centre;
    mirror=True reflects it in a vertical mirror line first."""
    out = []
    for it in items:
        x, y, r, fl = it.x, it.y, it.rot, it.flip
        if mirror:
            x, r, fl = 100 - x, -r, not fl
        for _ in range(int(rot // 90) % 4):
            x, y = 100 - y, x      # 90 deg clockwise on screen (y down)
        out.append(Item(it.kind, x, y, it.r, it.fill, (r + rot) % 360, fl, it.stroke, it.label))
    return out


def xor(a, b):
    """Overlay where marks that appear in both figures cancel out."""
    return [i for i in a if not any(same([i], [j]) for j in b)] + [j for j in b if not any(same([j], [i]) for i in a)]


def compact(tokens, options, size=S):
    """One-row puzzle: tokens drawn left to right ('cell', items) | ('q',) | ('txt', s) | ('grid', rows),
    then a divider, then options A-E with letters underneath."""
    gap, tw = 8, 26
    widths, heights = [], []
    for t in tokens:
        if t[0] in ('cell', 'q'):
            widths.append(size); heights.append(size)
        elif t[0] == 'txt':
            widths.append(tw if len(t[1]) <= 1 else 34); heights.append(size)
        else:
            widths.append(len(t[1][0]) * G); heights.append(len(t[1]) * G)
    stem_w = sum(widths) + gap * (len(tokens) - 1)
    opt_w = 5 * size + 4 * 12
    h_core = max(max(heights), size + 22)
    W = 10 + stem_w + 36 + opt_w + 10
    H = h_core + 16
    body = []
    x = 10
    for t, w, h in zip(tokens, widths, heights):
        y = 8 + (h_core - h) / 2
        if t[0] == 'cell':
            body.append(cell(t[1], x, y, size))
        elif t[0] == 'q':
            body.append(cell(None, x, y, size, qmark=True))
        elif t[0] == 'txt':
            body.append(f'<text x="{x + w / 2}" y="{y + size / 2 + 6}" text-anchor="middle" font-size="{17 if len(t[1]) <= 1 else 14}" font-weight="700" fill="{INK}">{t[1]}</text>')
        else:
            for r, row in enumerate(t[1]):
                for c, g in enumerate(row):
                    body.append(cell(g, x + c * G, y + r * G, G, qmark=g is None))
        x += w + gap
    sep = x - gap + 18
    body.append(f'<line x1="{sep}" y1="8" x2="{sep}" y2="{8 + h_core}" stroke="#bdbdbd" stroke-width="1.4"/>')
    ox = sep + 18
    oy = 8 + (h_core - size - 22) / 2
    for i, o in enumerate(options):
        body.append(cell(o, ox + i * (size + 12), oy, size, label=LETTERS[i]))
    return svg(round(W), round(H), '\n'.join(body))


def oddrow(figs, size=S):
    W = 640          # full width, so the puzzle sits on its own line like the others
    x0 = (W - (5 * size + 4 * 18)) / 2
    body = [cell(f, x0 + i * (size + 18), 8, size, label=LETTERS[i]) for i, f in enumerate(figs)]
    return svg(W, size + 36, '\n'.join(body))


def put(name, tokens, options, answer, letter):
    check_unique(answer, options, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), compact(tokens, options))


def seq(name, frames, options, answer, letter):
    put(name, [('cell', f) for f in frames] + [('q',)], options, answer, letter)


def mat(name, grid, options, answer, letter):
    put(name, [('grid', grid)], options, answer, letter)


def ana(name, a, b, c, options, answer, letter):
    put(name, [('cell', a), ('txt', '→'), ('cell', b), ('txt', 'as'), ('cell', c), ('txt', '→'), ('q',)],
        options, answer, letter)


def odd(name, figs, letter, check):
    """check(fig) -> True if the figure obeys the shared rule; exactly the odd letter must fail."""
    fails = [LETTERS[i] for i, f in enumerate(figs) if not check(f)]
    assert fails == [letter], (name, fails)
    sigs = [repr(gate_ar.signature(f)) for f in figs]
    assert len(set(sigs)) == 5, name
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), oddrow(figs))


SIDES = {'triangle': 3, 'square': 4, 'diamond': 4, 'pentagon': 5, 'hexagon': 6, 'heptagon': 7, 'octagon': 8}

# ================================================================ SET 3 (worksheet): 20 puzzles
# AR1 series: arrow turns 45 deg clockwise each step: 0, 45, 90, 135 -> 180
seq('ar-01', [[Item('arrow', fill='dark', rot=r)] for r in (0, 45, 90, 135)],
    [[Item('arrow', fill='dark', rot=r)] for r in (225, 0, 135, 180, 270)], [Item('arrow', fill='dark', rot=180)], 'D')

# AR2 series: dots go up by 2: 1, 3, 5, 7 -> 9
seq('ar-02', [dots(n) for n in (1, 3, 5, 7)], [dots(n) for n in (8, 9, 10, 7, 11)], dots(9), 'B')

# AR3 series: dot moves clockwise round the corners; centre square alternates white / dark
def c3(corner, f):
    x, y = CORNER[corner]
    return [Item('square', 50, 50, 17, f), Item('dot', x + (-7 if x < 50 else 7), y + (-7 if y < 50 else 7), 7)]
seq('ar-03', [c3(c, f) for c, f in (('TL', 'white'), ('TR', 'dark'), ('BR', 'white'), ('BL', 'dark'))],
    [c3('TL', 'dark'), c3('TR', 'white'), c3('BL', 'white'), c3('BR', 'dark'), c3('TL', 'white')], c3('TL', 'white'), 'E')

# AR4 series: one more side each step; shading cycles white -> light -> dark
k4 = [('triangle', 'white'), ('square', 'light'), ('pentagon', 'dark'), ('hexagon', 'white')]
seq('ar-04', [[Item(k, fill=f, r=30)] for k, f in k4],
    [[Item(k, fill=f, r=30)] for k, f in (('heptagon', 'light'), ('octagon', 'light'), ('heptagon', 'dark'),
                                           ('hexagon', 'light'), ('heptagon', 'white'))],
    [Item('heptagon', fill='light', r=30)], 'A')

# AR5 matrix: shape is the same along each row; shading is the same down each column
SH5, F5 = ('circle', 'triangle', 'square'), ('white', 'hatch', 'dark')
g5 = [[[Item(SH5[r], fill=F5[c], r=27)] for c in range(3)] for r in range(3)]
g5[2][2] = None
a5 = [Item('square', fill='dark', r=27)]
mat('ar-05', g5, [[Item('square', fill='hatch', r=27)], [Item('triangle', fill='dark', r=27)], a5,
                  [Item('circle', fill='dark', r=27)], [Item('square', fill='white', r=27)]], a5, 'C')

# AR6 matrix: each row has one circle-set, one triangle-set, one square-set; column c has c+1 shapes
def many(kind, n):
    xs = {1: [50], 2: [32, 68], 3: [22, 50, 78]}[n]
    return [Item(kind, x, 52, 12, 'light') for x in xs]
R6 = [('circle', 'triangle', 'square'), ('triangle', 'square', 'circle'), ('square', 'circle', 'triangle')]
g6 = [[many(R6[r][c], c + 1) for c in range(3)] for r in range(3)]
g6[2][2] = None
a6 = many('triangle', 3)
mat('ar-06', g6, [many('triangle', 2), many('square', 3), many('circle', 3), many('triangle', 1), a6], a6, 'E')

# AR7 matrix (overlay): column 3 = column 1 and column 2 drawn on top of each other
L = lambda rot: Item('line', 50, 50, 34, rot=rot)
ring = Item('circle', 50, 50, 16, 'none')
dotT = Item('dot', 50, 16, 6)
r7 = [([L(0)], [L(90)]), ([ring], [L(45)]), ([L(45)], [L(135), dotT])]
g7 = [[a, b, a + b] for a, b in r7]
a7 = g7[2][2]
g7[2][2] = None
mat('ar-07', g7, [[L(45), L(135)], a7, [L(45), L(135), dotT, ring], [L(135), dotT], [L(0), L(90), dotT]], a7, 'B')

# AR8 matrix (overlay, cancel): column 3 = columns 1 and 2 overlaid, lines that appear in both disappear
T, B_, Lf, Rt = (Item('line', 50, 18, 30, rot=90), Item('line', 50, 82, 30, rot=90),
                 Item('line', 18, 50, 30, rot=0), Item('line', 82, 50, 30, rot=0))
D1 = Item('line', 50, 50, 30, rot=45)
r8 = [([T, Lf], [Lf, B_]), ([D1, Rt], [Rt, T]), ([T, Lf, D1], [T, Rt, D1])]
g8 = [[a, b, xor(a, b)] for a, b in r8]
a8 = g8[2][2]
assert same(a8, [Lf, Rt])
g8[2][2] = None
mat('ar-08', g8, [[T, Lf, Rt, D1], [T, D1], [Lf, Rt, T], a8, [Lf, Rt, D1]], a8, 'D')

# AR9 odd one out: four are the same flag turned; one is a mirror image
odd('ar-09', [[Item('flag', fill='dark', rot=90, flip=True, r=30)], [Item('flag', fill='dark', rot=0, r=30)],
              [Item('flag', fill='dark', rot=180, r=30)], [Item('flag', fill='dark', rot=270, r=30)],
              [Item('flag', fill='dark', rot=45, r=30)]], 'A', lambda f: not f[0].flip)

# AR10 odd one out: the inner (dark) shape has one side fewer than the outer shape
def nest(o, i):
    return [Item(o, 50, 50, 42, 'white'), Item(i, 50, 53 if i == 'triangle' else 50, 22, 'dark')]
odd('ar-10', [nest('hexagon', 'pentagon'), nest('square', 'triangle'), nest('pentagon', 'triangle'),
              nest('octagon', 'heptagon'), nest('heptagon', 'hexagon')], 'C',
    lambda f: SIDES[f[0].kind] - SIDES[f[1].kind] == 1)

# AR11 odd one out: the arrow points at the dot
def ad(rot, corner):
    x, y = CORNER[corner]
    return [Item('arrow', 50, 50, 20, 'light', rot=rot), Item('dot', x + (-8 if x < 50 else 8), y + (-8 if y < 50 else 8), 7)]
POINTS = {315: 'TL', 45: 'TR', 135: 'BR', 225: 'BL'}
f11 = [ad(315, 'TL'), ad(45, 'BL'), ad(135, 'BR'), ad(225, 'BL'), ad(45, 'TR')]
def points_at_dot(f):
    cx, cy = CORNER[POINTS[f[0].rot]]
    return (cx < 50) == (f[1].x < 50) and (cy < 50) == (f[1].y < 50)
odd('ar-11', f11, 'B', points_at_dot)

# AR12 analogy: turn 90 deg clockwise AND swap dark <-> white
a12 = [Item('L', fill='white', rot=180, r=28)]
ana('ar-12', [Item('arrow', fill='dark', r=28)], [Item('arrow', fill='white', rot=90, r=28)], [Item('L', fill='dark', rot=90, r=28)],
    [[Item('L', fill='dark', rot=180, r=28)], [Item('L', fill='white', rot=0, r=28)], [Item('L', fill='white', rot=180, flip=True, r=28)],
     [Item('L', fill='white', rot=90, r=28)], a12], a12, 'E')

# AR13 analogy: the shape gains one side and the number of dots doubles
def sd(k, n):
    return [Item(k, 50, 50, 40, 'white')] + dots(n, r=4, cy=54, gap=12)
a13 = sd('pentagon', 6)
ana('ar-13', sd('triangle', 2), sd('square', 4), sd('square', 3),
    [a13, sd('pentagon', 5), sd('square', 6), sd('hexagon', 6), sd('pentagon', 4)], a13, 'A')

# AR14 analogy: big and small shapes swap sizes; each shape keeps its own shading
def bs(big, bf, small, sf):
    return [Item(big, 50, 50, 38, bf), Item(small, 50, 53 if small == 'triangle' else 50, 14, sf)]
a14 = bs('circle', 'white', 'triangle', 'hatch')
ana('ar-14', bs('circle', 'white', 'square', 'dark'), bs('square', 'dark', 'circle', 'white'), bs('triangle', 'hatch', 'circle', 'white'),
    [bs('circle', 'hatch', 'triangle', 'white'), bs('triangle', 'hatch', 'circle', 'white'), bs('circle', 'white', 'triangle', 'dark'),
     a14, bs('square', 'white', 'triangle', 'hatch')], a14, 'D')

# AR15 rotation: which option is the figure turned 90 deg clockwise?
fig15 = [Item('L', 46, 54, 24, 'mid'), Item('dot', 78, 22, 7)]
a15 = transform(fig15, 90)
put('ar-15', [('cell', fig15), ('txt', '↻ 90°')],
    [transform(fig15, 270), transform(fig15, 0, mirror=True), a15, transform(fig15, 180),
     transform([fig15[0]], 90) + [Item('dot', 78, 22, 7)]], a15, 'C')

# AR16 reflection: which option is the mirror image in a vertical mirror line?
fig16 = [Item('flag', 40, 50, 26, 'hatch'), Item('dot', 78, 78, 7)]
a16 = transform(fig16, 0, mirror=True)
put('ar-16', [('cell', fig16), ('txt', '| mirror')],
    [a16, transform(fig16, 180), fig16, transform([fig16[0]], 0, mirror=True) + [fig16[1]],
     transform(transform(fig16, 0, mirror=True), 180)], a16, 'A')

# AR17 series: dot moves 1 place clockwise round 8 border positions; ring moves 2 places anticlockwise
def c17(d, w):
    (dx, dy), (wx, wy) = EDGE8[d], EDGE8[w]
    return [Item('circle', wx, wy, 11, 'white'), Item('dot', dx, dy, 6)]
seq('ar-17', [c17(d, w) for d, w in ((0, 5), (1, 3), (2, 1), (3, 7))],
    [c17(4, 7), c17(3, 5), c17(5, 4), c17(4, 1), c17(4, 5)], c17(4, 5), 'E')

# AR18 overlay: figure 1 placed on top of figure 2 (see-through)
f18a = [Item('circle', 50, 50, 22, 'none'), Item('line', 50, 50, 36, rot=0)]
f18b = [Item('square', 50, 50, 34, 'none'), Item('line', 50, 50, 36, rot=90), Item('dot', 76, 24, 6)]
a18 = f18a + f18b
put('ar-18', [('cell', f18a), ('txt', '+'), ('cell', f18b), ('txt', '='), ('q',)],
    [f18a + f18b[:2], a18, f18a + [f18b[0], Item('line', 50, 50, 36, rot=45), f18b[2]],
     [f18a[1]] + f18b, f18a + [Item('diamond', 50, 50, 40, 'none'), f18b[1], f18b[2]]], a18, 'B')

# AR19 series (3 rules): arrow turns 90 deg anticlockwise; dots underneath go up by 1; arrow shading white -> light -> dark
def c19(rot, n, f):
    return [Item('arrow', 50, 38, 22, f, rot=rot)] + dots(n, r=4, cy=84, per_row=5, gap=12)
FL = ('white', 'light', 'dark')
seq('ar-19', [c19((360 - 90 * i) % 360, i + 1, FL[i % 3]) for i in range(4)],
    [c19(0, 5, 'dark'), c19(90, 5, 'light'), c19(0, 4, 'light'), c19(0, 5, 'light'), c19(180, 5, 'light')],
    c19(0, 5, 'light'), 'D')

# AR20 matrix (3 rules): shape by row; turn by column (0, 90, 180); shading shifts along each row
SH20, F20 = ('triangle', 'arrow', 'flag'), ('white', 'hatch', 'dark')
g20 = [[[Item(SH20[r], fill=F20[(r + c) % 3], rot=90 * c, r=26)] for c in range(3)] for r in range(3)]
a20 = g20[2][2]
assert a20[0].fill == 'hatch' and a20[0].rot == 180
g20[2][2] = None
mat('ar-20', g20, [[Item('flag', fill='hatch', rot=90, r=26)], [Item('flag', fill='dark', rot=180, r=26)], a20,
                   [Item('flag', fill='hatch', rot=180, flip=True, r=26)], [Item('arrow', fill='hatch', rot=180, r=26)]], a20, 'C')

# ================================================================ Fast-finisher bank (3)
# X-AR1 matrix (cancel overlay with dots): column 3 = columns 1 and 2, dots in both places vanish
P9 = [(25, 25), (50, 25), (75, 25), (25, 50), (50, 50), (75, 50), (25, 75), (50, 75), (75, 75)]
dp = lambda idx: [Item('dot', *P9[i], 6) for i in idx]
rx = [(dp([0, 4, 8]), dp([2, 4, 6])), (dp([1, 3, 5]), dp([3, 5, 7])), (dp([0, 1, 2, 4]), dp([2, 4, 6, 7]))]
gx = [[a, b, xor(a, b)] for a, b in rx]
ax1 = gx[2][2]
assert same(ax1, dp([0, 1, 6, 7]))
gx[2][2] = None
mat('ar-x1', gx, [dp([0, 1, 2, 4, 6, 7]), ax1, dp([2, 4]), dp([0, 1, 6]), dp([0, 2, 6, 8])], ax1, 'B')

# X-AR2 series: shape cycles every 3 (circle, square, triangle); shading cycles every 2 (dark, white);
# size grows every step
def c2(k, f, r):
    return [Item(k, 50, 52 if k == 'triangle' else 50, r, f)]
KS, FS = ('circle', 'square', 'triangle'), ('dark', 'white')
seq('ar-x2', [c2(KS[i % 3], FS[i % 2], 14 + 5 * i) for i in range(5)][1:],
    [c2('triangle', 'dark', 39), c2('square', 'white', 39), c2('triangle', 'white', 34), c2('triangle', 'white', 39),
     c2('circle', 'white', 39)], c2('triangle', 'white', 39), 'D')

# X-AR3 analogy: reflect in a vertical mirror AND every shading moves one step: white -> dark, dark -> hatch
def x3(f1, f2):
    return [Item('flag', 38, 50, 24, f1), Item('triangle', 76, 74, 11, f2)]
ax3 = transform([Item('L', 40, 50, 24, 'dark'), Item('circle', 76, 24, 10, 'hatch')], 0, mirror=True)
ana('ar-x3', x3('white', 'dark'), transform(x3('dark', 'hatch'), 0, mirror=True),
    [Item('L', 40, 50, 24, 'white'), Item('circle', 76, 24, 10, 'dark')],
    [ax3, [Item('L', 40, 50, 24, 'dark'), Item('circle', 76, 24, 10, 'hatch')],
     transform([Item('L', 40, 50, 24, 'hatch'), Item('circle', 76, 24, 10, 'dark')], 0, mirror=True),
     transform([Item('L', 40, 50, 24, 'dark'), Item('circle', 76, 24, 10, 'hatch')], 180),
     transform([Item('L', 40, 50, 24, 'white'), Item('circle', 76, 24, 10, 'dark')], 0, mirror=True)], ax3, 'A')

# X-AR4 matrix (2 rules): number of shapes = row (1, 2, 3); shading by column; shape once per row and column
def manyf(kind, n, f):
    xs = {1: [50], 2: [32, 68], 3: [22, 50, 78]}[n]
    return [Item(kind, x, 52, 11, f) for x in xs]
K4 = [('circle', 'triangle', 'square'), ('square', 'circle', 'triangle'), ('triangle', 'square', 'circle')]
F4 = ('white', 'light', 'dark')
g4 = [[manyf(K4[r][c], r + 1, F4[c]) for c in range(3)] for r in range(3)]
ax4 = g4[2][2]
g4[2][2] = None
mat('ar-x4', g4, [manyf('circle', 2, 'dark'), manyf('square', 3, 'dark'), ax4, manyf('circle', 3, 'light'),
                  manyf('triangle', 3, 'dark')], ax4, 'C')

# X-AR5 odd one out: the number of dots equals the number of sides, except E (pentagon, 4 dots)
p5 = [('triangle', 3), ('pentagon', 5), ('square', 4), ('hexagon', 6), ('pentagon', 4)]
f5 = [[Item(k, 50, 54 if k == 'triangle' else 50, 42, 'white')] + dots(n, r=4, cy=60 if k == 'triangle' else 50, gap=12)
      for k, n in p5]
odd('ar-x5', f5, 'E', lambda f: SIDES[f[0].kind] == len(f) - 1)

# X-AR6 series (3 rules): dot jumps 3 places clockwise round 8 border positions; ring moves 1 place
# anticlockwise; centre arrow turns 90 deg clockwise
def c6(d, w, rot):
    (dx, dy), (wx, wy) = EDGE8[d], EDGE8[w]
    return [Item('arrow', 50, 50, 15, 'light', rot=rot), Item('circle', wx, wy, 10, 'white'), Item('dot', dx, dy, 6)]
seq('ar-x6', [c6(d, w, r) for d, w, r in ((0, 7, 0), (3, 6, 90), (6, 5, 180), (1, 4, 270))],
    [c6(4, 3, 0), c6(4, 5, 0), c6(2, 3, 0), c6(4, 3, 90), c6(1, 3, 0)], c6(4, 3, 0), 'A')

# X-AR7 analogy (2 changes): turn 90 deg anticlockwise AND one more dot underneath
def c7(kind, rot, n, fill, flip=False):
    return [Item(kind, 50, 40, 22, fill, rot=rot, flip=flip)] + dots(n, r=4, cy=84, per_row=5, gap=12)
ax7 = c7('flag', 270, 2, 'hatch')
ana('ar-x7', c7('arrow', 0, 2, 'dark'), c7('arrow', 270, 3, 'dark'), c7('flag', 0, 1, 'hatch'),
    [c7('flag', 90, 2, 'hatch'), c7('flag', 270, 1, 'hatch'), c7('flag', 270, 3, 'hatch'), ax7,
     c7('flag', 270, 2, 'hatch', flip=True)], ax7, 'D')

# X-AR8 rotation: which option is the figure turned 90 deg ANTIclockwise?
fx8 = [Item('L', 44, 52, 24, 'hatch'), Item('dot', 80, 20, 7), Item('square', 80, 80, 8, 'dark')]
ax8 = transform(fx8, 270)
put('ar-x8', [('cell', fx8), ('txt', '↺ 90°')],
    [transform(fx8, 90), ax8, transform(fx8, 0, mirror=True), transform(fx8, 180),
     transform([fx8[0]], 270) + fx8[1:]], ax8, 'B')

# ================================================================ Home set (8, timed 5 min)
# H1 series: triangle turns 90 deg clockwise; shading alternates dark / white
seq('ar-h1', [[Item('triangle', fill=('dark', 'white')[i % 2], rot=90 * i, r=28)] for i in range(4)],
    [[Item('triangle', fill='white', rot=0, r=28)], [Item('triangle', fill='dark', rot=90, r=28)],
     [Item('triangle', fill='dark', rot=0, r=28)], [Item('triangle', fill='dark', rot=180, r=28)],
     [Item('triangle', fill='light', rot=0, r=28)]], [Item('triangle', fill='dark', rot=0, r=28)], 'C')

# H2 matrix: dots in column 3 = dots in column 1 + dots in column 2
gh2 = [[dots(1, r=4, gap=11), dots(2, r=4, gap=11), dots(3, r=4, gap=11)],
       [dots(2, r=4, gap=11), dots(2, r=4, gap=11), dots(4, r=4, gap=11)],
       [dots(3, r=4, gap=11), dots(1, r=4, gap=11), None]]
mat('ar-h2', gh2, [dots(4), dots(3), dots(2), dots(5), dots(6)], dots(4), 'A')

# H3 odd one out: every figure is made of exactly three marks, except one with four
odd('ar-h3', [[Item('circle', 30, 30, 12, 'white'), Item('square', 70, 30, 12, 'dark'), Item('triangle', 50, 72, 14, 'light')],
              [Item('line', 50, 50, 30, rot=0), Item('line', 50, 50, 30, rot=90), Item('dot', 78, 78, 6)],
              [Item('star', 50, 40, 18, 'white'), Item('dot', 30, 80, 6), Item('dot', 70, 80, 6)],
              [Item('hexagon', 50, 50, 30, 'white'), Item('circle', 50, 50, 13, 'white'), Item('dot', 50, 50, 4.5)],
              [Item('square', 30, 30, 12, 'white'), Item('square', 70, 30, 12, 'white'), Item('square', 30, 70, 12, 'dark'),
               Item('square', 70, 70, 12, 'white')]], 'E', lambda f: len(f) == 3)

# H4 analogy: small and light -> large and dark
ana('ar-h4', [Item('square', fill='light', r=14)], [Item('square', fill='dark', r=32)], [Item('triangle', fill='light', r=16)],
    [[Item('triangle', fill='light', r=34)], [Item('triangle', fill='dark', r=34)], [Item('triangle', fill='dark', r=16)],
     [Item('square', fill='dark', r=32)], [Item('triangle', fill='dark', r=34, rot=180)]],
    [Item('triangle', fill='dark', r=34)], 'B')

# H5 rotation: which option is the figure turned 180 deg?
fh5 = [Item('arrow', 40, 50, 24, 'hatch', rot=0), Item('dot', 76, 22, 7), Item('square', 76, 76, 9, 'dark')]
ah5 = transform(fh5, 180)
put('ar-h5', [('cell', fh5), ('txt', '↻ 180°')],
    [transform(fh5, 90), transform(fh5, 0, mirror=True), transform(fh5, 270), ah5,
     transform([fh5[0]], 180) + fh5[1:]], ah5, 'D')

# H6 series: dot jumps 3 places clockwise round 8 border positions: 1, 4, 7, 2 -> 5
def ch6(p):
    x, y = EDGE8[p]
    return [Item('circle', 50, 50, 16, 'light'), Item('dot', x, y, 7)]
seq('ar-h6', [ch6(p) for p in (1, 4, 7, 2)], [ch6(5), ch6(3), ch6(6), ch6(4), ch6(0)], ch6(5), 'A')

# H7 overlay: figure 1 + figure 2 (see-through)
fh7a = [Item('triangle', 50, 54, 34, 'none')]
fh7b = [Item('circle', 50, 54, 14, 'none'), Item('line', 50, 50, 38, rot=90)]
ah7 = fh7a + fh7b
put('ar-h7', [('cell', fh7a), ('txt', '+'), ('cell', fh7b), ('txt', '='), ('q',)],
    [fh7a + [fh7b[0]], fh7b + [Item('triangle', 50, 54, 34, 'none', rot=180)], ah7, fh7a + [fh7b[1]],
     fh7a + [fh7b[0], Item('line', 50, 50, 38, rot=0)]], ah7, 'C')

# H8 matrix: shape by column, shading by row
SH8, F8 = ('pentagon', 'circle', 'diamond'), ('light', 'dots', 'dark')
gh8 = [[[Item(SH8[c], fill=F8[r], r=25)] for c in range(3)] for r in range(3)]
gh8[2][2] = None
ah8 = [Item('diamond', fill='dark', r=25)]
mat('ar-h8', gh8, [[Item('diamond', fill='dots', r=25)], [Item('circle', fill='dark', r=25)], [Item('pentagon', fill='dark', r=25)],
                   [Item('diamond', fill='light', r=25)], ah8], ah8, 'E')

# H9 series: dots go down by 2: 11, 9, 7, 5 -> 3
seq('ar-h9', [dots(n, r=4.5, gap=13) for n in (11, 9, 7, 5)], [dots(n, r=4.5, gap=13) for n in (4, 3, 2, 5, 1)],
    dots(3, r=4.5, gap=13), 'B')

# H10 odd one out: four are the same L turned; D is a mirror image
odd('ar-h10', [[Item('L', fill='mid', rot=0, r=30)], [Item('L', fill='mid', rot=90, r=30)], [Item('L', fill='mid', rot=180, r=30)],
               [Item('L', fill='mid', rot=90, flip=True, r=30)], [Item('L', fill='mid', rot=270, r=30)]], 'D',
    lambda f: not f[0].flip)

# H11 matrix (cancel overlay): column 3 = columns 1 and 2 overlaid; lines in both boxes disappear
r11 = [([T, Rt], [Rt, B_]), ([Lf, D1], [D1, T]), ([B_, Lf, Rt], [B_, T, Lf])]
g11 = [[a, b, xor(a, b)] for a, b in r11]
ah11 = g11[2][2]
assert same(ah11, [Rt, T])
g11[2][2] = None
mat('ar-h11', g11, [[B_, Lf, Rt, T], ah11, [B_, Lf], [T], [Rt, T, D1]], ah11, 'B')

for k, v in ANSWERS.items():
    print(k, v)
