"""Hand-made data graphs for Session 5 (run from the repo root:
    python3 worksheets/gate/session-05/diagrams/graphs.py).
Figure 1 and the rain graph use MADE-UP data, labelled as such on the graphs."""
import os
OUT = os.path.dirname(os.path.abspath(__file__))
INK = '#1a1a1a'


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'font-family="Inter, Arial, sans-serif">\n<rect width="{w}" height="{h}" fill="#ffffff"/>\n{body}\n</svg>\n')


# ---- Figure 1: water depth in one swamp (made-up)
months = 'J F M A M J J A S O N D'.split()
wet = [0, 0, 0, 0, 5, 20, 35, 40, 35, 25, 10, 0]
dry = [0, 0, 0, 0, 0, 5, 15, 25, 20, 10, 0, 0]
W, H = 500, 250
x0, y0, x1, y1 = 50, 30, 492, 186
X = lambda i: x0 + 16 + i * (x1 - x0 - 32) / 11
Y = lambda v: y1 - (v / 40) * (y1 - y0)
b = [f'<text x="{W/2}" y="18" text-anchor="middle" font-size="14" font-weight="700" fill="{INK}">Figure 1 · Water depth in one swamp (measured on the 15th)</text>']
for v in range(0, 41, 5):
    b.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{"#d0d0d0" if v % 10 == 0 else "#ededed"}" stroke-width="1"/>')
for v in range(0, 41, 10):
    b.append(f'<text x="{x0-7}" y="{Y(v)+5:.1f}" text-anchor="end" font-size="13" fill="{INK}">{v}</text>')
b.append(f'<line x1="{x0}" y1="{y0-4}" x2="{x0}" y2="{y1}" stroke="{INK}" stroke-width="1.8"/><line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{INK}" stroke-width="1.8"/>')
for i, m in enumerate(months):
    b.append(f'<text x="{X(i):.1f}" y="{y1+18}" text-anchor="middle" font-size="13" fill="{INK}">{m}</text>')
b.append(f'<text x="{(x0+x1)/2}" y="{y1+36}" text-anchor="middle" font-size="13" fill="{INK}">Month (January to December)</text>')
b.append(f'<text x="17" y="{(y0+y1)/2}" text-anchor="middle" font-size="13" fill="{INK}" transform="rotate(-90 17 {(y0+y1)/2})">Water depth (cm)</text>')
pw = ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(wet))
pd = ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(dry))
b.append(f'<polyline points="{pw}" fill="none" stroke="{INK}" stroke-width="2.6"/>')
b.append(f'<polyline points="{pd}" fill="none" stroke="{INK}" stroke-width="2.2" stroke-dasharray="7 5"/>')
b += [f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4.5" fill="#262626"/>' for i, v in enumerate(wet)]
b += [f'<rect x="{X(i)-4:.1f}" y="{Y(v)-4:.1f}" width="8" height="8" fill="#fff" stroke="{INK}" stroke-width="1.8"/>' for i, v in enumerate(dry)]
lx, ly = 68, 44
b.append(f'<rect x="{lx-8}" y="{ly-14}" width="200" height="48" fill="#fff" stroke="#9a9a9a" stroke-width="1"/>')
b.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+34}" y2="{ly}" stroke="{INK}" stroke-width="2.6"/><circle cx="{lx+17}" cy="{ly}" r="4.5" fill="#262626"/><text x="{lx+42}" y="{ly+4}" font-size="13" fill="{INK}">a wet year (solid line)</text>')
b.append(f'<line x1="{lx}" y1="{ly+22}" x2="{lx+34}" y2="{ly+22}" stroke="{INK}" stroke-width="2.2" stroke-dasharray="7 5"/><rect x="{lx+13}" y="{ly+18}" width="8" height="8" fill="#fff" stroke="{INK}" stroke-width="1.8"/><text x="{lx+42}" y="{ly+26}" font-size="13" fill="{INK}">a dry year (dashed line)</text>')
b.append(f'<text x="{W/2}" y="{H-8}" text-anchor="middle" font-size="12" font-style="italic" fill="#333">Made-up data for practice. 0 cm = the swamp is dry.</text>')
with open(os.path.join(OUT, 'swamp-depth.svg'), 'w') as f:
    f.write(svg(W, H, '\n'.join(b)))

# ---- QR column graph: rainfall at a school (made-up)
mon = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep']
rain = [20, 50, 85, 90, 75, 40]
W, H = 420, 220
x0, y0, x1, y1 = 48, 30, 410, 178
Yr = lambda v: y1 - (v / 100) * (y1 - y0)
b = [f'<text x="{W/2}" y="17" text-anchor="middle" font-size="13" font-weight="700" fill="{INK}">Rain at a Wheatbelt school (made-up data)</text>']
for v in range(0, 101, 10):
    b.append(f'<line x1="{x0}" y1="{Yr(v):.1f}" x2="{x1}" y2="{Yr(v):.1f}" stroke="{"#d0d0d0" if v % 20 == 0 else "#ededed"}" stroke-width="1"/>')
    if v % 20 == 0:
        b.append(f'<text x="{x0-6}" y="{Yr(v)+4:.1f}" text-anchor="end" font-size="12" fill="{INK}">{v}</text>')
step = (x1 - x0) / 6
for i, (m, v) in enumerate(zip(mon, rain)):
    cx = x0 + step * (i + .5)
    b.append(f'<rect x="{cx-19:.1f}" y="{Yr(v):.1f}" width="38" height="{y1-Yr(v):.1f}" fill="#9a9a9a" stroke="{INK}" stroke-width="1.6"/>')
    b.append(f'<text x="{cx:.1f}" y="{y1+16}" text-anchor="middle" font-size="12" fill="{INK}">{m}</text>')
b.append(f'<line x1="{x0}" y1="{y0-4}" x2="{x0}" y2="{y1}" stroke="{INK}" stroke-width="1.8"/><line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{INK}" stroke-width="1.8"/>')
b.append(f'<text x="14" y="{(y0+y1)/2}" text-anchor="middle" font-size="12" fill="{INK}" transform="rotate(-90 14 {(y0+y1)/2})">Rainfall (mm)</text>')
b.append(f'<text x="{(x0+x1)/2}" y="{H-6}" text-anchor="middle" font-size="12" fill="{INK}">Month</text>')
with open(os.path.join(OUT, 'qr-rain.svg'), 'w') as f:
    f.write(svg(W, H, '\n'.join(b)))
