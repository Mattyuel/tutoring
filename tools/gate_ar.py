"""gate_ar.py: draws greyscale abstract-reasoning puzzles (sequences, matrices, odd-one-out,
analogies, rotations/reflections) as SVG for the GATE / ASET holiday program.

Usage, from a session's diagrams/make.py:

    import sys; sys.path.insert(0, 'tools')          # run from the repo root
    from gate_ar import *
    # a cell is a list of Item(...) drawn inside a square box (coordinates in a 100 x 100 box)
    frames = [[Item('triangle', 50, 50, 30, 'dark', rot=90 * i)] for i in range(4)]
    options = [[Item('triangle', 50, 50, 30, 'dark', rot=r)] for r in (0, 90, 180, 270, 45)]
    save('diagrams/s01-ar-1.svg', sequence(frames, options))

Each puzzle is a pure function of its spec, so the intended answer can be checked in code
(see check_unique in a make.py). The style matches templates/style-guide.md: greyscale only
(white, light #e6e6e6, mid #9a9a9a, dark #262626, plus hatch and dots patterns), 2 px strokes,
Inter/Arial labels. Questions must refer to shading, patterns and positions, never colours.
"""
import math
from dataclasses import dataclass, field

FILL = {'white': '#ffffff', 'light': '#e6e6e6', 'mid': '#9a9a9a', 'dark': '#262626',
        'hatch': 'url(#hatch)', 'dots': 'url(#dots)', 'cross': 'url(#xhatch)', 'none': 'none'}
INK = '#1a1a1a'
DEFS = """<defs>
<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<rect width="8" height="8" fill="#fff"/><line x1="0" y1="0" x2="0" y2="8" stroke="#1a1a1a" stroke-width="2.2"/></pattern>
<pattern id="xhatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<rect width="8" height="8" fill="#fff"/><path d="M0 0V8M0 0H8" stroke="#1a1a1a" stroke-width="1.6"/></pattern>
<pattern id="dots" width="8" height="8" patternUnits="userSpaceOnUse">
<rect width="8" height="8" fill="#fff"/><circle cx="4" cy="4" r="1.7" fill="#1a1a1a"/></pattern>
</defs>"""

# Unit outlines (radius 1, pointing "up" at rot=0). Angles in degrees, clockwise on screen.
def _poly(n, start=-90):
    return [(math.cos(math.radians(start + 360 * k / n)), math.sin(math.radians(start + 360 * k / n))) for k in range(n)]

SHAPES = {
    'triangle': _poly(3), 'square': [(-.78, -.78), (.78, -.78), (.78, .78), (-.78, .78)],
    'diamond': _poly(4), 'pentagon': _poly(5), 'hexagon': _poly(6), 'octagon': _poly(8, -67.5),
    'star': [p for k in range(10) for p in [(math.cos(math.radians(-90 + 36 * k)) * (1 if k % 2 == 0 else .42),
                                              math.sin(math.radians(-90 + 36 * k)) * (1 if k % 2 == 0 else .42))]],
    'cross': [(-.3, -1), (.3, -1), (.3, -.3), (1, -.3), (1, .3), (.3, .3), (.3, 1), (-.3, 1), (-.3, .3), (-1, .3), (-1, -.3), (-.3, -.3)],
    'arrow': [(0, -1), (.7, -.2), (.25, -.2), (.25, 1), (-.25, 1), (-.25, -.2), (-.7, -.2)],
    'rect': [(-1, -.5), (1, -.5), (1, .5), (-1, .5)],
    'trapezium': [(-.5, -.6), (.5, -.6), (1, .6), (-1, .6)],
    'kite': [(0, -1), (.6, -.3), (0, 1), (-.6, -.3)],
    'flag': [(-.6, 1), (-.6, -1), (.8, -.6), (-.4, -.2), (-.4, 1)],  # asymmetric: good for reflections
    'L': [(-.6, -1), (-.15, -1), (-.15, .55), (.7, .55), (.7, 1), (-.6, 1)],  # asymmetric
    'chevron': [(-1, -.4), (0, .4), (1, -.4), (1, .2), (0, 1), (-1, .2)],
}


@dataclass
class Item:
    """One mark inside a cell. kind: a SHAPES key, 'circle', 'semicircle', 'line', 'dot', 'arc',
    'text'. (x, y) centre in a 100 x 100 cell; r = size; fill: FILL key; rot = degrees clockwise;
    flip = mirror left-right before rotating; label = text for kind 'text'."""
    kind: str
    x: float = 50
    y: float = 50
    r: float = 28
    fill: str = 'white'
    rot: float = 0
    flip: bool = False
    stroke: float = 2.2
    label: str = ''


def _pts(it, ox, oy, s):
    out = []
    for px, py in SHAPES[it.kind]:
        if it.flip:
            px = -px
        a = math.radians(it.rot)
        qx, qy = px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)
        out.append((ox + (it.x + qx * it.r) * s, oy + (it.y + qy * it.r) * s))
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in out)


def draw_item(it, ox, oy, s=1.0):
    f = FILL[it.fill]
    st = f'stroke="{INK}" stroke-width="{it.stroke}" stroke-linejoin="round"'
    cx, cy, r = ox + it.x * s, oy + it.y * s, it.r * s
    if it.kind == 'circle':
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{f}" {st}/>'
    if it.kind == 'dot':
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{FILL.get(it.fill, INK) if it.fill != "white" else INK}" stroke="none"/>'
    if it.kind == 'semicircle':  # flat side down at rot=0
        a = math.radians(it.rot)
        def p(px, py):
            px = -px if it.flip else px
            return (cx + (px * math.cos(a) - py * math.sin(a)) * r, cy + (px * math.sin(a) + py * math.cos(a)) * r)
        (x1, y1), (x2, y2) = p(-1, .4), p(1, .4)
        return f'<path d="M{x1:.1f},{y1:.1f} A{r:.1f},{r:.1f} 0 0 1 {x2:.1f},{y2:.1f} Z" fill="{f}" {st}/>'
    if it.kind == 'line':  # a line through the centre, length 2r, rot 0 = vertical
        a = math.radians(it.rot)
        dx, dy = math.sin(a) * r, -math.cos(a) * r
        return f'<line x1="{cx - dx:.1f}" y1="{cy - dy:.1f}" x2="{cx + dx:.1f}" y2="{cy + dy:.1f}" stroke="{INK}" stroke-width="{it.stroke + .6}" stroke-linecap="round"/>'
    if it.kind == 'text':
        return f'<text x="{cx:.1f}" y="{cy + r * .35:.1f}" text-anchor="middle" font-size="{r:.0f}" font-weight="700" fill="{INK}">{it.label}</text>'
    return f'<polygon points="{_pts(it, ox, oy, s)}" fill="{f}" {st}/>'


def cell(items, x, y, size=100, box=True, label=None, qmark=False):
    s = size / 100
    out = []
    if box:
        out.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="#fff" stroke="{INK}" stroke-width="1.6" rx="3"/>')
    if qmark:
        out.append(f'<text x="{x + size / 2}" y="{y + size * .64}" text-anchor="middle" font-size="{size * .45:.0f}" font-weight="800" fill="{INK}">?</text>')
    for it in items or []:
        out.append(draw_item(it, x, y, s))
    if label:
        out.append(f'<text x="{x + size / 2}" y="{y + size + 20}" text-anchor="middle" font-size="15" font-weight="700" fill="{INK}">{label}</text>')
    return '\n'.join(out)


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'font-family="Inter, Arial, sans-serif">\n{DEFS}\n<rect width="{w}" height="{h}" fill="#ffffff"/>\n{body}\n</svg>\n')


LETTERS = 'ABCDE'


def options_row(options, y, size=80, gap=24, x0=None, width=None):
    n = len(options)
    total = n * size + (n - 1) * gap
    x0 = x0 if x0 is not None else ((width or total) - total) / 2
    return '\n'.join(cell(o, x0 + i * (size + gap), y, size, label=LETTERS[i]) for i, o in enumerate(options)), total


def sequence(frames, options, size=80, gap=16, title=None):
    """Frames left to right, then a '?' box, then answer options A-E underneath."""
    n = len(frames) + 1
    w = max(n * size + (n - 1) * gap, len(options) * (size + 24) - 24) + 40
    top = 34 if title else 10
    body = []
    if title:
        body.append(f'<text x="20" y="22" font-size="14" font-weight="700" fill="{INK}">{title}</text>')
    x0 = (w - (n * size + (n - 1) * gap)) / 2
    for i, f in enumerate(frames):
        body.append(cell(f, x0 + i * (size + gap), top, size))
    body.append(cell(None, x0 + (n - 1) * (size + gap), top, size, qmark=True))
    oy = top + size + 34
    body.append(f'<line x1="20" y1="{oy - 14}" x2="{w - 20}" y2="{oy - 14}" stroke="#bdbdbd" stroke-width="1.2"/>')
    row, _ = options_row(options, oy, size, width=w)
    body.append(row)
    return svg(w, oy + size + 30, '\n'.join(body))


def matrix(grid, options, size=80, title=None):
    """grid: rows of cells (lists of Items); use None for the missing '?' cell."""
    rows, cols = len(grid), len(grid[0])
    gw = cols * size
    w = max(gw, len(options) * (size + 24) - 24) + 40
    top = 34 if title else 10
    x0 = (w - gw) / 2
    body = []
    if title:
        body.append(f'<text x="20" y="22" font-size="14" font-weight="700" fill="{INK}">{title}</text>')
    for r in range(rows):
        for c in range(cols):
            g = grid[r][c]
            body.append(cell(g, x0 + c * size, top + r * size, size, qmark=g is None))
    oy = top + rows * size + 36
    body.append(f'<line x1="20" y1="{oy - 16}" x2="{w - 20}" y2="{oy - 16}" stroke="#bdbdbd" stroke-width="1.2"/>')
    row, _ = options_row(options, oy, size, width=w)
    body.append(row)
    return svg(w, oy + size + 30, '\n'.join(body))


def odd_one_out(figures, size=80):
    """Five figures labelled A-E; one does not follow the rule shared by the others."""
    w = len(figures) * (size + 24) - 24 + 40
    row, _ = options_row(figures, 10, size, width=w)
    return svg(w, size + 40, row)


def analogy(a, b, c, options, size=80):
    """a is to b as c is to ? : options A-E underneath."""
    gap, arrow = 16, 44
    parts = [a, b, None, c, None]
    total = 4 * size + 3 * gap + arrow
    w = max(total, len(options) * (size + 24) - 24) + 40
    x = (w - total) / 2
    top = 10
    body = [cell(a, x, top, size)]
    x += size + gap
    body.append(f'<text x="{x - gap / 2}" y="{top + size / 2 + 6}" text-anchor="middle" font-size="18" fill="{INK}">→</text>')
    body.append(cell(b, x, top, size))
    x += size + gap
    body.append(f'<text x="{x + arrow / 2 - gap / 2}" y="{top + size / 2 + 6}" text-anchor="middle" font-size="16" font-weight="700" fill="{INK}">as</text>')
    x += arrow
    body.append(cell(c, x, top, size))
    x += size + gap
    body.append(f'<text x="{x - gap / 2}" y="{top + size / 2 + 6}" text-anchor="middle" font-size="18" fill="{INK}">→</text>')
    body.append(cell(None, x, top, size, qmark=True))
    oy = top + size + 36
    body.append(f'<line x1="20" y1="{oy - 16}" x2="{w - 20}" y2="{oy - 16}" stroke="#bdbdbd" stroke-width="1.2"/>')
    row, _ = options_row(options, oy, size, width=w)
    body.append(row)
    return svg(w, oy + size + 30, '\n'.join(body))


def figure_row(figures, labels=None, size=90, caption=None):
    """Plain row of figures (for strategy-lesson worked examples)."""
    labels = labels or [None] * len(figures)
    w = len(figures) * (size + 24) - 24 + 40
    x0 = 20
    body = [cell(f, x0 + i * (size + 24), 10, size, label=l) for i, (f, l) in enumerate(zip(figures, labels))]
    h = size + (40 if any(labels) else 20)
    if caption:
        body.append(f'<text x="{w / 2}" y="{h + 6}" text-anchor="middle" font-size="13" fill="{INK}">{caption}</text>')
        h += 16
    return svg(w, h, '\n'.join(body))


def save(path, text):
    import os
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w') as f:
        f.write(text)


def _geom(it):
    """What is actually drawn, so rotations that look identical (a square turned 90 degrees)
    compare equal and visually different marks never do."""
    rnd = lambda v: round(v * 2) / 2
    if it.kind in SHAPES:
        pts = [tuple(map(float, p.split(','))) for p in _pts(it, 0, 0, 1).split()]
        return (it.kind if it.kind not in ('square', 'diamond') else 'quad', it.fill,
                tuple(sorted({(rnd(x), rnd(y)) for x, y in pts})))
    if it.kind in ('circle', 'dot'):
        return (it.kind, it.fill, rnd(it.x), rnd(it.y), rnd(it.r))
    if it.kind == 'line':
        a = math.radians(it.rot)
        dx, dy = math.sin(a) * it.r, -math.cos(a) * it.r
        return ("line", tuple(sorted({(rnd(it.x - dx), rnd(it.y - dy)), (rnd(it.x + dx), rnd(it.y + dy))})))
    if it.kind == 'semicircle':
        return ('semi', it.fill, rnd(it.x), rnd(it.y), rnd(it.r), round(((-it.rot if it.flip else it.rot) % 360) / 5))
    return (it.kind, it.label, rnd(it.x), rnd(it.y), rnd(it.r))


def signature(cell_items):
    return sorted(map(repr, (_geom(i) for i in cell_items or [])))


def same(a, b):
    """True if two cells look identical (used to check that exactly one option is correct)."""
    return signature(a) == signature(b)


def check_unique(answer_cell, options, expected_letter):
    """Assert that exactly the expected option looks like the answer, and that no two options
    look alike (a duplicated distractor gives the game away)."""
    sigs = [repr(signature(o)) for o in options]
    assert len(set(sigs)) == len(sigs), f'two options look identical: {sigs}'
    hits = [LETTERS[i] for i, o in enumerate(options) if same(o, answer_cell)]
    assert hits == [expected_letter], f'expected only {expected_letter} to match, got {hits}'
