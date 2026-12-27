"""Session 3 abstract-reasoning diagrams (odd one out and analogies, plus series/matrix retrieval
in the home set). Run from the repo root:
    python3 worksheets/gate/session-03/diagrams/make.py
Every puzzle calls check_unique (tools/gate_ar.py). Odd-one-out puzzles also pass a small table of
the features of each figure: the script asserts that the rule leaves exactly one figure out AND that
no other single feature (shading, size, shape, count...) also isolates exactly one figure, so the
intended answer is the only defensible one. The ANSWERS printed at the end must match answers.md.
"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import Item, sequence, matrix, odd_one_out, analogy, save, check_unique, LETTERS  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
ANSWERS = {}
CORNER = {'TL': (24, 24), 'TR': (76, 24), 'BR': (76, 76), 'BL': (24, 76)}
EDGE8 = [(50, 14), (86, 14), (86, 50), (86, 86), (50, 86), (14, 86), (14, 50), (14, 14)]  # clockwise from top-middle
ANG8 = [0, 45, 90, 135, 180, 225, 270, 315]                                                # direction of each EDGE8 spot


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


def ooo(name, figs, meta, rule, letter):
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
    save(os.path.join(OUT, f'{name}.svg'), odd_one_out(figs))


def ana(name, a, b, c, options, answer, letter):
    check_unique(answer, options, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), analogy(a, b, c, options))


def seq(name, frames, options, answer, letter):
    check_unique(answer, options, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), sequence(frames, options))


def place(kinds_fills, r=9, spots=None):
    """Small shapes at fixed spots in a cell. kinds_fills: list of (kind, fill)."""
    spots = spots or [(28, 28), (72, 28), (50, 50), (28, 72), (72, 72), (50, 22), (50, 78), (22, 50), (78, 50)]
    return [Item(k, x, y, r, f) for (k, f), (x, y) in zip(kinds_fills, spots)]


# ===================== Part D worked examples =====================
# Worked odd one out: in four figures there are twice as many squares as circles.
S6 = [(25, 25), (50, 25), (75, 25), (25, 75), (50, 75), (75, 75)]
def cs(nc, ns, fill, spots=None):
    items = [('circle', fill)] * nc + [('square', fill)] * ns
    return place(items, r=9, spots=spots)
w_figs = [cs(1, 2, 'dark', [(30, 50), (70, 30), (70, 70)]),
          cs(2, 4, 'white', [(25, 25), (75, 75), (50, 25), (75, 25), (25, 75), (50, 75)]),
          cs(3, 4, 'dark', [(25, 25), (50, 50), (75, 75), (75, 25), (25, 75), (50, 22), (50, 78)]),
          cs(1, 2, 'white', [(50, 30), (30, 70), (70, 70)]),
          cs(2, 4, 'dark', [(30, 30), (70, 70), (70, 30), (30, 70), (50, 50), (50, 15)])]
w_meta = [dict(c=1, s=2, fill='dark', total=3), dict(c=2, s=4, fill='white', total=6),
          dict(c=3, s=4, fill='dark', total=7), dict(c=1, s=2, fill='white', total=3),
          dict(c=2, s=4, fill='dark', total=6)]
# (total 7 is unique, but that is the same fact as "not twice as many squares": with s = 2c the
#  total is always a multiple of 3. The `total` key is left out of the isolation check for that reason.)
for m in w_meta:
    m.pop('total')
ooo('ar-worked-ooo', w_figs, w_meta, lambda m: m['s'] == 2 * m['c'], 'C')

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
d1 = [nest('square', 'square', 'dark'), nest('circle', 'circle', 'light'), nest('triangle', 'triangle', 'dark'),
      nest('hexagon', 'square', 'light'), nest('pentagon', 'pentagon', 'dark')]
d1m = [dict(outer='square', inner='square', fill='dark'), dict(outer='circle', inner='circle', fill='light'),
       dict(outer='triangle', inner='triangle', fill='dark'), dict(outer='hexagon', inner='square', fill='light'),
       dict(outer='pentagon', inner='pentagon', fill='dark')]
# (outer and inner kinds are each all-different across the five, so only "same kind?" can isolate one)
ooo('ar-d1', d1, [dict(fill=m['fill'], same=m['outer'] == m['inner']) for m in d1m], lambda m: m['same'], 'D')

# D2 (odd one out): equal numbers of dark and white circles, except A (3 dark, 2 white).
def dw(nd, nw, spots):
    return [Item('circle', x, y, 8, 'dark' if i < nd else 'white') for i, (x, y) in enumerate(spots)]
d2 = [dw(3, 2, [(30, 30), (70, 70), (50, 50), (70, 30), (30, 70)]),
      dw(2, 2, [(30, 50), (70, 50), (50, 28), (50, 72)]),
      dw(1, 1, [(35, 65), (65, 35)]),
      dw(3, 3, [(25, 35), (50, 35), (75, 35), (25, 65), (75, 65), (50, 65)]),
      dw(4, 4, [(22, 22), (78, 22), (78, 78), (22, 78), (50, 22), (78, 50), (50, 78), (22, 50)])]
d2m = [dict(d=3, w=2), dict(d=2, w=2), dict(d=1, w=1), dict(d=3, w=3), dict(d=4, w=4)]
ooo('ar-d2', d2, d2m, lambda m: m['d'] == m['w'], 'A')

# D3 (odd one out): the same flag turned to different angles, except C, which is a mirror image.
d3 = [[Item('flag', fill='hatch', r=30, rot=r, flip=f)] for r, f in ((45, False), (180, False), (90, True), (270, False), (0, False))]
d3m = [dict(rot=45, mirror=False), dict(rot=180, mirror=False), dict(rot=90, mirror=True),
       dict(rot=270, mirror=False), dict(rot=0, mirror=False)]
ooo('ar-d3', d3, [dict(rot=m['rot'], ok=not m['mirror']) for m in d3m],
    lambda m: m['ok'], 'C')

# D4 (odd one out): the arrow points at the dot, except E (it points away).
def ad(spot, arrow_rot, fill):
    x, y = EDGE8[spot]
    return [Item('arrow', 50, 50, 22, fill, rot=arrow_rot), Item('dot', x, y, 7)]
d4spec = [(0, 0, 'dark'), (2, 90, 'light'), (5, 225, 'dark'), (6, 270, 'light'), (4, 0, 'light')]
d4 = [ad(*s) for s in d4spec]
d4m = [dict(spot=s, arrow=a, fill=f, points=(ANG8[s] == a)) for s, a, f in d4spec]
ooo('ar-d4', d4, [dict(spot=m['spot'], fill=m['fill'], ok=m['points']) for m in d4m], lambda m: m['ok'], 'E')

# D5 (analogy): small -> large, same shape and shading.
d5a = [Item('square', fill='dark', r=34)]
ana('ar-d5', [Item('circle', fill='light', r=14)], [Item('circle', fill='light', r=34)], [Item('square', fill='dark', r=14)],
    [[Item('square', fill='dark', r=14)], d5a, [Item('square', fill='light', r=34)],
     [Item('circle', fill='dark', r=34)], [Item('triangle', fill='dark', r=34)]], d5a, 'B')

# D6 (analogy): turn 90 degrees clockwise and dark becomes light.
d6a = [Item('L', fill='light', rot=90)]
ana('ar-d6', [Item('arrow', fill='dark', rot=0)], [Item('arrow', fill='light', rot=90)], [Item('L', fill='dark', rot=0)],
    [[Item('L', fill='dark', rot=90)], [Item('L', fill='light', rot=270)], [Item('L', fill='light', rot=90, flip=True)],
     [Item('L', fill='light', rot=0)], d6a], d6a, 'E')

# D7 (analogy): the shape gains one side and gains one dot (dots = sides).
def sd(shape, n, fill='white'):
    return [Item(shape, 50, 52 if shape in ('triangle', 'pentagon') else 50, 38, fill)] + dots(n, r=4.5, cy=56 if shape == 'triangle' else 52, gap=12)
d7a = sd('hexagon', 6)
ana('ar-d7', sd('triangle', 3), sd('square', 4), sd('pentagon', 5),
    [d7a, sd('hexagon', 5), sd('pentagon', 6), sd('octagon', 6), sd('hexagon', 7)], d7a, 'A')

# D8 (analogy): inner and outer shapes swap places AND swap shading.
def io(outer, of, inner, inf):
    oy = 54 if outer == 'triangle' else 50
    iy = 58 if inner == 'triangle' else (54 if outer == 'triangle' else 50)
    return [Item(outer, 50, oy, 38, of), Item(inner, 50, iy, 13, inf)]
d8a = io('diamond', 'dark', 'triangle', 'white')
ana('ar-d8', io('circle', 'white', 'square', 'dark'), io('square', 'dark', 'circle', 'white'), io('triangle', 'white', 'diamond', 'dark'),
    [io('diamond', 'white', 'triangle', 'dark'), io('triangle', 'dark', 'diamond', 'white'), d8a,
     io('diamond', 'dark', 'triangle', 'dark'), io('triangle', 'white', 'diamond', 'white')], d8a, 'C')

# ===================== Part E mini-test =====================
# E9 (odd one out): all shapes have an even number of sides except D (pentagon). Regular and
# irregular shapes are mixed 3 / 2 so 'the only irregular shape' cannot be a second answer.
e9spec = [('square', 'light'), ('hexagon', 'dark'), ('rect', 'light'), ('pentagon', 'dark'), ('kite', 'light')]
e9 = [[Item(k, 50, 52 if k == 'pentagon' else 50, 32, f)] for k, f in e9spec]
SIDES = dict(triangle=3, square=4, diamond=4, rect=4, kite=4, pentagon=5, hexagon=6, octagon=8)
REGULAR = {'square', 'hexagon', 'pentagon', 'octagon', 'triangle'}
ooo('ar-t1', e9, [dict(fill=f, regular=k in REGULAR, even=SIDES[k] % 2 == 0) for k, f in e9spec], lambda m: m['even'], 'D')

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
e11 = [cl(*s) for s in e11spec]
ooo('ar-t3', e11, [dict(fill=f, rot=r, centre=not o) for r, f, o in e11spec], lambda m: m['centre'], 'A')

# E12 (analogy): the number of dots doubles; the shape stays.
def shd(shape, n):
    return [Item(shape, 50, 54 if shape == 'triangle' else 50, 38, 'white')] + dots(n, r=4.5, cy=60 if shape == 'triangle' else 50, gap=12)
e12a = shd('square', 6)
ana('ar-t4', shd('triangle', 2), shd('triangle', 4), shd('square', 3),
    [shd('square', 5), shd('square', 4), shd('triangle', 6), shd('square', 9), e12a], e12a, 'E')

# ===================== Part G challenge =====================
# G3 (analogy, three changes): turn 90 degrees clockwise, white becomes dark, the dot jumps to the opposite corner.
OPP = dict(TL='BR', TR='BL', BR='TL', BL='TR')
def fdot(kind, rot, fill, corner, flip=False):
    x, y = CORNER[corner]
    return [Item(kind, 50, 52, 24, fill, rot=rot, flip=flip), Item('dot', x - 8 if x < 50 else x + 8, y - 8 if y < 50 else y + 8, 6)]
g3a = fdot('L', 270, 'dark', 'BL')
ana('ar-g1', fdot('flag', 0, 'white', 'TL'), fdot('flag', 90, 'dark', 'BR'), fdot('L', 180, 'white', 'TR'),
    [fdot('L', 90, 'dark', 'BL'), g3a, fdot('L', 270, 'dark', 'TR'), fdot('L', 270, 'white', 'BL'),
     fdot('L', 270, 'dark', 'BL', flip=True)], g3a, 'B')

# G4 (odd one out): number of sides + number of dots = 8, except D (diamond: 4 + 3 = 7).
g4spec = [('triangle', 5, 'white'), ('square', 4, 'light'), ('pentagon', 3, 'white'), ('diamond', 3, 'light'), ('hexagon', 2, 'white')]
g4 = [sd(k, n, f) for k, n, f in g4spec]
ooo('ar-g2', g4, [dict(fill=f, total=SIDES[k] + n) for k, n, f in g4spec], lambda m: m['total'] == 8, 'D')

# ===================== Extension sheet =====================
# X7 (odd one out): the sides of the two shapes add up to 8, except B (triangle + square = 7).
def pair(k1, k2, f1, f2):
    return [Item(k1, 30, 52 if k1 in ('triangle', 'pentagon') else 50, 17, f1), Item(k2, 71, 52 if k2 in ('triangle', 'pentagon') else 50, 17, f2)]
x7spec = [('triangle', 'pentagon', 'dark', 'white'), ('triangle', 'square', 'white', 'dark'),
          ('square', 'diamond', 'light', 'white'), ('pentagon', 'triangle', 'white', 'light'), ('rect', 'kite', 'dark', 'light')]
x7 = [pair(*s) for s in x7spec]
ooo('ar-x1', x7, [dict(f1=s[2], f2=s[3], total=SIDES[s[0]] + SIDES[s[1]]) for s in x7spec], lambda m: m['total'] == 8, 'B')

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

# ===================== Home set =====================
# H1 (odd one out): exactly one dark shape in each figure, except C (two dark).
h1spec = [(['circle', 'square', 'triangle'], [0]), (['square', 'square', 'circle', 'triangle'], [2]),
          (['circle', 'circle', 'square', 'triangle'], [0, 3]), (['triangle', 'circle'], [1]),
          (['circle', 'square', 'triangle', 'circle', 'square'], [4])]
h1 = [place([(k, 'dark' if i in d else 'white') for i, k in enumerate(ks)], r=10) for ks, d in h1spec]
ooo('ar-h1', h1, [dict(n=len(ks), darks=len(d)) for ks, d in h1spec], lambda m: m['darks'] == 1, 'C')

# H2 (analogy): outer and inner swap shading; shapes stay where they are.
def oi(outer, of, inner, inf):
    return [Item(outer, 50, 54 if outer == 'triangle' else 50, 38, of), Item(inner, 50, 58 if outer == 'triangle' else 50, 12, inf)]
h2a = oi('triangle', 'white', 'circle', 'dark')
ana('ar-h2', oi('circle', 'dark', 'square', 'white'), oi('circle', 'white', 'square', 'dark'), oi('triangle', 'dark', 'circle', 'white'),
    [h2a, oi('triangle', 'dark', 'circle', 'white'), oi('circle', 'white', 'triangle', 'dark'),
     oi('triangle', 'white', 'circle', 'white'), oi('triangle', 'dark', 'circle', 'dark')], h2a, 'A')

# H3 (odd one out): the same L turned to different angles, except E (mirror image).
h3spec = [(0, False), (90, False), (225, False), (180, False), (270, True)]
h3 = [[Item('L', fill='dark', r=30, rot=r, flip=f)] for r, f in h3spec]
ooo('ar-h3', h3, [dict(rot=r, ok=not f) for r, f in h3spec], lambda m: m['ok'], 'E')

# H4 (analogy): the shape loses one side; shading stays.
h4a = [Item('triangle', 50, 54, 34, 'dark')]
ana('ar-h4', [Item('hexagon', fill='light', r=34)], [Item('pentagon', 50, 53, 34, 'light')], [Item('square', fill='dark', r=34)],
    [[Item('pentagon', 50, 53, 34, 'dark')], [Item('triangle', 50, 54, 34, 'light')], [Item('square', fill='light', r=34)], h4a,
     [Item('circle', fill='dark', r=30)]], h4a, 'D')

# H5 (odd one out): three lines in each figure, except B (four lines).
def lines(rots, offs):
    return [Item('line', 50 + dx, 50 + dy, 26, rot=r) for r, (dx, dy) in zip(rots, offs)]
h5spec = [((0, 60, 120), [(0, 0)] * 3), ((0, 0, 90, 90), [(-14, 0), (14, 0), (0, -14), (0, 14)]),
          ((90, 90, 90), [(0, -20), (0, 0), (0, 20)]), ((0, 90, 45), [(-18, 0), (0, 0), (18, 0)]),
          ((30, 30, 150), [(-16, 0), (16, 0), (0, 0)])]
h5 = [lines(r, o) for r, o in h5spec]
ooo('ar-h5', h5, [dict(n=len(r)) for r, o in h5spec], lambda m: m['n'] == 3, 'B')

# H6 (analogy): the arrow turns 135 degrees clockwise.
h6a = [Item('arrow', fill='hatch', rot=225)]
ana('ar-h6', [Item('arrow', fill='hatch', rot=0)], [Item('arrow', fill='hatch', rot=135)], [Item('arrow', fill='hatch', rot=90)],
    [[Item('arrow', fill='hatch', rot=r)] for r in (180, 135, 315, 270)] + [h6a], h6a, 'E')

# H7 (series, Session 1 retrieval): dot moves one corner clockwise; the square alternates light / dark.
def sq_dot(corner, fill):
    x, y = CORNER[corner]
    return [Item('square', 50, 50, 20, fill), Item('dot', x - 6 if x < 50 else x + 6, y - 6 if y < 50 else y + 6, 7)]
# frames: TL light, TR dark, BR light, BL dark -> next: TL (back to the start), light
h7a = sq_dot('TL', 'light')
seq('ar-h7', [sq_dot(c, ('light', 'dark')[i % 2]) for i, c in enumerate(('TL', 'TR', 'BR', 'BL'))],
    [h7a, sq_dot('TL', 'dark'), sq_dot('TR', 'light'), sq_dot('BL', 'light'), sq_dot('BR', 'dark')], h7a, 'A')

# H8 (3 x 3 matrix, Session 2 retrieval): each row has a circle, square and triangle once; each column keeps one shading.
FILLS = ['white', 'light', 'dark']
rows = [['circle', 'square', 'triangle'], ['square', 'triangle', 'circle'], ['triangle', 'circle', 'square']]
def m1(k, f):
    return [Item(k, 50, 54 if k == 'triangle' else 50, 28, f)]
grid = [[m1(rows[r][c], FILLS[c]) for c in range(3)] for r in range(3)]
h8a = grid[2][2]
grid[2][2] = None
seq_opts = [m1('square', 'white'), m1('circle', 'dark'), h8a, m1('square', 'light'), m1('triangle', 'dark')]
check_unique(h8a, seq_opts, 'C')
ANSWERS['ar-h8'] = 'C'
save(os.path.join(OUT, 'ar-h8.svg'), matrix(grid, seq_opts))

# H9 (analogy): the two shapes swap places; each keeps its own shading.
def two(k1, f1, k2, f2):
    return [Item(k1, 29, 52 if k1 == 'triangle' else 50, 18, f1), Item(k2, 71, 52 if k2 == 'triangle' else 50, 18, f2)]
h9a = two('star', 'white', 'square', 'light')
ana('ar-h9', two('triangle', 'white', 'circle', 'dark'), two('circle', 'dark', 'triangle', 'white'), two('square', 'light', 'star', 'white'),
    [two('square', 'light', 'star', 'white'), h9a, two('star', 'light', 'square', 'white'),
     two('star', 'dark', 'square', 'light'), two('square', 'white', 'star', 'light')], h9a, 'B')

for k, v in ANSWERS.items():
    print(k, v)
