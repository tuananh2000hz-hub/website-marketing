#!/usr/bin/env python3
"""Tho cam pattern v4 - true woven logic.
 * warp stripes are perfectly straight; every width is a multiple of one thread (0.5 mm)
 * motifs are stair-stepped because they are built from whole thread cells (1 mm = 2 threads)
 * plain-weave texture (over/under checker) as an SVG <pattern> layer
Layout: Yellow band | red | stitch | red | White band | red | stitch | red  (seamless repeat)
1 unit = 1 mm."""
import sys
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

OUT = sys.argv[1]

RED = "#871320"; ORG = "#E08C1C"; NAVY = "#3E3B80"; PINK = "#F7DDD6"
MAROON = "#5A1222"; GREEN = "#5E8F3A"; YEL = "#F6C417"; CREAM = "#F4E2DA"
INK = "#6A1322"; INK2 = "#B01F2D"; CRIM = "#8A1424"

P = 10                # vertical period of the diamond lattice (rows)
H = P * 28            # 280 mm, seamless vertically
THREAD = 0.5

layers = {"stripes": [], "motifs": [], "texture": []}


def rect(layer, x, y, w, h, fill, alpha=1.0):
    layers[layer].append((x, y, w, h, fill, alpha))


def dots_col(x, size, pitch, y0):
    y = y0
    while y < H:
        rect("motifs", x, y, size, size, CREAM); y += pitch


# ---------- diamond lattice built from whole cells ----------
RX, RY = 10, 5        # diamond half-width / half-height in cells (wide nested diamonds)
CENTERS = [(RX * i, RY * j) for i in range(-2, 4) for j in range(-2, 2 * (H // P) + 4) if (i + j) % 2 == 0]


def cell_color(c, r, bg, ink, ink2):
    x, y = c + 0.5, r + 0.5
    d = min(abs(x - cx) / RX + abs(y - cy) / RY for cx, cy in CENTERS if abs(x - cx) < 12 and abs(y - cy) < 7)
    if d <= 0.20: return bg
    if d <= 0.46: return ink2
    if d <= 0.70: return bg
    if d <= 0.84: return ink2
    return ink


def draw_motif(x0, cols, bg, ink, ink2):
    grid = [[cell_color(c, r, bg, ink, ink2) for c in range(cols)] for r in range(P)]
    for rep in range(H // P):
        for r in range(P):
            c = 0
            while c < cols:
                col = grid[r][c]; c2 = c
                while c2 < cols and grid[r][c2] == col: c2 += 1
                if col != bg:
                    rect("motifs", x0 + c, rep * P + r, c2 - c, 1, col)
                c = c2


def band(x0, w, bg, ink, ink2):
    edge = 2.0
    rect("stripes", x0, 0, w, H, bg)
    for ex in (x0, x0 + w - edge):
        rect("stripes", ex, 0, edge, H, MAROON)
        dots_col(ex + 0.5, 1.0, 2.0, 0.5)
    draw_motif(x0 + edge, int(w - 2 * edge), bg, ink, ink2)
    return w


def stitch_center(x0, w):
    rect("stripes", x0, 0, w, H, MAROON)
    for dx, off in ((0.5, 0.0), (w - 1.5, 1.0)):
        y = off
        while y < H:
            rect("motifs", x0 + dx, y, 1.0, 1.5, YEL); y += 3.0
    return w


# stripes outside -> centre; all widths multiples of 0.5 mm
LEFT = [("s", 4.0, ORG), ("gap", 2.0, None), ("s", 3.5, NAVY), ("gap", 2.5, None),
        ("s", 4.5, PINK), ("gap", 0.5, None), ("s", 4.0, MAROON), ("s", 4.5, GREEN)]
RIGHT = LEFT[::-1]
RED_W = 34.0

rect("stripes", 0, 0, 1, H, RED)  # placeholder, widened below


def group(x, items):
    for kind, w, col in items:
        if kind == "s":
            rect("stripes", x, 0, w, H, col)
        x += w
    return x


x = RED_W / 2
for center in ("Y", "S", "W", "S"):
    x = group(x, LEFT)
    if center == "Y":
        x += band(x, 24, YEL, INK, INK2)
    elif center == "W":
        x += band(x, 24, CREAM, CRIM, CRIM)
    else:
        x += stitch_center(x, 4.0)
    x = group(x, RIGHT)
    x += RED_W
x -= RED_W / 2
W = x
layers["stripes"][0] = (0, 0, W, H, RED, 1.0)
print("tile", W, "x", H, "mm")


def f(v): return f"{v:.3f}".rstrip("0").rstrip(".")


# ---------- SVG (weave texture = <pattern>) ----------
t = THREAD
weave = (f'<pattern id="weave" width="{f(2*t)}" height="{f(2*t)}" patternUnits="userSpaceOnUse">'
         # warp thread on top: light vertical bar
         f'<rect x="{f(.12*t)}" y="0" width="{f(.76*t)}" height="{f(t)}" fill="#fff" fill-opacity="0.13"/>'
         f'<rect x="{f(t+.12*t)}" y="{f(t)}" width="{f(.76*t)}" height="{f(t)}" fill="#fff" fill-opacity="0.13"/>'
         # weft thread on top: darker horizontal bar
         f'<rect x="{f(t)}" y="{f(.12*t)}" width="{f(t)}" height="{f(.76*t)}" fill="#000" fill-opacity="0.15"/>'
         f'<rect x="0" y="{f(t+.12*t)}" width="{f(t)}" height="{f(.76*t)}" fill="#000" fill-opacity="0.15"/>'
         '</pattern>')
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(W)}mm" height="{f(H)}mm" viewBox="0 0 {f(W)} {f(H)}">',
       f'<title>Tho cam pattern v4 - seamless horizontal repeat {f(W)} x {f(H)} mm</title>',
       f'<defs>{weave}<clipPath id="c"><rect width="{f(W)}" height="{f(H)}"/></clipPath></defs><g clip-path="url(#c)">']
for name in ("stripes", "motifs"):
    svg.append(f'<g id="{name}">')
    for (x_, y_, w_, h_, fill, a) in layers[name]:
        svg.append(f'<rect x="{f(x_)}" y="{f(y_)}" width="{f(w_)}" height="{f(h_)}" fill="{fill}"/>')
    svg.append("</g>")
svg.append(f'<g id="texture"><rect width="{f(W)}" height="{f(H)}" fill="url(#weave)"/></g>')
svg.append("</g></svg>")
open(OUT + "/tho-cam-v4.svg", "w").write("\n".join(svg))

# ---------- PDF (texture drawn as fine thread lines; the PNG carries the full weave) ----------
MM = 72 / 25.4
c = canvas.Canvas(OUT + "/tho-cam-v4.pdf", pagesize=(W * MM, H * MM))
c.setTitle("Tho cam pattern v4")
c.saveState()
cp = c.beginPath(); cp.rect(0, 0, W * MM, H * MM); c.clipPath(cp, stroke=0, fill=0)
for name in ("stripes", "motifs"):
    for (x_, y_, w_, h_, fill, a) in layers[name]:
        c.setFillColor(HexColor(fill)); c.setFillAlpha(1)
        c.rect(x_ * MM, (H - y_ - h_) * MM, w_ * MM, h_ * MM, stroke=0, fill=1)
tx = 0.0
c.setFillColor(HexColor("#FFFFFF")); c.setFillAlpha(0.06)
while tx < W:
    c.rect(tx * MM, 0, 0.12 * MM, H * MM, stroke=0, fill=1); tx += THREAD
ty = 0.0
c.setFillColor(HexColor("#000000")); c.setFillAlpha(0.08)
while ty < H:
    c.rect(0, ty * MM, W * MM, 0.12 * MM, stroke=0, fill=1); ty += THREAD
c.restoreState(); c.showPage(); c.save()
