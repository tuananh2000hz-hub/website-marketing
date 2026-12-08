#!/usr/bin/env python3
"""Tho cam pattern v3 - woven look: stair-stepped (pixel) diamonds, serrated stripe edges,
weave texture layer. Pure vector SVG + PDF (1 unit = 1 mm).
Layout: Yellow band | red | stitch | red | White band | red | stitch | red  (seamless repeat)."""
import sys, hashlib
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

OUT = sys.argv[1]

RED = "#871320"; ORG = "#E08C1C"; NAVY = "#3E3B80"; PINK = "#F7DDD6"
MAROON = "#5A1222"; GREEN = "#5E8F3A"; YEL = "#F6C417"; CREAM = "#F4E2DA"
INK = "#6A1322"; INK2 = "#B01F2D"; CRIM = "#8A1424"; YDOT = "#F6C417"

P = 14            # diamond period (rows, 1 mm each)
H = P * 20        # 280 mm  -> 20 diamond repeats, seamless vertically
STEP = 1.0        # 1 mm grid cell

layers = {"stripes": [], "motifs": [], "texture": []}


def rect(layer, x, y, w, h, fill, alpha=1.0):
    layers[layer].append(("rect", x, y, w, h, fill, alpha))


def poly(layer, pts, fill):
    layers[layer].append(("poly", pts, fill, 1.0))


# -------- deterministic jitter (periodic in y) for serrated woven edges --------
def jit(key, row, amp):
    h = int(hashlib.md5(f"{key}:{row % H}".encode()).hexdigest()[:6], 16) % 10
    if h < 6: return 0.0
    return -amp if h < 8 else amp


def stripe(x0, x1, color, amp=0.22):
    k0, k1 = f"{x0:.2f}", f"{x1:.2f}"
    a = amp if x1 - x0 > 1.6 else amp * 0.4
    left, right = [], []
    for r in range(H):
        xl, xr = x0 + jit(k0, r, a), x1 + jit(k1, r, a)
        left += [(xl, r), (xl, r + 1)]
        right += [(xr, r), (xr, r + 1)]
    poly("stripes", left + right[::-1], color)


def dots_col(layer, x, w, color, size=0.8, pitch=1.6, y0=0.4):
    y = y0
    while y < H:
        rect(layer, x, y, size, size, color); y += pitch


# -------- stair-stepped diamond motif --------
def motif_grid(cols, bg, ink, ink2):
    g = [[None] * cols for _ in range(P)]
    for r in range(P):
        for c in range(cols):
            dx, dy = c + 0.5 - cols / 2, r + 0.5 - P / 2
            d = abs(dx) / (cols / 2) + abs(dy) / (P / 2)
            col = None
            if 0.80 <= d < 1.06: col = ink
            elif 0.56 <= d < 0.68: col = ink2
            elif d < 0.42: col = ink2 if d >= 0.16 else bg
            if col is None:
                e = min(abs(c + 0.5), abs(cols - (c + 0.5))) / 3.4 + min(r + 0.5, P - (r + 0.5)) / (P * 0.24)
                if e <= 1.0: col = ink if e > 0.38 else bg
            g[r][c] = col or bg
    return g


def draw_motif(x0, cols, bg, ink, ink2):
    g = motif_grid(cols, bg, ink, ink2)
    for rep in range(H // P):
        for r in range(P):
            c = 0
            while c < cols:
                col = g[r][c]; c2 = c
                while c2 < cols and g[r][c2] == col: c2 += 1
                if col != bg:
                    rect("motifs", x0 + c * STEP, rep * P + r, (c2 - c) * STEP, STEP, col)
                c = c2


def band(x0, w, bg, ink, ink2, edge_dark):
    edge = 2.0
    rect("stripes", x0, 0, w, H, bg)
    for ex in (x0, x0 + w - edge):
        rect("stripes", ex, 0, edge, H, edge_dark)
        dots_col("motifs", ex + 0.6, edge, CREAM, 0.8, 1.6, 0.4)
    draw_motif(x0 + edge, int(w - 2 * edge), bg, ink, ink2)
    return w


def stitch_center(x0, w):
    rect("stripes", x0, 0, w, H, MAROON)
    dots_col("motifs", x0 + 0.5, w, YDOT, 0.9, 1.8, 0.2)
    dots_col("motifs", x0 + w - 1.4, w, YDOT, 0.9, 1.8, 1.1)
    return w


# -------- layout --------
LEFT = [("s", 4.0, ORG), ("gap", 1.8, None), ("s", 3.6, NAVY), ("gap", 2.4, None),
        ("s", 4.6, PINK), ("gap", 0.6, None), ("s", 3.8, MAROON), ("s", 4.4, GREEN)]
RIGHT = LEFT[::-1]
RED_W = 34.0

rect("stripes", 0, 0, 10000, H, RED)  # placeholder, fixed width set after layout
base_idx = 0


def group(x, items):
    for kind, w, col in items:
        if kind == "s":
            stripe(x, x + w, col)
        x += w
    return x


x = RED_W / 2
for center in ("Y", "S", "W", "S"):
    x = group(x, LEFT)
    if center == "Y":
        x += band(x, 23, YEL, INK, INK2, MAROON)
    elif center == "W":
        x += band(x, 22, CREAM, CRIM, CRIM, MAROON)
    else:
        x += stitch_center(x, 3.6)
    x = group(x, RIGHT)
    x += RED_W if center != "S" or True else 0
x -= RED_W / 2          # last red field is only half (other half is the first)
W = x
layers["stripes"][0] = ("rect", 0, 0, W, H, RED, 1.0)
print("tile", round(W, 1), "x", H, "mm")

# -------- weave texture --------
t = 0.0
while t < W:
    rect("texture", t, 0, 0.1, H, "#FFFFFF", 0.055); t += 0.5
t = 0.0
while t < H:
    rect("texture", 0, t, W, 0.1, "#000000", 0.075); t += 0.5


def f(v): return f"{v:.3f}".rstrip("0").rstrip(".")


# -------- SVG --------
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(W)}mm" height="{f(H)}mm" viewBox="0 0 {f(W)} {f(H)}">',
       f'<title>Tho cam pattern v3 - seamless horizontal repeat {f(W)} x {f(H)} mm</title>',
       f'<defs><clipPath id="c"><rect width="{f(W)}" height="{f(H)}"/></clipPath></defs><g clip-path="url(#c)">']
for name in ("stripes", "motifs", "texture"):
    svg.append(f'<g id="{name}">')
    for s in layers[name]:
        if s[0] == "rect":
            _, x_, y_, w_, h_, fill, a = s
            op = f' fill-opacity="{a}"' if a < 1 else ""
            svg.append(f'<rect x="{f(x_)}" y="{f(y_)}" width="{f(w_)}" height="{f(h_)}" fill="{fill}"{op}/>')
        else:
            _, pts, fill, a = s
            svg.append('<polygon points="' + " ".join(f"{f(a_)},{f(b)}" for a_, b in pts) + f'" fill="{fill}"/>')
    svg.append("</g>")
svg.append("</g></svg>")
open(OUT + "/tho-cam-v3.svg", "w").write("\n".join(svg))

# -------- PDF --------
MM = 72 / 25.4
c = canvas.Canvas(OUT + "/tho-cam-v3.pdf", pagesize=(W * MM, H * MM))
c.setTitle("Tho cam pattern v3")
c.saveState()
cp = c.beginPath(); cp.rect(0, 0, W * MM, H * MM); c.clipPath(cp, stroke=0, fill=0)
for name in ("stripes", "motifs", "texture"):
    for s in layers[name]:
        if s[0] == "rect":
            _, x_, y_, w_, h_, fill, a = s
            c.setFillColor(HexColor(fill)); c.setFillAlpha(a)
            c.rect(x_ * MM, (H - y_ - h_) * MM, w_ * MM, h_ * MM, stroke=0, fill=1)
        else:
            _, pts, fill, a = s
            pp = c.beginPath()
            for i, (a_, b) in enumerate(pts):
                (pp.moveTo if i == 0 else pp.lineTo)(a_ * MM, (H - b) * MM)
            pp.close()
            c.setFillColor(HexColor(fill)); c.setFillAlpha(1)
            c.drawPath(pp, stroke=0, fill=1)
c.restoreState(); c.showPage(); c.save()
