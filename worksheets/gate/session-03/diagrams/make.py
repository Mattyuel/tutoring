"""Session 3 abstract-reasoning diagrams (odd one out and analogies; the sprints and the warm-up
also mix in Session 1 series and Session 2 matrices). Run from the repo root:
    python3 worksheets/gate/session-03/diagrams/make.py
Every puzzle calls check_unique (tools/gate_ar.py). Odd-one-out puzzles also pass a small table of
the features of each figure: the script asserts that the rule leaves exactly one figure out AND that
no other single feature (shading, size, shape, count...) also isolates exactly one figure, so the
intended answer is the only defensible one. Matrices are generated from their rule, then one cell is
hidden. Sprint puzzles are drawn a little smaller, two to a row (compose). The ANSWERS printed at
the end must match answers.md.
"""
import os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import (Item, sequence, odd_one_out, analogy, cell, options_row, svg, save,  # noqa: E402
                     check_unique, LETTERS, INK)

OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}
SVGS = {}        # name -> svg text (sprint parts are composed, not saved one by one)
CORNER = {'TL': (24, 24), 'TR': (76, 24), 'BR': (76, 76), 'BL': (24, 76)}
EDGE8 = [(50, 14), (86, 14), (86, 50), (86, 86), (50, 86), (14, 86), (14, 50), (14, 14)]  # clockwise from top-middle
ANG8 = [0, 45, 90, 135, 180, 225, 270, 315]                                                # direction of each EDGE8 spot
SIDES = dict(triangle=3, square=4, diamond=4, rect=4, kite=4, pentagon=5, hexagon=6, octagon=8)


def dots(n, r=5, fill='dark', cx=50, cy=50, per_row=None, gap=15):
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


def ooo(name, figs, meta, rule, letter, save_now=True):
    """figs: five cells. meta: five dicts of features. rule: function(meta) -> True if the figure
    follows the shared rule. Asserts the rule leaves out only `letter`, and that no feature isolates
    a DIFFERENT figure (four share a value, one other differs), which would give a second answer."""
    assert len(figs) == 5 == len(meta)
    breaks = [LETTERS[i] for i, m in enumerate(meta) if not rule(m)]
    assert breaks == [letter], f'{name}: rule leaves out {breaks}, expected {letter}'
    for key in meta[0]:
        vals = [m[key] for m in meta]
        for i in range(5):
            others = vals[:i] + vals[i + 1:]
            assert LETTERS[i] == letter or not (len(set(others)) == 1 and vals[i] != others[0]), \
                f'{name}: feature {key!r} also isolates {LETTERS[i]}'
    check_unique(figs[LETTERS.index(letter)], figs, letter)
    ANSWERS[name] = letter
    SVGS[name] = odd_one_out(figs)
    if save_now:
        save(os.path.join(OUT, f'{name}.svg'), SVGS[name])


def ana(name, a, b, c, options, answer, letter, save_now=True):
    check_unique(answer, options, letter)
    ANSWERS[name] = letter
    SVGS[name] = analogy(a, b, c, options)
    if save_now:
        save(os.path.join(OUT, f'{name}.svg'), SVGS[name])


def seq(name, frames, options, answer, letter, save_now=True):
    check_unique(answer, options, letter)
    ANSWERS[name] = letter
    SVGS[name] = sequence(frames, options)
    if save_now:
        save(os.path.join(OUT, f'{name}.svg'), SVGS[name])


def matrix_side(grid, options, size=80):
    """A 3 x 3 matrix with its five options to the RIGHT (compact, for sprints)."""
    gw = 3 * size
    ow = 5 * size + 4 * 20
    w = 20 + gw + 50 + ow + 20
    h = 10 + gw + 10
    body = []
    for r in range(3):
        for c in range(3):
            g = grid[r][c]
            body.append(cell(g, 20 + c * size, 10 + r * size, size, qmark=g is None))
    ox = 20 + gw + 50
    oy = 10 + (gw - size) / 2 - 10
    body.append(f'<line x1="{ox - 25}" y1="14" x2="{ox - 25}" y2="{h - 14}" stroke="#bdbdbd" stroke-width="1.2"/>')
    row, _ = options_row(options, oy, size, gap=20, x0=ox)
    body.append(row)
    return svg(w, h, '\n'.join(body))


def mat(name, rule, missing, options, letter, save_now=False):
    """grid from rule(r, c) (a cell); the hidden cell must be the only matching option."""
    grid = [[rule(r, c) for c in range(3)] for r in range(3)]
    ans = grid[missing[0]][missing[1]]
    grid[missing[0]][missing[1]] = None
    check_unique(ans, options, letter)
    ANSWERS[name] = letter
    SVGS[name] = matrix_side(grid, options)
    if save_now:
        save(os.path.join(OUT, f'{name}.svg'), SVGS[name])


def _wh(s):
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s)
    return float(m.group(1)), float(m.group(2))


def compose(fname, names, labels):
    """Puzzles side by side in one SVG, each headed by its sprint label (S1, S2...)."""
    parts, x, H = [], 0, 0
    sizes = [_wh(SVGS[n]) for n in names]
    H = max(h for _, h in sizes) + 26
    for n, lab, (w, h) in zip(names, labels, sizes):
        inner = SVGS[n].split('\n', 1)[1].rsplit('</svg>', 1)[0]
        y = 26 + (H - 26 - h) / 2
        parts.append(f'<text x="{x + 8}" y="20" font-size="17" font-weight="800" fill="{INK}">{lab}</text>')
        parts.append(f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{inner}</svg>')
        x += w + 30
    if len(names) > 1:
        sep = sizes[0][0] + 15
        parts.append(f'<line x1="{sep}" y1="8" x2="{sep}" y2="{H - 8}" stroke="#9a9a9a" stroke-width="1.5" stroke-dasharray="5 4"/>')
    save(os.path.join(OUT, f'{fname}.svg'), svg(x - 30, H, '\n'.join(parts)))


def place(kinds_fills, r=9, spots=None):
    """Small shapes at fixed spots in a cell. kinds_fills: list of (kind, fill)."""
    spots = spots or [(28, 28), (72, 28), (50, 50), (28, 72), (72, 72), (50, 22), (50, 78), (22, 50), (78, 50)]
    return [Item(k, x, y + (2 if k == 'triangle' else 0), r, f) for (k, f), (x, y) in zip(kinds_fills, spots)]


# ===================== Part A warm-up re-test (Session 1 series) =====================
# A1: the dot jumps 3 edge spots clockwise each step; the square cycles white -> light -> dark.
def sq_edge(spot, fill):
    x, y = EDGE8[spot % 8]
    return [Item('square', 50, 50, 24, fill), Item('dot', x, y, 6)]
FILL3 = ['white', 'light', 'dark']
a1_frames = [sq_edge(3 * i, FILL3[i % 3]) for i in range(4)]        # spots 0, 3, 6, 1; white, light, dark, white
a1a = sq_edge(12, 'light')                                            # spot 4 (bottom-middle), light
seq('ar-a1', a1_frames, [sq_edge(4, 'dark'), a1a, sq_edge(2, 'light'), sq_edge(5, 'light'), sq_edge(4, 'white')], a1a, 'B')

# ===================== Part D worked example =====================
# Worked analogy: turn 90 degrees clockwise and dark becomes white.
wa_ans = [Item('arrow', fill='white', rot=90)]
ana('ar-worked-an', [Item('triangle', fill='dark', rot=0)], [Item('triangle', fill='white', rot=90)],
    [Item('arrow', fill='dark', rot=0)],
    [[Item('arrow', fill='dark', rot=90)], wa_ans, [Item('arrow', fill='white', rot=270)],
     [Item('arrow', fill='white', rot=0)], [Item('triangle', fill='white', rot=90)]], wa_ans, 'B')

# ===================== Part D practice =====================
# D1 (odd one out): the small inner shape is the same kind as the outer shape, except D.
def nest(outer, inner, fill):
    return [Item(outer, 50, 52 if outer in ('triangle', 'pentagon') else 50, 36, 'white'),
            Item(inner, 50, 56 if inner == 'triangle' else 52 if inner == 'pentagon' else 50, 12, fill)]
d1m = [('square', 'square', 'dark'), ('circle', 'circle', 'light'), ('triangle', 'triangle', 'dark'),
       ('hexagon', 'square', 'light'), ('pentagon', 'pentagon', 'dark')]
# (outer and inner kinds are each all-different across the five, so only "same kind?" can isolate one)
ooo('ar-d1', [nest(*m) for m in d1m], [dict(fill=f, same=o == i) for o, i, f in d1m], lambda m: m['same'], 'D')

# D2 (odd one out): equal numbers of dark and white circles, except A (3 dark, 2 white).
def dw(nd, nw, spots):
    return [Item('circle', x, y, 8, 'dark' if i < nd else 'white') for i, (x, y) in enumerate(spots)]
d2 = [dw(3, 2, [(30, 30), (70, 70), (50, 50), (70, 30), (30, 70)]),
      dw(2, 2, [(30, 50), (70, 50), (50, 28), (50, 72)]),
      dw(1, 1, [(35, 65), (65, 35)]),
      dw(3, 3, [(25, 35), (50, 35), (75, 35), (25, 65), (75, 65), (50, 65)]),
      dw(4, 4, [(22, 22), (78, 22), (78, 78), (22, 78), (50, 22), (78, 50), (50, 78), (22, 50)])]
ooo('ar-d2', d2, [dict(d=3, w=2), dict(d=2, w=2), dict(d=1, w=1), dict(d=3, w=3), dict(d=4, w=4)],
    lambda m: m['d'] == m['w'], 'A')

# D3 (odd one out): the arrow points at the dot, except E (it points away).
def ad(spot, arrow_rot, fill):
    x, y = EDGE8[spot]
    return [Item('arrow', 50, 50, 22, fill, rot=arrow_rot), Item('dot', x, y, 7)]
d3spec = [(0, 0, 'dark'), (2, 90, 'light'), (5, 225, 'dark'), (6, 270, 'light'), (4, 0, 'light')]
ooo('ar-d3', [ad(*s) for s in d3spec], [dict(spot=s, fill=f, ok=(ANG8[s] == a)) for s, a, f in d3spec],
    lambda m: m['ok'], 'E')

# D4 (analogy): the shape gains one side and gains one dot (dots = sides).
def sd(shape, n, fill='white'):
    return [Item(shape, 50, 52 if shape in ('triangle', 'pentagon') else 50, 38, fill)] + dots(n, r=4.5, cy=56 if shape == 'triangle' else 52, gap=12)
d4a = sd('hexagon', 6)
ana('ar-d4', sd('triangle', 3), sd('square', 4), sd('pentagon', 5),
    [sd('hexagon', 5), d4a, sd('pentagon', 6), sd('octagon', 6), sd('hexagon', 7)], d4a, 'B')

# D5 (analogy): inner and outer shapes swap places AND swap shading.
def io(outer, of, inner, inf):
    oy = 54 if outer == 'triangle' else 50
    iy = 58 if inner == 'triangle' else (54 if outer == 'triangle' else 50)
    return [Item(outer, 50, oy, 38, of), Item(inner, 50, iy, 13, inf)]
d5a = io('diamond', 'dark', 'triangle', 'white')
ana('ar-d5', io('circle', 'white', 'square', 'dark'), io('square', 'dark', 'circle', 'white'), io('triangle', 'white', 'diamond', 'dark'),
    [io('diamond', 'white', 'triangle', 'dark'), io('triangle', 'dark', 'diamond', 'white'), d5a,
     io('diamond', 'dark', 'triangle', 'dark'), io('triangle', 'white', 'diamond', 'white')], d5a, 'C')

# ===================== Part D · AR Sprint (12 in 7 min) =====================
# S1 (series, S01): the arrow turns 45 degrees clockwise each step; dark and white alternate.
def arw(rot, fill):
    return [Item('arrow', 50, 50, 30, fill, rot=rot)]
s1a = arw(180, 'dark')
seq('sp-1', [arw(45 * i, ('dark', 'white')[i % 2]) for i in range(4)],
    [arw(180, 'white'), arw(225, 'dark'), arw(135, 'dark'), s1a, arw(0, 'dark')], s1a, 'D', save_now=False)

# S2 (analogy): small -> large; shape and shading stay.
s2a = [Item('square', fill='dark', r=34)]
ana('sp-2', [Item('circle', fill='light', r=14)], [Item('circle', fill='light', r=34)], [Item('square', fill='dark', r=14)],
    [[Item('square', fill='dark', r=14)], [Item('square', fill='light', r=34)], [Item('circle', fill='dark', r=34)],
     [Item('triangle', fill='dark', r=34)], s2a], s2a, 'E', save_now=False)

# S3 (odd one out): the same flag turned to different angles, except B (a mirror image).
s3spec = [(45, False), (90, True), (180, False), (270, False), (0, False)]
ooo('sp-3', [[Item('flag', fill='hatch', r=30, rot=r, flip=f)] for r, f in s3spec],
    [dict(rot=r, ok=not f) for r, f in s3spec], lambda m: m['ok'], 'B', save_now=False)

# S4 (odd one out): all three small shapes are the same kind, except A (one differs). Shading is a decoy.
s4spec = [(['circle', 'circle', 'square'], ['dark', 'white', 'white']),
          (['triangle', 'triangle', 'triangle'], ['white', 'dark', 'dark']),
          (['square', 'square', 'square'], ['dark', 'dark', 'white']),
          (['circle', 'circle', 'circle'], ['white', 'white', 'dark']),
          (['diamond', 'diamond', 'diamond'], ['dark', 'white', 'white'])]
TRI = [(30, 30), (70, 30), (50, 70)]
ooo('sp-4', [place(list(zip(k, f)), r=13, spots=TRI) for k, f in s4spec],
    [dict(darks=f.count('dark'), same=len(set(k)) == 1) for k, f in s4spec], lambda m: m['same'], 'A', save_now=False)

# S5 (matrix, S02): each row has a circle, square and triangle once; column c has c + 1 copies;
# row r keeps one shading (white, light, dark).
KIND3 = ['circle', 'square', 'triangle']
LAT = [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
def copies(kind, n, fill):
    spots = {1: [(50, 50)], 2: [(30, 50), (70, 50)], 3: [(28, 34), (72, 34), (50, 70)]}[n]
    return [Item(kind, x, y + (2 if kind == 'triangle' else 0), 13, fill) for x, y in spots]
def s5(r, c, k=None, n=None, f=None):
    return copies(k or KIND3[LAT[r][c]], n or c + 1, f or FILL3[r])
s5a = s5(2, 2)                                                    # three dark squares
mat('sp-5', s5, (2, 2), [copies('triangle', 3, 'dark'), copies('square', 2, 'dark'), copies('square', 3, 'light'),
                         copies('circle', 3, 'dark'), s5a], 'E')

# S6 (analogy): turn 90 degrees clockwise and dark becomes light.
s6a = [Item('L', fill='light', rot=90)]
ana('sp-6', [Item('arrow', fill='dark', rot=0)], [Item('arrow', fill='light', rot=90)], [Item('L', fill='dark', rot=0)],
    [[Item('L', fill='dark', rot=90)], [Item('L', fill='light', rot=270)], s6a,
     [Item('L', fill='light', rot=0)], [Item('L', fill='light', rot=90, flip=True)]], s6a, 'C', save_now=False)

# S7 (series, S01): one more bar each step; the bars alternate upright and lying flat.
def bars(n, flat):
    gap = 12
    return [Item('line', 50 + (i - (n - 1) / 2) * gap if not flat else 50, 50 if not flat else 50 + (i - (n - 1) / 2) * gap,
                 24, rot=90 if flat else 0) for i in range(n)]
s7a = bars(5, False)
seq('sp-7', [bars(i + 1, i % 2 == 1) for i in range(4)],
    [s7a, bars(5, True), bars(4, False), bars(6, False), bars(4, True)], s7a, 'A', save_now=False)

# S8 (analogy): the dot jumps to the opposite corner AND white <-> dark.
OPPC = dict(TL='BR', TR='BL', BR='TL', BL='TR')
def cdot(kind, fill, corner):
    x, y = CORNER[corner]
    return [Item(kind, 50, 52 if kind == 'triangle' else 50, 26, fill), Item('dot', x - 8 if x < 50 else x + 8, y - 8 if y < 50 else y + 8, 6)]
s8a = cdot('hexagon', 'white', 'BL')
ana('sp-8', cdot('circle', 'white', 'TL'), cdot('circle', 'dark', 'BR'), cdot('hexagon', 'dark', 'TR'),
    [cdot('hexagon', 'dark', 'BL'), cdot('hexagon', 'white', 'TR'), cdot('hexagon', 'white', 'BR'), s8a,
     cdot('circle', 'white', 'BL')], s8a, 'D', save_now=False)

# S9 (series, S01): the dark square moves one corner clockwise; the light square one corner anticlockwise.
POS4 = [(30, 30), (70, 30), (70, 70), (30, 70)]   # TL, TR, BR, BL (clockwise)
def two_sq(dk, lt):
    return [Item('square', *POS4[dk], 13, 'dark'), Item('square', *POS4[lt], 13, 'light')]
s9a = two_sq(0, 3)
seq('sp-9', [two_sq(i % 4, (3 - i) % 4) for i in range(4)],
    [two_sq(0, 1), two_sq(1, 3), s9a, two_sq(0, 2), two_sq(3, 0)], s9a, 'C', save_now=False)

# S10 (matrix, S02): every row AND column has one circle, one square, one diamond AND one of each shading.
KIND_B = ['circle', 'square', 'diamond']
SH = [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
FL = [[0, 1, 2], [2, 0, 1], [1, 2, 0]]
def big(k, f):
    return [Item(k, 50, 50, 28, f)]
def s10(r, c):
    return big(KIND_B[SH[r][c]], FILL3[FL[r][c]])
s10a = s10(1, 1)                                                  # dark diamond... checked below
assert s10a[0].kind == 'diamond' and s10a[0].fill == 'white'
mat('sp-10', s10, (1, 1), [big('diamond', 'dark'), s10a, big('circle', 'white'), big('square', 'white'),
                           big('diamond', 'light')], 'B')

# S11 (odd one out): the LARGER shape is the dark one, except E (the smaller one is dark).
s11spec = [('circle', 'square', True), ('triangle', 'circle', True), ('square', 'diamond', True),
           ('hexagon', 'triangle', True), ('diamond', 'circle', False)]
def bigsmall(k1, k2, big_dark):
    return [Item(k1, 40, 44 if k1 == 'triangle' else 42, 28, 'dark' if big_dark else 'white'),
            Item(k2, 76, 78 if k2 == 'triangle' else 76, 12, 'white' if big_dark else 'dark')]
ooo('sp-11', [bigsmall(*s) for s in s11spec], [dict(ok=s[2]) for s in s11spec], lambda m: m['ok'], 'E', save_now=False)

# S12 (analogy): the number of dots halves; the shape stays.
def shd(shape, n):
    return [Item(shape, 50, 54 if shape == 'triangle' else 50, 38, 'white')] + dots(n, r=4.5, cy=60 if shape == 'triangle' else 50, gap=12)
s12a = shd('square', 2)
ana('sp-12', shd('hexagon', 6), shd('hexagon', 3), shd('square', 4),
    [shd('square', 1), s12a, shd('square', 3), shd('triangle', 2), shd('square', 8)], s12a, 'B', save_now=False)

compose('ar-sprint-1', ['sp-1', 'sp-2'], ['S1', 'S2'])
compose('ar-sprint-2', ['sp-3', 'sp-4'], ['S3', 'S4'])
compose('ar-sprint-3', ['sp-5'], ['S5'])
compose('ar-sprint-4', ['sp-6', 'sp-7'], ['S6', 'S7'])
compose('ar-sprint-5', ['sp-8', 'sp-9'], ['S8', 'S9'])
compose('ar-sprint-6', ['sp-10'], ['S10'])
compose('ar-sprint-7', ['sp-11', 'sp-12'], ['S11', 'S12'])

# ===================== Part E mini-test =====================
# E9 (odd one out): all shapes have an even number of sides except D (pentagon). Regular and
# irregular shapes are mixed 3 / 2 so 'the only irregular shape' cannot be a second answer.
REGULAR = {'square', 'hexagon', 'pentagon', 'octagon', 'triangle'}
e9spec = [('square', 'light'), ('hexagon', 'dark'), ('rect', 'light'), ('pentagon', 'dark'), ('kite', 'light')]
ooo('ar-t1', [[Item(k, 50, 52 if k == 'pentagon' else 50, 32, f)] for k, f in e9spec],
    [dict(fill=f, regular=k in REGULAR, even=SIDES[k] % 2 == 0) for k, f in e9spec], lambda m: m['even'], 'D')

# E10 (analogy): the dot moves to the opposite side; the shape stays.
def sdot(shape, side):
    pos = dict(top=(50, 22), bottom=(50, 78), left=(22, 50), right=(78, 50))[side]
    return [Item(shape, 50, 50, 34, 'white'), Item('dot', *pos, 6)]
e10a = sdot('square', 'right')
ana('ar-t2', sdot('circle', 'top'), sdot('circle', 'bottom'), sdot('square', 'left'),
    [sdot('square', 'left'), sdot('square', 'top'), e10a, sdot('square', 'bottom'), sdot('circle', 'right')], e10a, 'C')

# E11 (odd one out): the line passes through the centre of the circle, except A (it is off-centre).
def cl(rot, fill, off=False):
    if off:
        return [Item('circle', 50, 50, 32, fill), Item('line', 62, 50, 29.6, rot=0, stroke=2.2)]
    return [Item('circle', 50, 50, 32, fill), Item('line', 50, 50, 32, rot=rot)]
e11spec = [(0, 'light', True), (45, 'white', False), (90, 'light', False), (0, 'white', False), (135, 'light', False)]
ooo('ar-t3', [cl(*s) for s in e11spec], [dict(fill=f, rot=r, centre=not o) for r, f, o in e11spec], lambda m: m['centre'], 'A')

# E12 (analogy): the number of dots doubles; the shape stays.
e12a = shd('square', 6)
ana('ar-t4', shd('triangle', 2), shd('triangle', 4), shd('square', 3),
    [shd('square', 5), shd('square', 4), shd('triangle', 6), shd('square', 9), e12a], e12a, 'E')

# ===================== Part G challenge =====================
# G3 (analogy, three changes): turn 90 degrees clockwise, white becomes dark, the dot jumps to the opposite corner.
def fdot(kind, rot, fill, corner, flip=False):
    x, y = CORNER[corner]
    return [Item(kind, 50, 52, 24, fill, rot=rot, flip=flip), Item('dot', x - 8 if x < 50 else x + 8, y - 8 if y < 50 else y + 8, 6)]
g3a = fdot('L', 270, 'dark', 'BL')
ana('ar-g1', fdot('flag', 0, 'white', 'TL'), fdot('flag', 90, 'dark', 'BR'), fdot('L', 180, 'white', 'TR'),
    [fdot('L', 90, 'dark', 'BL'), g3a, fdot('L', 270, 'dark', 'TR'), fdot('L', 270, 'white', 'BL'),
     fdot('L', 270, 'dark', 'BL', flip=True)], g3a, 'B')

# G4 (odd one out): number of sides + number of dots = 8, except D (diamond: 4 + 3 = 7).
g4spec = [('triangle', 5, 'white'), ('square', 4, 'light'), ('pentagon', 3, 'white'), ('diamond', 3, 'light'), ('hexagon', 2, 'white')]
ooo('ar-g2', [sd(k, n, f) for k, n, f in g4spec], [dict(fill=f, total=SIDES[k] + n) for k, n, f in g4spec], lambda m: m['total'] == 8, 'D')

# ===================== Extension sheet =====================
# X-AR1 (analogy, two stars): the shape turns 180 degrees (points the other way); shading stays.
xa1 = [Item('arrow', fill='hatch', r=30, rot=90)]
ana('ar-x0', [Item('triangle', 50, 54, 32, 'light', rot=0)], [Item('triangle', 50, 46, 32, 'light', rot=180)],
    [Item('arrow', fill='hatch', r=30, rot=270)],
    [[Item('arrow', fill='hatch', r=30, rot=270)], [Item('arrow', fill='hatch', r=30, rot=0)], [Item('arrow', fill='dark', r=30, rot=90)],
     xa1, [Item('arrow', fill='hatch', r=30, rot=180)]], xa1, 'D')

# X7 (odd one out): the sides of the two shapes add up to 8, except B (triangle + square = 7).
def pair(k1, k2, f1, f2):
    return [Item(k1, 30, 52 if k1 in ('triangle', 'pentagon') else 50, 17, f1), Item(k2, 71, 52 if k2 in ('triangle', 'pentagon') else 50, 17, f2)]
x7spec = [('triangle', 'pentagon', 'dark', 'white'), ('triangle', 'square', 'white', 'dark'),
          ('square', 'diamond', 'light', 'white'), ('pentagon', 'triangle', 'white', 'light'), ('rect', 'kite', 'dark', 'light')]
ooo('ar-x1', [pair(*s) for s in x7spec], [dict(f1=s[2], f2=s[3], total=SIDES[s[0]] + SIDES[s[1]]) for s in x7spec], lambda m: m['total'] == 8, 'B')

# X8 (analogy): one large shape becomes four small copies of it in a 2 x 2 block.
def four(kind, fill='light', rot=0, n=4):
    spots = [(30, 30), (70, 30), (30, 70), (70, 70)][:n]
    return [Item(kind, x, y + (3 if kind == 'triangle' else 0), 14, fill, rot=rot) for x, y in spots]
x8a = four('triangle')
ana('ar-x2', [Item('circle', fill='light', r=34)], four('circle'), [Item('triangle', 50, 54, 36, 'light')],
    [four('triangle', n=3), four('circle'), four('triangle', 'dark'), four('triangle', rot=180), x8a], x8a, 'E')

# X9 (analogy): the arrow turns 180 degrees and gains two dots.
def adots(rot, n):
    return [Item('arrow', 50, 40, 24, 'mid', rot=rot)] + dots(n, r=4.5, cy=86, per_row=6, gap=12)
x9a = adots(270, 4)
ana('ar-x3', adots(0, 1), adots(180, 3), adots(90, 2),
    [x9a, adots(90, 4), adots(270, 3), adots(180, 4), adots(270, 2)], x9a, 'A')

# X-AR5 (odd one out, four stars): in four figures the number of dots is two fewer than the number of
# sides (square 2, pentagon 3, triangle 1, octagon 6); C (hexagon, 3 dots) breaks it. Neither the count
# of dots nor the shape alone isolates one figure.
x4spec = [('square', 2, 'white'), ('pentagon', 3, 'light'), ('hexagon', 3, 'white'), ('triangle', 1, 'light'), ('octagon', 6, 'white')]
ooo('ar-x4', [sd(k, n, f) for k, n, f in x4spec], [dict(fill=f, ok=SIDES[k] - n == 2) for k, n, f in x4spec],
    lambda m: m['ok'], 'C')

# ===================== Home set AR sprint (11 puzzles) =====================
# H1 (odd one out): exactly one dark shape in each figure, except C (two dark).
h1spec = [(['circle', 'square', 'triangle'], [0]), (['square', 'square', 'circle', 'triangle'], [2]),
          (['circle', 'circle', 'square', 'triangle'], [0, 3]), (['triangle', 'circle'], [1]),
          (['circle', 'square', 'triangle', 'circle', 'square'], [4])]
ooo('h-1', [place([(k, 'dark' if i in d else 'white') for i, k in enumerate(ks)], r=10) for ks, d in h1spec],
    [dict(n=len(ks), darks=len(d)) for ks, d in h1spec], lambda m: m['darks'] == 1, 'C', save_now=False)

# H2 (analogy): outer and inner swap shading; shapes stay where they are.
def oi(outer, of, inner, inf):
    return [Item(outer, 50, 54 if outer == 'triangle' else 50, 38, of), Item(inner, 50, 58 if outer == 'triangle' else 50, 12, inf)]
h2a = oi('triangle', 'white', 'circle', 'dark')
ana('h-2', oi('circle', 'dark', 'square', 'white'), oi('circle', 'white', 'square', 'dark'), oi('triangle', 'dark', 'circle', 'white'),
    [h2a, oi('triangle', 'dark', 'circle', 'white'), oi('circle', 'white', 'triangle', 'dark'),
     oi('triangle', 'white', 'circle', 'white'), oi('triangle', 'dark', 'circle', 'dark')], h2a, 'A', save_now=False)

# H3 (odd one out): the same L turned to different angles, except E (mirror image).
h3spec = [(0, False), (90, False), (225, False), (180, False), (270, True)]
ooo('h-3', [[Item('L', fill='dark', r=30, rot=r, flip=f)] for r, f in h3spec], [dict(rot=r, ok=not f) for r, f in h3spec],
    lambda m: m['ok'], 'E', save_now=False)

# H4 (analogy): the shape loses one side; shading stays.
h4a = [Item('triangle', 50, 54, 34, 'dark')]
ana('h-4', [Item('hexagon', fill='light', r=34)], [Item('pentagon', 50, 53, 34, 'light')], [Item('square', fill='dark', r=34)],
    [[Item('pentagon', 50, 53, 34, 'dark')], [Item('triangle', 50, 54, 34, 'light')], [Item('square', fill='light', r=34)], h4a,
     [Item('circle', fill='dark', r=30)]], h4a, 'D', save_now=False)

# H5 (odd one out): three lines in each figure, except B (four lines).
def lines(rots, offs):
    return [Item('line', 50 + dx, 50 + dy, 26, rot=r) for r, (dx, dy) in zip(rots, offs)]
h5spec = [((0, 60, 120), [(0, 0)] * 3), ((0, 0, 90, 90), [(-14, 0), (14, 0), (0, -14), (0, 14)]),
          ((90, 90, 90), [(0, -20), (0, 0), (0, 20)]), ((0, 90, 45), [(-18, 0), (0, 0), (18, 0)]),
          ((30, 30, 150), [(-16, 0), (16, 0), (0, 0)])]
ooo('h-5', [lines(r, o) for r, o in h5spec], [dict(n=len(r)) for r, o in h5spec], lambda m: m['n'] == 3, 'B', save_now=False)

# H6 (analogy): the arrow turns 135 degrees clockwise.
h6a = [Item('arrow', fill='hatch', rot=225)]
ana('h-6', [Item('arrow', fill='hatch', rot=0)], [Item('arrow', fill='hatch', rot=135)], [Item('arrow', fill='hatch', rot=90)],
    [[Item('arrow', fill='hatch', rot=r)] for r in (180, 135, 315, 270)] + [h6a], h6a, 'E', save_now=False)

# H7 (series, Session 1): dot moves one corner clockwise; the square alternates light / dark.
def sq_dot(corner, fill):
    x, y = CORNER[corner]
    return [Item('square', 50, 50, 20, fill), Item('dot', x - 6 if x < 50 else x + 6, y - 6 if y < 50 else y + 6, 7)]
h7a = sq_dot('TL', 'light')
seq('h-7', [sq_dot(c, ('light', 'dark')[i % 2]) for i, c in enumerate(('TL', 'TR', 'BR', 'BL'))],
    [h7a, sq_dot('TL', 'dark'), sq_dot('TR', 'light'), sq_dot('BL', 'light'), sq_dot('BR', 'dark')], h7a, 'A', save_now=False)

# H8 (3 x 3 matrix, Session 2): each row has a circle, square and triangle once; each column keeps one shading.
rows8 = [['circle', 'square', 'triangle'], ['square', 'triangle', 'circle'], ['triangle', 'circle', 'square']]
def m1(k, f):
    return [Item(k, 50, 54 if k == 'triangle' else 50, 28, f)]
mat('h-8', lambda r, c: m1(rows8[r][c], FILL3[c]), (2, 2),
    [m1('square', 'white'), m1('circle', 'dark'), m1('square', 'dark'), m1('square', 'light'), m1('triangle', 'dark')], 'C')

# H9 (analogy): the two shapes swap places; each keeps its own shading.
def two(k1, f1, k2, f2):
    return [Item(k1, 29, 52 if k1 == 'triangle' else 50, 18, f1), Item(k2, 71, 52 if k2 == 'triangle' else 50, 18, f2)]
h9a = two('star', 'white', 'square', 'light')
ana('h-9', two('triangle', 'white', 'circle', 'dark'), two('circle', 'dark', 'triangle', 'white'), two('square', 'light', 'star', 'white'),
    [two('square', 'light', 'star', 'white'), h9a, two('star', 'light', 'square', 'white'),
     two('star', 'dark', 'square', 'light'), two('square', 'white', 'star', 'light')], h9a, 'B', save_now=False)

# H10 (odd one out): the dot is INSIDE the shape in four figures, outside in D. Shape and shading are decoys.
def dot_in(kind, fill, inside):
    return [Item(kind, 44, 46, 26, fill), Item('dot', 44 if inside else 84, 46 if inside else 84, 6, 'dark')]
h10spec = [('circle', 'white', True), ('square', 'light', True), ('hexagon', 'white', True), ('triangle', 'light', False),
           ('diamond', 'white', True)]
h10 = [dot_in(*s) for s in h10spec]
ooo('h-10', h10, [dict(fill=s[1], ok=s[2]) for s in h10spec], lambda m: m['ok'], 'D', save_now=False)

# H11 (series, Session 1): the number of dots goes 1, 3, 5, 7 (add two); the shape cycles circle, square.
def cnt(kind, n):
    return [Item(kind, 50, 50, 38, 'white')] + dots(n, r=4, gap=11, per_row=3 if n < 9 else 3)
h11a = cnt('circle', 9)
seq('h-11', [cnt(('circle', 'square')[i % 2], 2 * i + 1) for i in range(4)],
    [cnt('square', 9), cnt('circle', 8), cnt('circle', 11), cnt('square', 8), h11a], h11a, 'E', save_now=False)

compose('ar-h1', ['h-1', 'h-3'], ['1', '2'])
compose('ar-h2', ['h-2', 'h-7'], ['3', '4'])
compose('ar-h3', ['h-5', 'h-10'], ['5', '6'])
compose('ar-h4', ['h-4', 'h-6'], ['7', '8'])
compose('ar-h5', ['h-8'], ['9'])
compose('ar-h6', ['h-9', 'h-11'], ['10', '11'])

for k, v in ANSWERS.items():
    print(k, v)
