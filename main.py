#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot - procedural illustration (PIL, 2x supersampled)."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2                      # supersample factor
W = H = 1024 * S
rng = random.Random(20527)

def C(hexs, a=255):
    h = hexs.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

def sc(v):  # scale scalar / tuple
    if isinstance(v, (list, tuple)):
        return tuple(x * S for x in v)
    return v * S

img = Image.new('RGBA', (W, H), C('#2b1608'))
d = ImageDraw.Draw(img, 'RGBA')

# ---------- background: warm gradient + glow ----------
for y in range(H):
    t = y / H
    r = int(43 + 90 * math.sin(t * math.pi) ** 1.5)
    g = int(22 + 48 * math.sin(t * math.pi) ** 1.5)
    b = int(14 + 18 * (1 - t))
    d.line([(0, y), (W, y)], fill=(r, g, b, 255))
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
for rad, a in [(620, 26), (480, 34), (340, 44), (220, 52)]:
    gd.ellipse(sc((512-rad, 430-rad, 512+rad, 430+rad)), fill=(255, 176, 84, a))
img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60 * S)))
d = ImageDraw.Draw(img, 'RGBA')

# wooden wall planks
for x in range(0, 1024, 86):
    d.line(sc((x, 120, x, 1024)), fill=C('#000000', 55), width=3 * S)
    d.line(sc((x+3, 120, x+3, 1024)), fill=C('#ffb066', 26), width=2 * S)
for _ in range(900):  # wood grain flecks
    x, y = rng.uniform(0, 1024), rng.uniform(130, 1024)
    d.line(sc((x, y, x + rng.uniform(6, 26), y + rng.uniform(-2, 2))),
           fill=C('#ffcf9a', rng.randint(10, 34)), width=S)

# shelves with jars / bowls (left & right, behind chef)
def shelf(x0, y, x1):
    d.rounded_rectangle(sc((x0, y, x1, y+16)), 6*S, fill=C('#5a3312'), outline=C('#2e1806'), width=3*S)
    d.rectangle(sc((x0, y, x1, y+5)), fill=C('#a06a30'))
def jar(cx, base, w, h, body, lid):
    d.rounded_rectangle(sc((cx-w/2, base-h, cx+w/2, base)), 9*S, fill=C(body), outline=C('#33190a'), width=3*S)
    d.rounded_rectangle(sc((cx-w/2-3, base-h-13, cx+w/2+3, base-h+3)), 6*S, fill=C(lid), outline=C('#33190a'), width=3*S)
    d.rounded_rectangle(sc((cx-w/2+7, base-h+12, cx-w/2+15, base-12)), 4*S, fill=C('#ffffff', 70))
    for i in range(14):
        px, py = cx + rng.uniform(-w/2+8, w/2-8), base - rng.uniform(8, h-8)
        d.ellipse(sc((px-4, py-4, px+4, py+4)), fill=C('#ffffff', 45))
def stack_bowls(cx, base, n, col):
    for i in range(n):
        yy = base - i * 17
        d.pieslice(sc((cx-42, yy-30, cx+42, yy+34)), 0, 180, fill=C(col), outline=C('#33190a'), width=3*S)
        d.ellipse(sc((cx-42, yy-9, cx+42, yy+9)), fill=C('#fff3df'), outline=C('#33190a'), width=3*S)

shelf(28, 330, 252); shelf(772, 330, 996)
jar(78, 330, 62, 92, '#c94f30', '#7a2c14'); jar(152, 330, 54, 74, '#e8a33d', '#8a5a16')
stack_bowls(216, 332, 3, '#31556e')
jar(824, 330, 56, 82, '#7d9b4a', '#43591f'); stack_bowls(898, 332, 3, '#a63d50')
jar(958, 330, 48, 66, '#e5d3a8', '#9a7a3a')
shelf(36, 512, 206); shelf(818, 512, 988)
jar(86, 512, 52, 70, '#b8452e', '#6e2412'); jar(152, 512, 46, 58, '#d9b45c', '#8a6a20')
jar(872, 512, 52, 72, '#c96a35', '#7a3a16'); jar(938, 512, 46, 58, '#8fae5a', '#4d6628')

# menu boards
for bx in (52, 884):
    d.rounded_rectangle(sc((bx, 150, bx+88, 268)), 8*S, fill=C('#f3e2bc'), outline=C('#5a3312'), width=5*S)
    d.ellipse(sc((bx+26, 162, bx+62, 198)), outline=C('#b8452e'), width=5*S)
    for i in range(4):
        yy = 214 + i * 14
        d.line(sc((bx+16, yy, bx+72-rng.randint(0, 22), yy)), fill=C('#6b4a26'), width=5*S)

# noren curtain across the top
d.rectangle(sc((0, 0, 1024, 34)), fill=C('#3d1e08'))
for i in range(6):
    x0 = i * 171
    col = '#274b63' if i % 2 == 0 else '#2f5872'
    d.rounded_rectangle(sc((x0+4, 30, x0+167, 150)), 10*S, fill=C(col), outline=C('#16293a'), width=3*S)
    d.ellipse(sc((x0+52, 58, x0+119, 125)), outline=C('#f3e2bc', 210), width=6*S)
    d.ellipse(sc((x0+74, 80, x0+97, 103)), fill=C('#e8a33d'))
    for fx in range(x0+16, x0+160, 22):
        d.line(sc((fx, 38, fx, 142)), fill=C('#000000', 40), width=2*S)

# paper lanterns with glow
def lantern(cx, cy, r, col, glowcol):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for rad, a in [(r*2.6, 30), (r*1.8, 44), (r*1.25, 60)]:
        ld.ellipse(sc((cx-rad, cy-rad, cx+rad, cy+rad)), fill=C(glowcol, a))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(26*S)))
    dd = ImageDraw.Draw(img, 'RGBA')
    dd.line(sc((cx, 120, cx, cy-r-14)), fill=C('#1c0e04'), width=4*S)
    dd.ellipse(sc((cx-r, cy-r*0.82, cx+r, cy+r*0.82)), fill=C(col), outline=C('#7a2c14'), width=4*S)
    for k in range(-3, 4):
        xx = cx + k * r / 3.4
        hh = r * 0.82 * math.sqrt(max(0.05, 1 - (k/3.6)**2))
        dd.arc(sc((xx-r*0.34, cy-hh, xx+r*0.34, cy+hh)), 90, 270, fill=C('#000000', 70), width=3*S)
        dd.arc(sc((xx-r*0.34, cy-hh, xx+r*0.34, cy+hh)), 270, 90, fill=C('#ffffff', 60), width=3*S)
    dd.ellipse(sc((cx-r*0.55, cy-r*0.62, cx-r*0.05, cy-r*0.1)), fill=C('#ffffff', 95))
    dd.rounded_rectangle(sc((cx-17, cy-r*0.82-15, cx+17, cy-r*0.82+3)), 5*S, fill=C('#3d1e08'))
    dd.rounded_rectangle(sc((cx-17, cy+r*0.82-3, cx+17, cy+r*0.82+15)), 5*S, fill=C('#3d1e08'))
    for tx in range(-14, 15, 7):
        dd.line(sc((cx+tx, cy+r*0.82+15, cx+tx*1.4, cy+r*0.82+46)), fill=C('#c94f30'), width=3*S)
    return dd
d = lantern(150, 238, 58, '#ffb84d', '#ff9a3d')
d = lantern(874, 238, 58, '#ff8a5c', '#ff7a3d')

# ---------- helpers for character ----------
def bez(p0, p1, p2, p3, n=42):
    pts = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        pts.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                    u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
    return pts

SKIN, SKIN_D, SKIN_L = '#f0714f', '#c94a30', '#ffa07e'
def tentacle(pts, w0, w1):
    """Tapered tentacle: dark outline pass, body pass, highlight, suckers."""
    for i, (x, y) in enumerate(pts):
        t = i / (len(pts) - 1); r = (w0 + (w1 - w0) * t) / 2
        d.ellipse(sc((x-r-5, y-r-5, x+r+5, y+r+5)), fill=C('#7a2413'))
    for i, (x, y) in enumerate(pts):
        t = i / (len(pts) - 1); r = (w0 + (w1 - w0) * t) / 2
        d.ellipse(sc((x-r, y-r, x+r, y+r)), fill=C(SKIN))
    for i, (x, y) in enumerate(pts):  # top highlight
        t = i / (len(pts) - 1); r = (w0 + (w1 - w0) * t) / 2
        d.ellipse(sc((x-r*0.62, y-r*0.95, x+r*0.25, y-r*0.25)), fill=C(SKIN_L, 130))
    for i in range(4, len(pts) - 2, 4):  # suckers along underside
        x, y = pts[i]; t = i / (len(pts) - 1); r = (w0 + (w1 - w0) * t) / 2
        sr = max(4.5, r * 0.34)
        d.ellipse(sc((x-sr, y+r*0.32-sr*0.7, x+sr, y+r*0.32+sr*0.7)),
                   fill=C('#ffd9c4'), outline=C(SKIN_D), width=2*S)
    # spots
    for i in range(2, len(pts) - 2, 6):
        x, y = pts[i]; t = i / (len(pts) - 1); r = (w0 + (w1 - w0) * t) / 2
        d.ellipse(sc((x-r*0.2, y-r*0.75, x+r*0.28, y-r*0.3)), fill=C(SKIN_D, 90))

def bowl(cx, cy, r, broth='#e8933a', rim='#31556e', toppings=True):
    d.pieslice(sc((cx-r, cy-r*0.62, cx+r, cy+r*0.95)), 0, 180, fill=C(rim), outline=C('#1c0e04'), width=4*S)
    d.arc(sc((cx-r*0.8, cy-r*0.1, cx+r*0.8, cy+r*0.8)), 15, 165, fill=C('#ffffff', 90), width=5*S)
    d.ellipse(sc((cx-r, cy-r*0.30, cx+r, cy+r*0.30)), fill=C('#fff6e6'), outline=C('#1c0e04'), width=4*S)
    d.ellipse(sc((cx-r*0.86, cy-r*0.24, cx+r*0.86, cy+r*0.24)), fill=C(broth))
    # noodle swirls
    for k in range(5):
        a0 = rng.uniform(0, 360); rr = r * rng.uniform(0.25, 0.62)
        d.arc(sc((cx-rr, cy-rr*0.3, cx+rr, cy+rr*0.3)), a0, a0+rng.uniform(120, 260),
              fill=C('#ffd97a'), width=max(3, int(r*0.07))*S)
    if toppings:
        # narutomaki swirl
        nx, ny = cx - r*0.45, cy - r*0.05
        d.ellipse(sc((nx-r*0.17, ny-r*0.13, nx+r*0.17, ny+r*0.13)), fill=C('#fff6e6'), outline=C('#d98a9a'), width=3*S)
        d.arc(sc((nx-r*0.1, ny-r*0.08, nx+r*0.1, ny+r*0.08)), 0, 300, fill=C('#e86a8a'), width=4*S)
        # egg half
        ex, ey = cx + r*0.42, cy - r*0.02
        d.ellipse(sc((ex-r*0.2, ey-r*0.14, ex+r*0.2, ey+r*0.14)), fill=C('#fff6e6'), outline=C('#d9b45c'), width=3*S)
        d.ellipse(sc((ex-r*0.1, ey-r*0.08, ex+r*0.1, ey+r*0.08)), fill=C('#f5a623'))
        # chashu + greens
        d.ellipse(sc((cx+r*0.02, cy-r*0.2, cx+r*0.4, cy+r*0.06)), fill=C('#c97a52'), outline=C('#8a4a2a'), width=3*S)
        d.arc(sc((cx+r*0.09, cy-r*0.14, cx+r*0.33, cy)), 0, 360, fill=C('#e8b48a'), width=3*S)
        for _ in range(16):
            px, py = cx + rng.uniform(-r*0.75, r*0.75), cy + rng.uniform(-r*0.16, r*0.16)
            d.ellipse(sc((px-5, py-3.5, px+5, py+3.5)), fill=C('#5da244'), outline=C('#2f6b1e'), width=S)
    d.rounded_rectangle(sc((cx-r*0.34, cy+r*0.80, cx+r*0.34, cy+r*1.0)), 3*S, fill=C(rim), outline=C('#1c0e04'), width=3*S)

def steam(cx, cy, hgt, wdt, alpha=120, n=3):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(n):
        ox = (k - (n-1)/2) * wdt
        pts = []
        for i in range(31):
            t = i / 30
            pts.append(sc((cx + ox + math.sin(t*5.2 + k*1.7) * 26 * t, cy - t*hgt)))
        for i in range(len(pts)-1):
            wd = int((7 + 17 * (i/30)) * S)
            ld.line([pts[i], pts[i+1]], fill=(255, 246, 230, alpha), width=wd)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9*S)))

def noodles(x0, y0, x1, y1, sag=90, n=7):
    for k in range(n):
        ox = (k - (n-1)/2) * 7
        pts = []
        for i in range(25):
            t = i / 24
            x = x0 + (x1-x0)*t + ox + math.sin(t*9 + k) * 5
            y = y0 + (y1-y0)*t + math.sin(t*math.pi) * sag + math.sin(t*11+k*2)*4
            pts.append(sc((x, y)))
        d.line(pts, fill=C('#f7c948'), width=5*S)
        d.line([(p[0]-2*S, p[1]-2*S) for p in pts], fill=C('#ffe9a8', 160), width=2*S)

# ---------- the eight arms (behind body first) ----------
# 1: top-left, ladle raised over pot
tentacle(bez((420, 470), (300, 400), (238, 300), (252, 212)), 74, 34)
# 2: left, strainer of noodles lifted high
tentacle(bez((405, 545), (268, 520), (168, 452), (150, 352)), 78, 36)
# 7: right-upper, soy bottle pouring
tentacle(bez((612, 470), (726, 392), (800, 300), (788, 206)), 74, 34)
# 6: right, chopsticks lifting noodles
tentacle(bez((622, 545), (762, 522), (862, 458), (884, 362)), 78, 36)
# 5: right side up to forehead, towel (sweat wipe)
tentacle(bez((618, 600), (760, 590), (762, 430), (690, 340)), 72, 34)

# ---------- octopus body ----------
# chef coat torso
d.rounded_rectangle(sc((392, 560, 640, 830)), 70*S, fill=C('#fdf6ea'), outline=C('#7a2413'), width=6*S)
d.polygon([sc(p) for p in [(470, 575), (562, 575), (516, 700)]], fill=C('#f0714f'), outline=C('#7a2413'))
d.line(sc((516, 700, 516, 820)), fill=C('#c9b896'), width=5*S)
for by in (722, 762, 800):
    d.ellipse(sc((500, by-9, 518, by+9)), fill=C('#3d1e08'))
    d.ellipse(sc((514, by-9, 532, by+9)), fill=C('#3d1e08'))
# neckerchief
d.polygon([sc(p) for p in [(448, 566), (584, 566), (516, 648)]], fill=C('#c0392b'), outline=C('#7a1a10'))
d.ellipse(sc((496, 556, 536, 592)), fill=C('#e04a38'), outline=C('#7a1a10'), width=4*S)

# head dome with shading + spots
d.ellipse(sc((356, 238, 676, 618)), fill=C(SKIN), outline=C('#7a2413'), width=7*S)
d.ellipse(sc((392, 262, 560, 470)), fill=C(SKIN_L, 110))
d.ellipse(sc((560, 420, 672, 600)), fill=C(SKIN_D, 70))
for _ in range(46):
    a, rr = rng.uniform(0, 6.28), rng.uniform(0.55, 0.97)
    px, py = 516 + math.cos(a)*158*rr, 428 + math.sin(a)*188*rr
    if py < 560:
        s = rng.uniform(7, 17)
        d.ellipse(sc((px-s, py-s*0.7, px+s, py+s*0.7)), fill=C(SKIN_D, 75))

# headband (hachimaki) + fluttering tails
d.polygon([sc(p) for p in [(656, 330), (758, 282), (724, 352), (664, 378)]], fill=C('#fdf6ea'), outline=C('#7a2413'))
d.polygon([sc(p) for p in [(662, 376), (748, 372), (706, 430), (660, 414)]], fill=C('#f3e2bc'), outline=C('#7a2413'))
d.pieslice(sc((352, 238, 680, 560)), 180, 360, fill=C('#fdf6ea'))
d.rectangle(sc((356, 330, 676, 392)), fill=C('#fdf6ea'))
d.ellipse(sc((372, 252, 660, 372)), fill=C(SKIN))
d.rectangle(sc((356, 318, 676, 392)), fill=C('#fdf6ea'))
d.line(sc((356, 392, 676, 392)), fill=C('#7a2413'), width=6*S)
d.line(sc((356, 330, 676, 330)), fill=C('#c9b896'), width=4*S)
for fx in range(376, 670, 26):
    d.line(sc((fx, 336, fx-6, 388)), fill=C('#e3d3ae'), width=3*S)
d.ellipse(sc((476, 296, 556, 376)), fill=C('#d63a2a'), outline=C('#8a1f12'), width=5*S)
d.ellipse(sc((492, 308, 528, 340)), fill=C('#ff8a70', 160))
d.ellipse(sc((648, 336, 684, 392)), fill=C('#fdf6ea'), outline=C('#7a2413'), width=5*S)  # knot

# face: focused chef
for ex, look in [(452, -7), (580, -7)]:
    d.ellipse(sc((ex-42, 428, ex+42, 512)), fill=C('#fffdf6'), outline=C('#5a1a0c'), width=6*S)
    d.ellipse(sc((ex-21+look, 448, ex+21+look, 500)), fill=C('#2b1608'))
    d.ellipse(sc((ex-13+look, 454, ex+3+look, 472)), fill=C('#ffffff'))
    d.ellipse(sc((ex+6+look, 484, ex+16+look, 494)), fill=C('#ffffff', 200))
# determined brows angled down toward centre
d.line(sc((404, 412, 492, 440)), fill=C('#5a1a0c'), width=15*S)
d.line(sc((628, 412, 540, 440)), fill=C('#5a1a0c'), width=15*S)
# blush + freckles
for bx in (398, 634):
    d.ellipse(sc((bx-34, 512, bx+34, 548)), fill=C('#ff9a7a', 150))
for _ in range(14):
    px, py = rng.uniform(470, 562), rng.uniform(512, 540)
    d.ellipse(sc((px-3, py-3, px+3, py+3)), fill=C(SKIN_D, 160))
# small determined open mouth (calling the order!)
d.pieslice(sc((484, 528, 548, 596)), 0, 180, fill=C('#7a2413'), outline=C('#5a1a0c'), width=5*S)
d.pieslice(sc((496, 552, 536, 592)), 0, 180, fill=C('#e86a8a'))
d.rectangle(sc((484, 528, 548, 540)), fill=C(SKIN))
d.line(sc((484, 534, 548, 534)), fill=C('#5a1a0c'), width=6*S)
# sweat drops flying
for sx, sy, ss in [(330, 400, 15), (306, 452, 11), (700, 300, 12), (352, 330, 10)]:
    d.polygon([sc(p) for p in [(sx, sy-ss*1.5), (sx-ss*0.72, sy+ss*0.5), (sx+ss*0.72, sy+ss*0.5)]],
              fill=C('#9adcf5', 225), outline=C('#4a90b8'))
    d.ellipse(sc((sx-ss*0.72, sy-ss*0.1, sx+ss*0.72, sy+ss*0.95)), fill=C('#9adcf5', 225), outline=C('#4a90b8'), width=3*S)
    d.ellipse(sc((sx-ss*0.35, sy+ss*0.15, sx-ss*0.05, sy+ss*0.45)), fill=C('#ffffff', 220))

# ---------- front arms ----------
# 3: left-lower sprinkling spring onions over a bowl
tentacle(bez((408, 640), (292, 668), (226, 618), (232, 532)), 76, 36)
# 4: bottom-left serving a finished bowl across the counter
tentacle(bez((430, 716), (302, 786), (216, 778), (178, 718)), 78, 38)
# 8: bottom-right ringing the service bell / holding order ticket
tentacle(bez((604, 696), (714, 724), (808, 720), (850, 680)), 78, 38)

# ---------- props in each hand ----------
# 1 ladle with glowing broth, dripping
d.line(sc((252, 212, 196, 128)), fill=C('#8a5a2a'), width=13*S)
d.ellipse(sc((140, 78, 252, 168)), fill=C('#4a4a52'), outline=C('#1c0e04'), width=5*S)
d.ellipse(sc((152, 88, 240, 158)), fill=C('#f5a623'))
d.ellipse(sc((168, 96, 212, 126)), fill=C('#ffd97a', 200))
for dx, dy in [(176, 196), (206, 228), (162, 248)]:
    d.polygon([sc(p) for p in [(dx, dy-20), (dx-8, dy+6), (dx+8, dy+6)]], fill=C('#f5a623'))
    d.ellipse(sc((dx-8, dy-2, dx+8, dy+14)), fill=C('#f5a623'))
# 2 strainer basket of noodles
d.line(sc((150, 352, 118, 292)), fill=C('#8a5a2a'), width=12*S)
d.pieslice(sc((52, 196, 208, 330)), 0, 180, fill=C('#9aa3ad'), outline=C('#3a3f46'), width=5*S)
for gx in range(66, 200, 16):
    d.line(sc((gx, 252, gx+8, 306)), fill=C('#5c646e'), width=3*S)
d.ellipse(sc((52, 232, 208, 272)), fill=C('#f7c948'), outline=C('#3a3f46'), width=5*S)
for k in range(6):
    d.arc(sc((66+k*8, 232+k*3, 196-k*8, 268-k*2)), rng.uniform(0, 180), rng.uniform(200, 360),
          fill=C('#ffe9a8'), width=5*S)
noodles(96, 268, 96, 392, sag=6, n=5)
# 7 soy bottle pouring a thin stream
d.rounded_rectangle(sc((748, 96, 828, 216)), 18*S, fill=C('#4a2410'), outline=C('#1c0e04'), width=5*S)
d.rectangle(sc((776, 66, 800, 100)), fill=C('#2b1608'))
d.rounded_rectangle(sc((768, 52, 808, 72)), 6*S, fill=C('#c0392b'), outline=C('#7a1a10'), width=3*S)
d.rounded_rectangle(sc((760, 132, 816, 190)), 8*S, fill=C('#f3e2bc'), outline=C('#8a6a3a'), width=3*S)
d.ellipse(sc((776, 142, 800, 166)), outline=C('#b8452e'), width=4*S)
d.line(sc((768, 178, 808, 178)), fill=C('#6b4a26'), width=4*S)
d.line(sc((788, 52, 824, 648)), fill=C('#5a2c10', 130), width=4*S)
for i in range(9):
    t = i / 8; px, py = 788 + 36*t, 52 + 596*t
    d.ellipse(sc((px-5, py-7, px+5, py+7)), fill=C('#7a3a16'))
# 6 chopsticks lifting noodles from counter bowl (bowl drawn later, strands now)
d.line(sc((884, 362, 986, 268)), fill=C('#8a5a2a'), width=10*S)
d.line(sc((872, 378, 972, 306)), fill=C('#a06a30'), width=10*S)
noodles(892, 352, 838, 700, sag=-26, n=8)
# 5 towel at forehead
d.polygon([sc(p) for p in [(640, 300), (742, 282), (762, 368), (726, 402), (700, 352), (668, 398), (646, 356)]],
          fill=C('#bfe3f2'), outline=C('#5a90b0'))
for tx in range(664, 748, 21):
    d.line(sc((tx, 296, tx+8, 372)), fill=C('#8fc4de'), width=4*S)
# 3 spring-onion sprinkle: pinched greens + falling bits
for _ in range(42):
    px = 232 + rng.gauss(0, 34); py = 540 + rng.uniform(0, 150)
    d.ellipse(sc((px-7, py-4, px+7, py+4)), fill=C('#5da244'), outline=C('#2f6b1e'), width=S)
d.ellipse(sc((212, 506, 252, 536)), fill=C('#6db954'), outline=C('#2f6b1e'), width=4*S)
# 4 served bowl in hand
bowl(178, 692, 90)
# 8 order ticket in hand
d.polygon([sc(p) for p in [(822, 586), (906, 562), (918, 656), (836, 682)]], fill=C('#fff6e6'), outline=C('#8a6a3a'))
for i in range(4):
    yy = 596 + i * 20
    d.line(sc((842, yy, 894-rng.randint(0, 26), yy-6)), fill=C('#6b4a26'), width=5*S)
d.ellipse(sc((850, 656, 882, 680)), outline=C('#c0392b'), width=4*S)

# ---------- counter ----------
d.rectangle(sc((0, 812, 1024, 1024)), fill=C('#6b3d16'))
for x in range(0, 1024, 128):
    d.line(sc((x, 812, x, 1024)), fill=C('#3d1e08'), width=4*S)
for _ in range(500):
    x, y = rng.uniform(0, 1024), rng.uniform(850, 1020)
    d.line(sc((x, y, x+rng.uniform(14, 44), y)), fill=C('#a06a30', rng.randint(30, 80)), width=2*S)
d.rectangle(sc((0, 786, 1024, 848)), fill=C('#8a5426'), outline=C('#3d1e08'), width=5*S)
d.rectangle(sc((0, 786, 1024, 802)), fill=C('#c98d4a'))
for _ in range(260):
    x, y = rng.uniform(0, 1024), rng.uniform(806, 842)
    d.line(sc((x, y, x+rng.uniform(18, 60), y)), fill=C('#5a3312', rng.randint(40, 100)), width=2*S)
# hanging order tickets under counter lip
for tx in (120, 300, 700, 868):
    d.polygon([sc(p) for p in [(tx, 848), (tx+64, 848), (tx+60, 930), (tx+4, 930)]], fill=C('#f3e2bc'), outline=C('#8a6a3a'))
    for i in range(3):
        d.line(sc((tx+12, 868+i*20, tx+50-rng.randint(0, 18), 868+i*20)), fill=C('#6b4a26'), width=4*S)

# big bubbling pot centre-left on the counter
d.rounded_rectangle(sc((286, 676, 540, 812)), 26*S, fill=C('#3f454e'), outline=C('#14181e'), width=6*S)
d.rounded_rectangle(sc((286, 676, 340, 812)), 26*S, fill=C('#6b7480', 160))
d.ellipse(sc((272, 644, 554, 712)), fill=C('#59626e'), outline=C('#14181e'), width=6*S)
d.ellipse(sc((292, 652, 534, 704)), fill=C('#e8933a'))
d.ellipse(sc((330, 658, 470, 692)), fill=C('#ffb84d', 190))
for _ in range(30):  # bubbles
    px, py = rng.uniform(310, 516), rng.uniform(660, 696)
    r = rng.uniform(4, 13)
    d.ellipse(sc((px-r, py-r*0.6, px+r, py+r*0.6)), fill=C('#ffd97a', 200), outline=C('#c96a1e'), width=2*S)
for hx in (262, 548):  # handles
    d.arc(sc((hx-8, 690, hx+44, 752)), 90, 270, fill=C('#14181e'), width=11*S)
# ladle resting / stirring stick in pot + flame glow under pot
d.line(sc((470, 672, 600, 638)), fill=C('#8a5a2a'), width=13*S)
d.ellipse(sc((588, 618, 634, 656)), fill=C('#59626e'), outline=C('#14181e'), width=4*S)
for fx in range(316, 520, 34):
    d.polygon([sc(p) for p in [(fx, 812), (fx+15, 812), (fx+7, 778+rng.randint(0, 10))]], fill=C('#ff8a3d', 210))
    d.polygon([sc(p) for p in [(fx+4, 812), (fx+11, 812), (fx+7, 792)]], fill=C('#ffd27a', 230))

# bowls on counter: right bowl (chopstick target), centre small bowl, egg plate
bowl(838, 742, 96)
bowl(618, 776, 66, broth='#d97a2e', rim='#a63d50')
d.ellipse(sc((556, 806, 680, 842)), fill=C('#31556e'), outline=C('#1c0e04'), width=4*S)
for ex in (588, 622, 652):
    d.ellipse(sc((ex-17, 796, ex+17, 828)), fill=C('#fff6e6'), outline=C('#d9b45c'), width=3*S)
    d.ellipse(sc((ex-8, 804, ex+8, 820)), fill=C('#f5a623'))
# service bell
d.pieslice(sc((690, 742, 762, 812)), 180, 360, fill=C('#e8b84d'), outline=C('#8a6a16'), width=4*S)
d.ellipse(sc((716, 736, 736, 758)), fill=C('#f7d774'), outline=C('#8a6a16'), width=3*S)
d.rounded_rectangle(sc((682, 798, 770, 814)), 6*S, fill=C('#8a6a16'))
# chopstick rest + condiment bottles
for bx, col in [(96, '#c0392b'), (140, '#e8a33d')]:
    d.rounded_rectangle(sc((bx, 716, bx+34, 792)), 9*S, fill=C(col), outline=C('#33190a'), width=4*S)
    d.polygon([sc(p) for p in [(bx+8, 716), (bx+26, 716), (bx+17, 690)]], fill=C('#33190a'))
    d.rounded_rectangle(sc((bx+5, 742, bx+29, 772)), 5*S, fill=C('#fff6e6'))

# ---------- customers (backs of heads, bottom corners) ----------
def customer(cx, cy, r, hair, skin, ear=None):
    d.ellipse(sc((cx-r, cy-r, cx+r, cy+r*1.08)), fill=C(skin), outline=C('#33190a'), width=5*S)
    d.chord(sc((cx-r, cy-r, cx+r, cy+r*0.9)), 180, 360, fill=C(hair))
    d.rectangle(sc((cx-r, cy-r*0.28, cx+r, cy+r*0.12)), fill=C(hair))
    for i in range(7):  # hair shine strokes
        x0 = cx - r*0.75 + i * r / 4
        d.line(sc((x0, cy-r*0.78, x0+r*0.14, cy-r*0.3)), fill=C('#ffffff', 40), width=4*S)
    if ear == 'cat':
        for ex, sgn in [(cx-r*0.72, -1), (cx+r*0.72, 1)]:
            d.polygon([sc(p) for p in [(ex-r*0.3, cy-r*0.62), (ex+sgn*r*0.12, cy-r*1.32), (ex+r*0.34, cy-r*0.5)]],
                      fill=C(hair), outline=C('#33190a'))
            d.polygon([sc(p) for p in [(ex-r*0.12, cy-r*0.66), (ex+sgn*r*0.1, cy-r*1.08), (ex+r*0.18, cy-r*0.58)]],
                      fill=C('#f2a7b8'))
    elif ear == 'bun':
        d.ellipse(sc((cx-r*0.34, cy-r*1.42, cx+r*0.34, cy-r*0.82)), fill=C(hair), outline=C('#33190a'), width=4*S)
        d.ellipse(sc((cx-9, cy-r*1.18, cx+9, cy-r*1.0)), fill=C('#e86a8a'))
customer(108, 938, 92, '#3a2a4a', '#f2c49b', ear='cat')
customer(922, 938, 88, '#40222e', '#e8b48a', ear='bun')
# shoulders / clothes
d.pieslice(sc((-30, 990, 246, 1130)), 180, 360, fill=C('#31556e'), outline=C('#16293a'), width=5*S)
d.pieslice(sc((788, 994, 1054, 1130)), 180, 360, fill=C('#a63d50'), outline=C('#5c1e2c'), width=5*S)
# little hearts of delight
def heart(cx, cy, s, col):
    d.ellipse(sc((cx-s, cy-s*0.7, cx, cy+s*0.35)), fill=C(col))
    d.ellipse(sc((cx, cy-s*0.7, cx+s, cy+s*0.35)), fill=C(col))
    d.polygon([sc(p) for p in [(cx-s*0.92, cy), (cx+s*0.92, cy), (cx, cy+s*1.25)]], fill=C(col))
heart(214, 856, 17, '#e86a8a'); heart(812, 852, 15, '#e86a8a'); heart(262, 812, 11, '#f2a7b8')

# ---------- steam, sparkles, motion ----------
steam(413, 648, 185, 58, alpha=120, n=3)
steam(178, 626, 170, 38, alpha=110, n=2)
steam(838, 672, 220, 46, alpha=120, n=3)
steam(618, 716, 150, 34, alpha=105, n=2)
steam(130, 220, 130, 30, alpha=70, n=2)
d = ImageDraw.Draw(img, 'RGBA')
for _ in range(70):  # sparkles
    px, py = rng.uniform(20, 1004), rng.uniform(160, 820)
    s = rng.uniform(4, 11)
    d.polygon([sc(p) for p in [(px, py-s), (px+s*0.28, py-s*0.28), (px+s, py), (px+s*0.28, py+s*0.28),
                               (px, py+s), (px-s*0.28, py+s*0.28), (px-s, py), (px-s*0.28, py-s*0.28)]],
              fill=C('#ffe9a8', rng.randint(90, 210)))
for (ax, ay, bx, by) in [(196, 300, 160, 340), (828, 320, 864, 360), (250, 470, 212, 496), (782, 480, 820, 504)]:
    d.arc(sc((ax-40, ay-40, bx+40, by+40)), 300, 60, fill=C('#ffffff', 120), width=6*S)  # motion swoosh

# sign board bottom centre
d.rounded_rectangle(sc((392, 920, 640, 996)), 14*S, fill=C('#274b63'), outline=C('#f3e2bc'), width=5*S)
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 44 * S)
except Exception:
    font = ImageFont.load_default(size=44 * S)
d.text(sc((516, 958)), 'RAMEN 8', font=font, fill=C('#ffd97a'), anchor='mm')
for sx in (420, 612):
    d.ellipse(sc((sx-8, 950, sx+8, 966)), fill=C('#e86a8a'))

# ---------- finish: grain + vignette, downscale ----------
grain = Image.effect_noise((W, H), 13).convert('L')
img = Image.composite(Image.new('RGBA', (W, H), (255, 240, 220, 255)), img,
                      grain.point(lambda v: int(abs(v - 128) * 0.042)))
vig = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(vig)
vd.ellipse(sc((-260, -260, 1284, 1284)), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(150 * S))
img = Image.composite(img, Image.new('RGBA', (W, H), (24, 10, 4, 255)), vig)
out = img.convert('RGB').resize((1024, 1024), Image.LANCZOS)
os.makedirs('/output', exist_ok=True)
out.save('/output/entry.png', optimize=True)
print('wrote /output/entry.png', out.size)
