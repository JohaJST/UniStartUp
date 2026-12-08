"""Генератор фонов hero-navy (static/images/heroes/*.svg).
Запуск: python tools/gen_hero_art.py static/images/heroes
Все рисунки оригинальные, без сторонних изображений."""
import math, random, os, sys
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
W, H = 1600, 640
TEAL, AMBER, WHITE = '#5EEAD4', '#FCD34D', '#FFFFFF'

def doc(body, extra_defs=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMaxYMid slice" fill="none">
<defs>
  <linearGradient id="fade" x1="0" x2="1" y1="0" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".42" stop-color="#fff" stop-opacity=".12"/>
    <stop offset=".72" stop-color="#fff" stop-opacity="1"/>
    <stop offset="1" stop-color="#fff" stop-opacity="1"/>
  </linearGradient>
  <mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
  <radialGradient id="glowT" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(1180 300) scale(520)">
    <stop offset="0" stop-color="{TEAL}" stop-opacity=".22"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glowA" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(1480 90) scale(300)">
    <stop offset="0" stop-color="{AMBER}" stop-opacity=".18"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/>
  </radialGradient>
  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
    <path d="M40 0H0V40" stroke="#fff" stroke-opacity=".06" stroke-width="1"/>
  </pattern>
  {extra_defs}
</defs>
<g mask="url(#m)" opacity=".62">
  <rect width="{W}" height="{H}" fill="url(#glowT)"/>
  <rect width="{W}" height="{H}" fill="url(#glowA)"/>
  <rect width="{W}" height="{H}" fill="url(#grid)"/>
{body}
</g>
</svg>
'''

def f(x): return f'{x:.1f}'.rstrip('0').rstrip('.')

def gear(cx, cy, r, teeth, depth, stroke, op, sw=2, hole=0.35, rot=0):
    pts = []
    n = teeth * 4
    for i in range(n):
        a = rot + 2*math.pi*i/n
        rr = r + (depth if (i % 4) in (1, 2) else 0)
        pts.append((cx + rr*math.cos(a), cy + rr*math.sin(a)))
    d = 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in pts) + ' Z'
    s = f'<path d="{d}" stroke="{stroke}" stroke-opacity="{op}" stroke-width="{sw}" stroke-linejoin="round"/>'
    s += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r*hole)}" stroke="{stroke}" stroke-opacity="{op}" stroke-width="{sw}"/>'
    s += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r*0.72)}" stroke="{stroke}" stroke-opacity="{op*0.5}" stroke-width="1" stroke-dasharray="4 6"/>'
    for k in range(6):
        a = rot + k*math.pi/3
        s += f'<line x1="{f(cx+r*hole*math.cos(a))}" y1="{f(cy+r*hole*math.sin(a))}" x2="{f(cx+r*0.72*math.cos(a))}" y2="{f(cy+r*0.72*math.sin(a))}" stroke="{stroke}" stroke-opacity="{op*0.6}" stroke-width="1.5"/>'
    return s

def dim(x1, y1, x2, y2, label, op=.35):
    # dimension line with ticks and label
    s = f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{TEAL}" stroke-opacity="{op}" stroke-width="1.2"/>'
    for (x, y) in ((x1, y1), (x2, y2)):
        if y1 == y2:
            s += f'<path d="M{x} {y-8} V{y+8}" stroke="{TEAL}" stroke-opacity="{op}" stroke-width="1.2"/>'
        else:
            s += f'<path d="M{x-8} {y} H{x+8}" stroke="{TEAL}" stroke-opacity="{op}" stroke-width="1.2"/>'
    mx, my = (x1+x2)/2, (y1+y2)/2
    s += f'<text x="{mx}" y="{my-8}" fill="{TEAL}" fill-opacity="{op+.15}" font-family="monospace" font-size="13" text-anchor="middle">{label}</text>'
    return s

# ---------------- Engineering ----------------
def engineering():
    b = ''
    b += gear(1240, 300, 170, 18, 22, WHITE, .30, 2.2, rot=0.05)
    b += gear(1488, 128, 92, 11, 18, TEAL, .42, 2, rot=0.2)
    b += gear(1470, 500, 110, 13, 18, WHITE, .22, 2, rot=0.1)
    b += gear(985, 470, 70, 9, 14, AMBER, .38, 1.8, rot=0.3)
    b += dim(1070, 560, 1410, 560, 'Ø 340')
    b += dim(1560, 30, 1560, 230, '184')
    # crosshair center marks
    for (x, y) in ((1240, 300), (1488, 128), (1470, 500), (985, 470)):
        b += f'<path d="M{x-14} {y} H{x+14} M{x} {y-14} V{y+14}" stroke="{AMBER}" stroke-opacity=".55" stroke-width="1.4"/>'
    # piston rod
    b += f'<path d="M1240 300 L1060 150 L860 150" stroke="#fff" stroke-opacity=".22" stroke-width="10" stroke-linecap="round"/>'
    b += f'<rect x="800" y="122" width="70" height="56" rx="6" stroke="#fff" stroke-opacity=".28" stroke-width="2"/>'
    b += f'<circle cx="1060" cy="150" r="9" stroke="{TEAL}" stroke-opacity=".6" stroke-width="2"/>'
    return doc(b)

# ---------------- Architecture ----------------
def architecture():
    b = ''
    # isometric tower wireframe
    def iso(x, y, z, ox=1220, oy=540, s=1.0):
        return (ox + (x - y) * 0.866 * s, oy + (x + y) * 0.5 * s - z * s)
    def poly(pts, col=WHITE, op=.3, sw=1.6, fill=None):
        d = 'M' + ' L'.join(f'{f(px)} {f(py)}' for px, py in pts) + ' Z'
        fl = f' fill="{fill}" fill-opacity=".05"' if fill else ''
        return f'<path d="{d}" stroke="{col}" stroke-opacity="{op}" stroke-width="{sw}" stroke-linejoin="round"{fl}/>'
    def box(x, y, w, d, h, z0=0, col=WHITE, op=.32, floors=0):
        s = ''
        top = [iso(x, y, z0+h), iso(x+w, y, z0+h), iso(x+w, y+d, z0+h), iso(x, y+d, z0+h)]
        left = [iso(x, y+d, z0), iso(x+w, y+d, z0), iso(x+w, y+d, z0+h), iso(x, y+d, z0+h)]
        right = [iso(x+w, y, z0), iso(x+w, y+d, z0), iso(x+w, y+d, z0+h), iso(x+w, y, z0+h)]
        s += poly(top, col, op, fill='#fff') + poly(left, col, op) + poly(right, col, op)
        for k in range(1, floors):
            zz = z0 + h*k/floors
            a, bb, c = iso(x, y+d, zz), iso(x+w, y+d, zz), iso(x+w, y, zz)
            s += f'<path d="M{f(a[0])} {f(a[1])} L{f(bb[0])} {f(bb[1])} L{f(c[0])} {f(c[1])}" stroke="#fff" stroke-opacity=".14" stroke-width="1"/>'
        return s
    b += box(-60, -60, 120, 120, 380, floors=14, op=.34)
    b += box(-200, 80, 150, 110, 170, floors=6, op=.26)
    b += box(90, -210, 130, 120, 240, floors=8, op=.26)
    b += box(-50, -50, 100, 100, 70, z0=380, col=TEAL, op=.5)
    # spire
    t = iso(0, 0, 520); bt = iso(0, 0, 450)
    b += f'<path d="M{f(bt[0])} {f(bt[1])} L{f(t[0])} {f(t[1])}" stroke="{AMBER}" stroke-opacity=".6" stroke-width="2"/>'
    # compass divider
    cx, cy = 900, 120
    b += f'<circle cx="{cx}" cy="{cy}" r="10" stroke="{AMBER}" stroke-opacity=".6" stroke-width="2"/>'
    b += f'<path d="M{cx-4} {cy+9} L{cx-90} {cy+300} M{cx+4} {cy+9} L{cx+120} {cy+290}" stroke="{AMBER}" stroke-opacity=".5" stroke-width="2.4" stroke-linecap="round"/>'
    b += f'<path d="M{cx-90} {cy+300} A310 310 0 0 0 {cx+120} {cy+290}" stroke="{AMBER}" stroke-opacity=".35" stroke-width="1.4" stroke-dasharray="6 7"/>'
    # site plan circles + dims
    b += dim(1330, 590, 1560, 590, '24 000')
    b += dim(1585, 120, 1585, 420, '48 m')
    b += f'<path d="M760 600 H1600" stroke="#fff" stroke-opacity=".18" stroke-width="1.2"/>'
    return doc(b)

# ---------------- IT ----------------
def it():
    random.seed(7)
    b = ''
    # circuit traces
    for i in range(16):
        x = random.randint(820, 1580); y = random.randint(30, 610)
        segs = [(x, y)]
        for _ in range(random.randint(2, 4)):
            if random.random() < .5: x += random.choice([-1, 1]) * random.randint(40, 140)
            else: y += random.choice([-1, 1]) * random.randint(30, 110)
            x = max(760, min(1600, x)); y = max(10, min(630, y))
            segs.append((x, y))
        col = TEAL if i % 3 == 0 else WHITE
        op = .45 if col == TEAL else .2
        d = 'M' + ' L'.join(f'{px} {py}' for px, py in segs)
        b += f'<path d="{d}" stroke="{col}" stroke-opacity="{op}" stroke-width="1.6" stroke-linejoin="round"/>'
        for px, py in (segs[0], segs[-1]):
            b += f'<circle cx="{px}" cy="{py}" r="4.5" stroke="{col}" stroke-opacity="{op+.1}" stroke-width="1.6" fill="#0F2A5C" fill-opacity=".6"/>'
    # chip
    b += '<rect x="1130" y="210" width="220" height="220" rx="22" stroke="#fff" stroke-opacity=".4" stroke-width="2.2" fill="#fff" fill-opacity=".04"/>'
    b += f'<rect x="1170" y="250" width="140" height="140" rx="12" stroke="{TEAL}" stroke-opacity=".55" stroke-width="1.8"/>'
    for k in range(7):
        o = 230 + k*30
        b += f'<path d="M{o+0} 210 V180 M{o} 430 V460 M1130 {o} H1100 M1350 {o} H1380" stroke="#fff" stroke-opacity=".32" stroke-width="2" stroke-linecap="round"/>'
    b += f'<text x="1240" y="336" fill="{TEAL}" fill-opacity=".75" font-family="monospace" font-weight="700" font-size="44" text-anchor="middle">&lt;/&gt;</text>'
    # neural net
    layers = [[(900, y) for y in (120, 220, 320)], [(1000, y) for y in (80, 170, 260, 350)], [(1090, y) for y in (150, 250)]]
    for la, lb in zip(layers, layers[1:]):
        for p in la:
            for q in lb:
                b += f'<path d="M{p[0]} {p[1]} L{q[0]} {q[1]}" stroke="{AMBER}" stroke-opacity=".18" stroke-width="1"/>'
    for la in layers:
        for p in la:
            b += f'<circle cx="{p[0]}" cy="{p[1]}" r="7" stroke="{AMBER}" stroke-opacity=".6" stroke-width="1.6" fill="#0F2A5C"/>'
    # code lines
    for k, w in enumerate([180, 120, 210, 90, 160]):
        y = 500 + k*22
        b += f'<rect x="{1420 + (k%2)*20}" y="{y}" width="{w*0.8}" height="6" rx="3" fill="#fff" fill-opacity=".16"/>'
    # binary
    random.seed(3)
    bits = ''.join(random.choice('01') for _ in range(18))
    b += f'<text x="1590" y="40" fill="#fff" fill-opacity=".18" font-family="monospace" font-size="16" text-anchor="end">{bits}</text>'
    return doc(b)

# ---------------- Finance ----------------
def finance():
    random.seed(11)
    b = ''
    # axes
    b += '<path d="M820 600 H1580 M820 600 V60" stroke="#fff" stroke-opacity=".22" stroke-width="1.4"/>'
    price = 470; pts = []
    for i in range(22):
        x = 850 + i*33
        o = price; c = price - random.randint(-30, 46)
        hi = min(o, c) - random.randint(6, 26); lo = max(o, c) + random.randint(6, 26)
        up = c < o
        col = TEAL if up else '#FCA5A5'
        b += f'<path d="M{x} {hi} V{lo}" stroke="{col}" stroke-opacity=".55" stroke-width="1.4"/>'
        b += f'<rect x="{x-9}" y="{min(o,c)}" width="18" height="{max(4,abs(o-c))}" rx="2" stroke="{col}" stroke-opacity=".7" stroke-width="1.4" fill="{col}" fill-opacity="{.25 if up else .08}"/>'
        price = max(190, min(560, c - 6))
        pts.append((x, c))
    # trend line (smooth)
    d = f'M{pts[0][0]} {pts[0][1]}'
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mx = (x0 + x1) / 2
        d += f' C{mx} {y0} {mx} {y1} {x1} {y1}'
    b += f'<path d="{d}" stroke="{AMBER}" stroke-opacity=".7" stroke-width="2.6" stroke-linecap="round"/>'
    lx, ly = pts[-1]
    b += f'<circle cx="{lx}" cy="{ly}" r="7" fill="{AMBER}" fill-opacity=".9"/><circle cx="{lx}" cy="{ly}" r="16" stroke="{AMBER}" stroke-opacity=".4" stroke-width="2"/>'
    # coins stack
    for k in range(6):
        y = 560 - k*16
        b += f'<ellipse cx="1500" cy="{y}" rx="58" ry="16" stroke="{AMBER}" stroke-opacity=".45" stroke-width="1.6" fill="#0F2A5C" fill-opacity=".5"/>'
    b += f'<text x="1500" y="{560-5*16+6}" fill="{AMBER}" fill-opacity=".75" font-family="Manrope, sans-serif" font-weight="800" font-size="18" text-anchor="middle">$</text>'
    # % ring
    b += f'<circle cx="1010" cy="150" r="70" stroke="#fff" stroke-opacity=".18" stroke-width="12"/>'
    circ = 2*math.pi*70
    b += f'<circle cx="1010" cy="150" r="70" stroke="{TEAL}" stroke-opacity=".7" stroke-width="12" stroke-dasharray="{circ*0.72:.1f} {circ:.1f}" transform="rotate(-90 1010 150)" stroke-linecap="round"/>'
    b += f'<text x="1010" y="160" fill="#fff" fill-opacity=".6" font-family="Manrope, sans-serif" font-weight="800" font-size="30" text-anchor="middle">+72%</text>'
    return doc(b)

# ---------------- University campus ----------------
def campus():
    b = ''
    base = 560
    # main hall with columns and pediment
    x0, x1 = 1020, 1420
    b += f'<path d="M{x0-30} {base} H{x1+30} M{x0-10} {base-14} H{x1+10} M{x0} {base-28} H{x1}" stroke="#fff" stroke-opacity=".34" stroke-width="2"/>'
    for i in range(9):
        x = x0 + 22 + i*(x1-x0-44)/8
        b += f'<path d="M{x-11} {base-28} V{base-240} M{x+11} {base-28} V{base-240}" stroke="#fff" stroke-opacity=".3" stroke-width="1.8"/>'
        b += f'<path d="M{x-16} {base-240} H{x+16} M{x-16} {base-32} H{x+16}" stroke="#fff" stroke-opacity=".3" stroke-width="1.8"/>'
    b += f'<path d="M{x0-10} {base-244} H{x1+10} V{base-270} H{x0-10} Z" stroke="#fff" stroke-opacity=".34" stroke-width="2" fill="#fff" fill-opacity=".03"/>'
    b += f'<path d="M{x0-20} {base-270} L{(x0+x1)/2} {base-360} L{x1+20} {base-270} Z" stroke="#fff" stroke-opacity=".36" stroke-width="2" fill="#fff" fill-opacity=".04"/>'
    b += f'<circle cx="{(x0+x1)/2}" cy="{base-300}" r="18" stroke="{AMBER}" stroke-opacity=".6" stroke-width="2"/>'
    # dome tower behind on the right
    tx = 1500
    b += f'<path d="M{tx-50} {base} V{base-300} H{tx+50} V{base}" stroke="#fff" stroke-opacity=".24" stroke-width="1.8"/>'
    b += f'<path d="M{tx-50} {base-300} A50 60 0 0 1 {tx+50} {base-300}" stroke="{TEAL}" stroke-opacity=".5" stroke-width="2"/>'
    b += f'<path d="M{tx} {base-360} V{base-410}" stroke="{TEAL}" stroke-opacity=".5" stroke-width="2"/>'
    for k in range(5):
        y = base - 50 - k*50
        b += f'<rect x="{tx-30}" y="{y-28}" width="18" height="28" rx="9" stroke="#fff" stroke-opacity=".2" stroke-width="1.4"/><rect x="{tx+12}" y="{y-28}" width="18" height="28" rx="9" stroke="#fff" stroke-opacity=".2" stroke-width="1.4"/>'
    # left modern block (glass)
    bx = 860
    b += f'<path d="M{bx} {base} V{base-200} H{bx+140} V{base}" stroke="#fff" stroke-opacity=".22" stroke-width="1.6"/>'
    for r in range(6):
        for c in range(4):
            b += f'<rect x="{bx+12+c*32}" y="{base-188+r*30}" width="22" height="18" rx="2" stroke="{TEAL}" stroke-opacity=".22" stroke-width="1.2"/>'
    # trees
    for tx2 in (980, 1450, 1560):
        b += f'<circle cx="{tx2}" cy="{base-40}" r="26" stroke="#fff" stroke-opacity=".18" stroke-width="1.4"/><path d="M{tx2} {base-14} V{base}" stroke="#fff" stroke-opacity=".18" stroke-width="1.4"/>'
    # graduation cap floating
    gx, gy = 1300, 110
    b += f'<path d="M{gx-70} {gy} L{gx} {gy-32} L{gx+70} {gy} L{gx} {gy+32} Z" stroke="{AMBER}" stroke-opacity=".7" stroke-width="2.2" fill="{AMBER}" fill-opacity=".08"/>'
    b += f'<path d="M{gx-40} {gy+16} V{gy+48} Q{gx} {gy+70} {gx+40} {gy+48} V{gy+16}" stroke="{AMBER}" stroke-opacity=".6" stroke-width="2.2"/>'
    b += f'<path d="M{gx+70} {gy} V{gy+44}" stroke="{AMBER}" stroke-opacity=".6" stroke-width="2"/><circle cx="{gx+70}" cy="{gy+50}" r="6" fill="{AMBER}" fill-opacity=".7"/>'
    # stars / sparkles
    random.seed(5)
    for _ in range(26):
        sx, sy = random.randint(820, 1590), random.randint(20, 230)
        r = random.choice([1.2, 1.6, 2.2])
        b += f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="#fff" fill-opacity="{random.choice([.25,.4,.55])}"/>'
    b += f'<path d="M800 {base} H1600" stroke="#fff" stroke-opacity=".2" stroke-width="1.4"/>'
    return doc(b)

# ---------------- Track (study path) ----------------
def track():
    b = ''
    path = 'M780 592 C 920 592, 960 492, 1080 492 S 1220 572, 1320 516 S 1430 420, 1540 396'
    b += f'<path d="{path}" stroke="#fff" stroke-opacity=".16" stroke-width="34" stroke-linecap="round"/>'
    b += f'<path d="{path}" stroke="#fff" stroke-opacity=".45" stroke-width="2" stroke-dasharray="14 12" stroke-linecap="round"/>'
    nodes = [(880, 578, 'F', AMBER), (1080, 492, '1', TEAL), (1290, 532, '2', TEAL), (1440, 432, '3', TEAL)]
    for x, y, lab, col in nodes:
        b += f'<circle cx="{x}" cy="{y}" r="26" fill="#0F2A5C" fill-opacity=".85" stroke="{col}" stroke-opacity=".8" stroke-width="2.4"/>'
        b += f'<circle cx="{x}" cy="{y}" r="40" stroke="{col}" stroke-opacity=".25" stroke-width="1.4"/>'
        b += f'<text x="{x}" y="{y+8}" fill="{col}" fill-opacity=".95" font-family="Manrope, sans-serif" font-weight="800" font-size="22" text-anchor="middle">{lab}</text>'
    # finish flag + cap
    fx, fy = 1540, 396
    b += f'<path d="M{fx} {fy} V{fy-110}" stroke="{AMBER}" stroke-opacity=".8" stroke-width="3" stroke-linecap="round"/>'
    b += f'<path d="M{fx} {fy-110} H{fx+56} L{fx+44} {fy-90} L{fx+56} {fy-70} H{fx}" stroke="{AMBER}" stroke-opacity=".8" stroke-width="2.4" fill="{AMBER}" fill-opacity=".18" stroke-linejoin="round"/>'
    b += f'<circle cx="{fx}" cy="{fy}" r="10" fill="{AMBER}" fill-opacity=".85"/>'
    # milestones ticks / years scale
    # compass rose
    cx, cy = 960, 250
    b += f'<circle cx="{cx}" cy="{cy}" r="60" stroke="#fff" stroke-opacity=".22" stroke-width="1.6"/><circle cx="{cx}" cy="{cy}" r="44" stroke="#fff" stroke-opacity=".14" stroke-width="1" stroke-dasharray="3 5"/>'
    b += f'<path d="M{cx} {cy-58} L{cx+12} {cy} L{cx} {cy+58} L{cx-12} {cy} Z" stroke="{TEAL}" stroke-opacity=".6" stroke-width="1.8" fill="{TEAL}" fill-opacity=".12"/>'
    b += f'<path d="M{cx-58} {cy} L{cx} {cy-10} L{cx+58} {cy} L{cx} {cy+10} Z" stroke="#fff" stroke-opacity=".3" stroke-width="1.4"/>'
    random.seed(9)
    for _ in range(18):
        sx, sy = random.randint(820, 1590), random.randint(20, 300)
        b += f'<circle cx="{sx}" cy="{sy}" r="{random.choice([1.2,1.8])}" fill="#fff" fill-opacity="{random.choice([.25,.45])}"/>'
    return doc(b)

for name, fn in [('dir-engineering', engineering), ('dir-architecture', architecture), ('dir-it', it), ('dir-finance', finance), ('uni-campus', campus), ('track-path', track)]:
    with open(os.path.join(OUT, name + '.svg'), 'w') as fh:
        fh.write(fn())
print('ok')
