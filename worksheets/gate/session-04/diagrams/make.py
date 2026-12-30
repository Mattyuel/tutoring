"""Session 4 abstract-reasoning diagrams (rotations and reflections, plus the mixed AR Sprint and
retrieval of series, matrices, odd one out and analogies). Run from the repo root:
    python3 worksheets/gate/session-04/diagrams/make.py
Every multiple-choice puzzle calls check_unique (compares what is drawn). Odd-one-out puzzles assert
in code that the rule leaves out exactly one figure (rotation odd-ones: the four 'same' figures are
rotations of one figure and the odd one is not). The printed letters must match answers.md.

Transform helpers (defined here, not in tools/gate_ar.py):
  mv(cell)      mirror image in a vertical mirror line   (x -> 100 - x; flip toggles; rot -> -rot)
  mh(cell)      mirror image in a horizontal mirror line (y -> 100 - y; flip toggles; rot -> 180 - rot)
  turn(cell, a) the whole cell turned a degrees clockwise about its centre
Sprint puzzles (sp-01 ... sp-12) use a compact one-row layout (compact() below) so that twelve fit
on about a page and a half.
"""
import math, os, sys
from dataclasses import replace
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from gate_ar import (Item, sequence, matrix, odd_one_out, analogy, figure_row, cell, svg, options_row,  # noqa: E402
                     save, check_unique, same, INK, LETTERS)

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


def shade(c, f):
    return [replace(c[0], fill=f)] + c[1:]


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


def compact(tokens, options, s=62, gap=8, mirror=None):
    """Sprint layout: the question on the left, then a divider, then options A-E, all in one row.
    tokens: ('cell', items) · ('q',) · ('txt', '→') · ('grid', rows-of-cells with one None).
    mirror: 'v' or 'h' draws a dashed mirror line beside / under the first cell."""
    grid_s = 44
    has_grid = any(t[0] == 'grid' for t in tokens)
    H = (3 * grid_s if has_grid else s) + 34
    top = 6
    mid = top + (H - 34) / 2          # vertical centre of the figure band
    x = 10
    body = []
    for t in tokens:
        if t[0] == 'cell':
            body.append(cell(t[1], x, mid - s / 2, s))
            if mirror == 'v' and x == 10:
                lx = x + s + 7
                body.append(f'<line x1="{lx}" y1="{mid - s / 2 - 3}" x2="{lx}" y2="{mid + s / 2 + 3}" stroke="{INK}" stroke-width="2.2" stroke-dasharray="6 4"/>')
                x += 14
            if mirror == 'h' and x == 10:
                ly = mid + s / 2 + 7
                body.append(f'<line x1="{x - 4}" y1="{ly}" x2="{x + s + 4}" y2="{ly}" stroke="{INK}" stroke-width="2.2" stroke-dasharray="6 4"/>')
            x += s + gap
        elif t[0] == 'q':
            body.append(cell(None, x, mid - s / 2, s, qmark=True))
            x += s + gap
        elif t[0] == 'txt':
            body.append(f'<text x="{x + 9}" y="{mid + 6}" text-anchor="middle" font-size="16" font-weight="700" fill="{INK}">{t[1]}</text>')
            x += 18 + gap
        elif t[0] == 'grid':
            g = t[1]
            for r in range(3):
                for c in range(3):
                    body.append(cell(g[r][c], x + c * grid_s, top + r * grid_s, grid_s, qmark=g[r][c] is None))
            x += 3 * grid_s + gap
    if tokens:
        x += 6
        body.append(f'<line x1="{x}" y1="{top}" x2="{x}" y2="{H - 24}" stroke="#9a9a9a" stroke-width="1.6"/>')
        x += 14
    for i, o in enumerate(options):
        body.append(cell(o, x, mid - s / 2, s))
        body.append(f'<text x="{x + s / 2}" y="{mid + s / 2 + 17}" text-anchor="middle" font-size="14" font-weight="700" fill="{INK}">{LETTERS[i]}</text>')
        x += s + gap
    return svg(round(x + 4), round(max(H, mid + s / 2 + 24)), '\n'.join(body))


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
        assert is_rot == (LETTERS[i] != letter), f'{name}: figure {LETTERS[i]} rotation={is_rot}'
    check_unique(figures[LETTERS.index(letter)], figures, letter)
    ANSWERS[name] = letter
    return figures


def sp(name, tokens, options, answer, letter, mirror=None):
    """A compact sprint puzzle."""
    check_unique(answer, options, letter)
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), compact(tokens, options, mirror=mirror))


def sp_odd(name, figures, letter):
    """A compact odd-one-out (five labelled figures, no question part)."""
    ANSWERS[name] = letter
    save(os.path.join(OUT, f'{name}.svg'), compact([], figures))


def dots(n, cy=80, gap=15, r=5):
    x0 = 50 - (n - 1) * gap / 2
    return [Item('dot', x0 + j * gap, cy, r) for j in range(n)]


# ---------- building blocks ----------
FLAGDOT = [Item('flag', 46, 54, 26, 'dark'), Item('dot', 78, 22, 7)]
LDOT = [Item('L', 50, 50, 28, 'light'), Item('dot', 76, 24, 7)]
ARROWSQ = [Item('arrow', 42, 52, 26, 'hatch', rot=45), Item('square', 76, 76, 9, 'dark'), Item('dot', 24, 80, 6)]

# ---------- strategy card (figure_row): one figure, four transformations ----------
card = [FLAGDOT, mv(FLAGDOT), mh(FLAGDOT), turn(FLAGDOT, 90), turn(FLAGDOT, 180)]
save(os.path.join(OUT, 'ar-card.svg'),
     figure_row(card, ['Start', 'Mirror |', 'Mirror —', 'Turn 90° ↻', 'Turn 180°'], size=70,
                caption='Track the dot: it shows where the top-right corner went.'))

# ---------- Part A warm-up re-test (Session 3 analogy: two changes at once) ----------
# big outer shape + small inner shape: the two shapes swap places AND the two shadings swap
def nest(outer, of, inner, inf):
    return [Item(outer, 50, 52, 36, of), Item(inner, 50, 54, 12, inf)]
wa, wb = nest('triangle', 'white', 'circle', 'dark'), nest('circle', 'dark', 'triangle', 'white')
wc = nest('square', 'white', 'star', 'dark')
wans = nest('star', 'dark', 'square', 'white')
ana('ar-w1', wa, wb, wc,
    [nest('star', 'white', 'square', 'dark'), wans, nest('square', 'dark', 'star', 'white'),
     nest('square', 'white', 'star', 'dark'), nest('star', 'white', 'square', 'white')], wans, 'B')

# ---------- Part D worked example: turn 90° clockwise ----------
we = [Item('L', 50, 50, 28, 'mid'), Item('dot', 24, 24, 7)]
we_a = turn(we, 90)
sp('ar-worked', [('cell', we)],
   [turn(we, 270), mv(we_a), we_a, turn(we, 180), [Item('L', 50, 50, 28, 'mid', rot=90), Item('dot', 24, 24, 7)]],
   we_a, 'C')

# ---------- Part D graded puzzles D1-D5 ----------
# D1: mirror image of a flag in a vertical mirror line
f1 = [Item('flag', 50, 50, 30, 'dark')]
sp('ar-d1', [('cell', f1)], [turn(f1, 180), mv(f1), f1, mh(f1), turn(f1, 90)], mv(f1), 'B', mirror='v')

# D2: flag + corner dot reflected in a horizontal mirror line
f3 = [Item('flag', 44, 54, 26, 'hatch'), Item('dot', 78, 22, 7)]
f3_wrongdot = mh(f3)[:1] + [Item('dot', 78, 22, 7)]
sp('ar-d2', [('cell', f3)], [turn(f3, 180), mv(f3), mh(f3), f3_wrongdot, f3], mh(f3), 'C', mirror='h')

# D3: three-part figure turned 180°
d4_shape_only = turn(ARROWSQ[:1], 180) + ARROWSQ[1:]
sp('ar-d3', [('cell', ARROWSQ)],
   [turn(ARROWSQ, 180), mh(ARROWSQ), mv(ARROWSQ), turn(ARROWSQ, 90), d4_shape_only], turn(ARROWSQ, 180), 'A')

# D4: odd one out: four are rotations of the same figure, one is a mirror image
d6 = odd('ar-d4', LDOT, [turn(LDOT, 90), turn(LDOT, 180), mv(turn(LDOT, 90)), LDOT, turn(LDOT, 270)], 'C')
save(os.path.join(OUT, 'ar-d4.svg'), compact([], d6))

# D5: turn 270° clockwise, with two markers to track
d8 = [Item('flag', 44, 56, 24, 'mid'), Item('dot', 78, 22, 7), Item('triangle', 24, 22, 8, 'dark', rot=180)]
d8a = turn(d8, 270)
d8_dotstuck = turn(d8[:1], 270) + d8[1:]
sp('ar-d5', [('cell', d8)],
   [turn(d8, 90), mv(d8a), turn(d8, 180), d8_dotstuck, d8a], d8a, 'E')

# ---------- AR Sprint: 12 puzzles, mixed rule types (compact layout) ----------
# S1 (series, S01): arrow turns 45° clockwise each step; one more dot each step
def s1(rot, n, fill='white'):
    return [Item('arrow', 50, 38, 24, fill, rot=rot)] + dots(n, cy=82, gap=13, r=4.5)
s1a = s1(180, 5)
sp('sp-01', [('cell', s1(45 * k, k + 1)) for k in range(4)] + [('q',)],
   [s1a, s1(180, 4), s1(135, 5), s1(225, 5), s1(180, 5, 'dark')], s1a, 'A')

# S2 (matrix, S02): each row has a circle, a square and a triangle; each column has one shading
SH3 = ['circle', 'square', 'triangle']
FL3 = ['white', 'hatch', 'dark']
g2 = [[[Item(SH3[(r + c) % 3], 50, 52, 30, FL3[c])] for c in range(3)] for r in range(3)]
s2a = g2[2][2]
g2[2][2] = None
sp('sp-02', [('grid', g2)],
   [[Item('square', 50, 52, 30, 'hatch')], [Item('triangle', 50, 52, 30, 'dark')], s2a,
    [Item('circle', 50, 52, 30, 'dark')], [Item('square', 50, 52, 30, 'white')]], s2a, 'C')

# S3 (odd one out, S03): the inner shape has one more side than the outer shape, except in one
SIDES = {'triangle': 3, 'square': 4, 'diamond': 4, 'pentagon': 5, 'hexagon': 6}
pairs3 = [('triangle', 'square'), ('square', 'pentagon'), ('pentagon', 'hexagon'), ('square', 'triangle'), ('diamond', 'pentagon')]
figs3 = [[Item(o, 50, 52, 38, 'white'), Item(i, 50, 54, 14, 'mid')] for o, i in pairs3]
assert [LETTERS[k] for k, (o, i) in enumerate(pairs3) if SIDES[i] != SIDES[o] + 1] == ['D']
sp_odd('sp-03', figs3, 'D')

# S4 (analogy, S03 + S04): the first pair is a vertical-mirror reflection
a7 = [Item('chevron', 40, 40, 22, 'dark', rot=30), Item('circle', 76, 76, 9, 'white')]
c7 = [Item('flag', 40, 50, 24, 'light'), Item('dot', 78, 24, 6), Item('line', 76, 74, 12, rot=45)]
sp('sp-04', [('cell', a7), ('txt', '→'), ('cell', mv(a7)), ('txt', 'as'), ('cell', c7), ('txt', '→'), ('q',)],
   [mh(c7), mv(c7), turn(c7, 180), c7, turn(c7, 90)], mv(c7), 'B')

# S5 (rotation, S04): turn an L 90° clockwise
l2 = [Item('L', 50, 50, 30, 'hatch')]
sp('sp-05', [('cell', l2), ('txt', '↻'), ('q',)],
   [turn(l2, 270), mv(l2), turn(l2, 180), mv(turn(l2, 90)), turn(l2, 90)], turn(l2, 90), 'E')

# S6 (series, S01 + S04): whole figure turns 90° clockwise each step; flag shading alternates dark / white
d5 = [shade(turn(FLAGDOT, 90 * k), ('dark', 'white')[k % 2]) for k in range(3)]
d5a = shade(turn(FLAGDOT, 270), 'white')
d5_dotstuck = shade(turn(FLAGDOT[:1], 270), 'white') + [Item('dot', 22, 78, 7)]  # flag turned, dot not tracked
sp('sp-06', [('cell', f) for f in d5] + [('q',)],
   [mv(d5a), shade(turn(FLAGDOT, 270), 'dark'), shade(turn(FLAGDOT, 90), 'white'), d5a, d5_dotstuck], d5a, 'D')

# S7 (matrix, S02): along each row the arrow turns 90° clockwise; each row has one shading
FL7 = ['white', 'mid', 'dark']
g7 = [[[Item('arrow', 50, 50, 30, FL7[r], rot=(90 * (r + c)) % 360)] for c in range(3)] for r in range(3)]
s7a = g7[2][2]   # rot 360 -> 0, dark
g7[2][2] = None
sp('sp-07', [('grid', g7)],
   [s7a, [Item('arrow', 50, 50, 30, 'dark', rot=270)], [Item('arrow', 50, 50, 30, 'mid', rot=0)],
    [Item('arrow', 50, 50, 30, 'dark', rot=90)], [Item('arrow', 50, 50, 30, 'white', rot=0)]], s7a, 'A')

# S8 (reflection, S04): mirror image in a horizontal mirror line, three parts
s8 = [Item('flag', 46, 50, 24, 'light'), Item('dot', 22, 22, 6), Item('square', 80, 26, 7, 'dark')]
s8_dotstuck = mh(s8)[:1] + s8[1:]
sp('sp-08', [('cell', s8)], [turn(s8, 180), mv(s8), mh(s8), s8_dotstuck, s8], mh(s8), 'C', mirror='h')

# S9 (odd one out, S04): four are the same figure turned; one is a mirror image
s9 = [Item('chevron', 46, 46, 22, 'dark', rot=20), Item('dot', 80, 80, 6), Item('line', 22, 78, 10, rot=0)]
figs9 = odd('sp-09', s9, [turn(s9, 180), s9, turn(s9, 90), turn(s9, 270), mv(turn(s9, 90))], 'E')
save(os.path.join(OUT, 'sp-09.svg'), compact([], figs9))

# S10 (analogy, S03 + S04): turn 90° ANTIclockwise and dark becomes white
a10 = [Item('flag', 50, 50, 28, 'dark')]
c10 = [Item('L', 50, 50, 28, 'dark'), Item('dot', 80, 80, 6)]
c10a = shade(turn(c10, 270), 'white')
sp('sp-10', [('cell', a10), ('txt', '→'), ('cell', shade(turn(a10, 270), 'white')), ('txt', 'as'), ('cell', c10), ('txt', '→'), ('q',)],
   [shade(turn(c10, 90), 'white'), c10a, turn(c10, 270), shade(mv(c10), 'white'), shade(c10, 'white')], c10a, 'B')

# S11 (series, S01): the dot moves clockwise round the corners; the centre shape cycles circle, square, triangle
CORNER = {'TL': (20, 20), 'TR': (80, 20), 'BR': (80, 80), 'BL': (20, 80)}
CW = ['TL', 'TR', 'BR', 'BL']
def s11(k, shape=None, corner=None):
    x, y = CORNER[corner or CW[k % 4]]
    return [Item(shape or SH3[k % 3], 50, 52, 20, 'light'), Item('dot', x, y, 6)]
s11a = s11(4)   # square, TL
sp('sp-11', [('cell', s11(k)) for k in range(4)] + [('q',)],
   [s11a, s11(4, corner='TR'), s11(4, shape='circle'), s11(4, shape='triangle'), s11(4, corner='BL')], s11a, 'A')

# S12 (matrix, S04): column 2 = column 1 turned 90° clockwise; column 3 = column 1 turned 180°
rows12 = [[Item('flag', 46, 54, 24, 'dark'), Item('dot', 80, 20, 6)],
          [Item('L', 46, 50, 26, 'hatch'), Item('dot', 20, 20, 6)],
          [Item('chevron', 48, 46, 22, 'light', rot=0), Item('square', 80, 80, 7, 'dark')]]
g12 = [[r, turn(r, 90), turn(r, 180)] for r in rows12]
s12a = g12[2][2]
g12[2][2] = None
r3 = rows12[2]
sp('sp-12', [('grid', g12)], [mh(r3), mv(r3), turn(r3, 90), s12a, r3], s12a, 'D')

# ---------- Part E mini-test (compact layout, like the sprint) ----------
# E9: vertical mirror of a tilted flag + small circle
e9 = [Item('flag', 46, 52, 26, 'hatch', rot=315), Item('circle', 80, 80, 8, 'light')]
sp('ar-t1', [('cell', e9)], [e9, turn(e9, 90), mh(e9), mv(e9), turn(e9, 180)], mv(e9), 'D', mirror='v')

# E10: turn 90° anticlockwise
e10 = [Item('L', 46, 52, 26, 'dots'), Item('dot', 80, 80, 7)]
sp('ar-t2', [('cell', e10), ('txt', '↺'), ('q',)],
   [turn(e10, 90), mv(turn(e10, 270)), turn(e10, 270), turn(e10, 180), mh(e10)], turn(e10, 270), 'C')

# E11 (retrieval, Session 1 series): arrow turns 45° clockwise; shading cycles white, light, dark
fills = ['white', 'light', 'dark']
e11 = [[Item('arrow', fill=fills[k % 3], rot=45 * k)] for k in range(4)]
e11a = [Item('arrow', fill='light', rot=180)]
sp('ar-t3', [('cell', f) for f in e11] + [('q',)], [[Item('arrow', fill='white', rot=180)], e11a, [Item('arrow', fill='light', rot=135)],
                   [Item('arrow', fill='dark', rot=180)], [Item('arrow', fill='light', rot=225)]], e11a, 'B')

# E12 (retrieval, Session 2 matrices): each row one shape; each column one shading; the shape turns 90° per column
shapes = ['flag', 'L', 'arrow']
sh = ['white', 'hatch', 'dark']
grid = [[[Item(shapes[r], fill=sh[c], r=26, rot=90 * c)] for c in range(3)] for r in range(3)]
e12a = grid[2][2]
grid[2][2] = None
sp('ar-t4', [('grid', grid)], [[Item('arrow', fill='dark', r=26, rot=0)], [Item('arrow', fill='hatch', r=26, rot=180)],
                    [Item('L', fill='dark', r=26, rot=180)], e12a, [Item('arrow', fill='dark', r=26, rot=90)]], e12a, 'D')

# ---------- Part G challenge ----------
# G3: reflect in a vertical mirror line, THEN turn 90° clockwise
g3 = [Item('flag', 44, 54, 24, 'hatch'), Item('dot', 80, 22, 7), Item('square', 22, 82, 7, 'dark')]
g3a = turn(mv(g3), 90)
tq('ar-g1', g3, 'Mirror |, then turn 90° ↻',
   [turn(g3, 90), mh(g3), turn(mv(g3), 270), mv(g3), g3a], g3a, 'E')

# G4: three rules: chevron turns 45° clockwise; dot moves anticlockwise round the corners; shading alternates
order = ['TL', 'BL', 'BR', 'TR']  # anticlockwise from top left
def g4cell(k, f=None, corner=None, rot=None):
    x, y = CORNER[corner or order[k % 4]]
    return [Item('chevron', 50, 50, 22, f or ('dark', 'light')[k % 2], rot=45 * k if rot is None else rot), Item('dot', x, y, 6)]
g4 = [g4cell(k) for k in range(5)]
g4a = g4cell(5)  # rot 225, light, BL
seq('ar-g2', g4, [g4a, g4cell(5, f='dark'), g4cell(5, corner='TR'), g4cell(5, rot=180), g4cell(5, corner='BR')], g4a, 'A')

# ---------- Extension sheet ----------
# X9: analogy, horizontal mirror line
a = [Item('L', 46, 50, 26, 'dark'), Item('dot', 80, 20, 6)]
c = [Item('arrow', 44, 50, 26, 'light', rot=60), Item('square', 80, 80, 8, 'dark')]
ana('ar-x1', a, mh(a), c, [mv(c), turn(c, 180), c, mh(c), turn(c, 270)], mh(c), 'D')

# X10: odd one out, two markers
base = [Item('flag', 46, 54, 24, 'cross'), Item('dot', 80, 20, 6), Item('circle', 22, 80, 7, 'white')]
x8 = odd('ar-x2', base, [mh(base), turn(base, 90), base, turn(base, 270), turn(base, 180)], 'A')
save(os.path.join(OUT, 'ar-x2.svg'), odd_one_out(x8))

# X11: matrix: column 2 = column 1 mirrored in a vertical line; column 3 = column 2 mirrored in a horizontal line
rows = [[Item('flag', 46, 54, 24, 'dark'), Item('dot', 80, 20, 6)],
        [Item('L', 46, 50, 26, 'hatch'), Item('dot', 20, 20, 6)],
        [Item('arrow', 44, 52, 24, 'light', rot=30), Item('square', 80, 80, 7, 'dark')]]
grid = [[r, mv(r), mh(mv(r))] for r in rows]
x9a = grid[2][2]
grid[2][2] = None
r3 = rows[2]
mat('ar-x3', grid, [mv(r3), mh(r3), x9a, r3, turn(r3, 90)], x9a, 'C')

# X12: turn 90° anticlockwise, THEN reflect in a vertical mirror line (order matters)
x12 = [Item('flag', 44, 54, 24, 'dots'), Item('dot', 80, 20, 6), Item('triangle', 22, 80, 7, 'dark')]
x12a = mv(turn(x12, 270))
tq('ar-x4', x12, 'Turn 90° ↺, then mirror |',
   [turn(x12, 270), x12a, mv(x12), mh(x12), turn(mv(x12), 270)], x12a, 'B')

# ---------- Home set (10 timed puzzles, compact layout) ----------
# H1: vertical mirror
h1 = [Item('L', 46, 50, 28, 'dark'), Item('dot', 22, 22, 6)]
sp('ar-h1', [('cell', h1)], [turn(h1, 180), mv(h1), h1, mh(h1), turn(h1, 90)], mv(h1), 'B', mirror='v')
# H2: turn 90° clockwise
h2 = [Item('flag', 46, 54, 26, 'light'), Item('dot', 80, 80, 6)]
sp('ar-h2', [('cell', h2)], [turn(h2, 270), mv(h2), turn(h2, 180), mv(turn(h2, 90)), turn(h2, 90)],
   turn(h2, 90), 'E')
# H3: horizontal mirror
h3 = [Item('chevron', 46, 44, 24, 'hatch', rot=20), Item('dot', 80, 20, 6)]
sp('ar-h3', [('cell', h3)], [mh(h3), turn(h3, 180), mv(h3), h3, turn(h3, 90)], mh(h3), 'A', mirror='h')
# H4: turn 180°
h4 = [Item('arrow', 44, 50, 24, 'dark', rot=30), Item('square', 80, 22, 7, 'white'), Item('dot', 22, 80, 6)]
sp('ar-h4', [('cell', h4)], [mh(h4), mv(h4), turn(h4, 180), turn(h4, 90), turn(h4[:1], 180) + h4[1:]],
   turn(h4, 180), 'C')
# H5: odd one out (mirror among rotations)
h5b = [Item('flag', 46, 54, 26, 'mid'), Item('dot', 80, 22, 6)]
h5 = odd('ar-h5', h5b, [turn(h5b, 270), h5b, turn(h5b, 90), mv(h5b), turn(h5b, 180)], 'D')
save(os.path.join(OUT, 'ar-h5.svg'), compact([], h5))
# H6: series: turns 90° anticlockwise each step
h6 = [Item('L', 46, 50, 26, 'cross'), Item('dot', 80, 80, 6)]
sp('ar-h6', [('cell', turn(h6, -90 * k)) for k in range(3)] + [('q',)],
    [turn(h6, 90), mv(turn(h6, 90)), h6, turn(h6, 180), mh(h6)], turn(h6, 90), 'A')
# H7 (retrieval S01 series): dots + shading
h7 = [[Item('square', 50, 36, 18, ('white', 'dark')[k % 2])] + dots(k + 1, 78, 17, 6) for k in range(4)]
h7a = [Item('square', 50, 36, 18, 'white')] + dots(5, 78, 17, 6)
sp('ar-h7', [('cell', f) for f in h7] + [('q',)], [[Item('square', 50, 36, 18, 'dark')] + dots(5, 78, 17, 6), [Item('square', 50, 36, 18, 'white')] + dots(4, 78, 17, 6),
                  [Item('square', 50, 36, 18, 'light')] + dots(5, 78, 17, 6), [Item('circle', 50, 36, 18, 'white')] + dots(5, 78, 17, 6), h7a],
    h7a, 'E')
# H8 (retrieval S02 matrix): row = number of shapes and shading, column = shape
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
    if n == 3:
        pts = [(-1, 0), (0, 0), (1, 0)]
    elif n == 4:
        pts = [(-0.5, -1), (0.5, -1), (-0.5, 1), (0.5, 1)]
    else:
        pts = [(-1, -1), (0, -1), (1, -1), (-0.5, 1), (0.5, 1)]
    return [Item(kind, 50, 52, 38, 'white')] + [Item('dot', 50 + px * 11, cy + py * 6, 4) for px, py in pts]
h9_spec = [('square', 4), ('triangle', 3), ('pentagon', 5), ('hexagon', 5), ('diamond', 4)]
assert [LETTERS[k] for k, (s, n) in enumerate(h9_spec) if SIDES[s] != n] == ['D']
ANSWERS['ar-h9'] = 'D'
save(os.path.join(OUT, 'ar-h9.svg'), compact([], [sd(s, n) for s, n in h9_spec]))
# H10 (retrieval S03 analogy): shape turns 180° and shading swaps dark <-> white
a10h = [Item('arrow', fill='dark', r=28, rot=0)]
b10h = [Item('arrow', fill='white', r=28, rot=180)]
c10h = [Item('flag', fill='white', r=28, rot=90)]
c10ha = [Item('flag', fill='dark', r=28, rot=270)]
sp('ar-h10', [('cell', a10h), ('txt', '→'), ('cell', b10h), ('txt', 'as'), ('cell', c10h), ('txt', '→'), ('q',)], [[Item('flag', fill='dark', r=28, rot=90)], [Item('flag', fill='white', r=28, rot=270)], c10ha,
                                 mv(c10ha), [Item('flag', fill='dark', r=28, rot=0)]], c10ha, 'C')

for k, v in ANSWERS.items():
    print(k, v)
