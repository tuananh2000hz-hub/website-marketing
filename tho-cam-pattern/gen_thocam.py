#!/usr/bin/env python3
"""Redraws the red/yellow/white woven (tho cam) pattern as pure vector: SVG + PDF.
1 unit = 1 mm. One seamless horizontal repeat = 418 x 240 mm."""
import sys
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

OUT = sys.argv[1]

RED = "#9B1B30"
YEL = "#F1B71C"
ORG = "#E8902A"
GRN = "#5BA43A"
BLU = "#3F4FA0"
PUR = "#7A2A55"
DRK = "#3D1C26"
PNK = "#F4DCE3"
WHT = "#F8F4F4"
DRED = "#8A1F3A"

H = 240.0
CELL = 30.0
shapes = []  # (kind, ...)


def rect(x, y, w, h, fill):
    shapes.append(("rect", x, y, w, h, fill))


def poly(pts, fill=None, stroke=None, sw=0):
    shapes.append(("poly", pts, fill, stroke, sw))


def diamond(cx, cy, hw, hh, fill=None, stroke=None, sw=0):
    poly([(cx, cy - hh), (cx + hw, cy), (cx, cy + hh), (cx - hw, cy)], fill, stroke, sw)


def dotted_edge(x, w, base, dot, step=3.0):
    rect(x, 0, w, H, base)
    n = int(H / step)
    for i in range(n):
        rect(x + w / 2 - 0.6, i * step + step / 2 - 0.6, 1.2, 1.2, dot)


def yellow_band(x0):
    w = 40.0
    rect(x0, 0, w, H, YEL)
    dotted_edge(x0, 4, WHT, DRK)
    dotted_edge(x0 + w - 4, 4, WHT, DRK)
    inner_x, inner_w = x0 + 4, w - 8
    cx = inner_x + inner_w / 2
    for i in range(int(H / CELL)):
        cy = i * CELL + CELL / 2
        diamond(cx, cy, inner_w / 2 - 0.6, CELL / 2 - 0.6, None, DRK, 2.0)
        diamond(cx, cy, inner_w / 2 - 6, CELL / 2 - 6, DRK)
        diamond(cx, cy, 2.2, 2.2, YEL)
        # little corner triangles to interlock cells
        for sx in (inner_x, inner_x + inner_w):
            diamond(sx, i * CELL, 3, 3, DRK)
    return w


def white_band(x0):
    w = 30.0
    rect(x0, 0, w, H, WHT)
    rect(x0 + 1.5, 0, 1.3, H, DRED)
    rect(x0 + w - 2.8, 0, 1.3, H, DRED)
    inner_x, inner_w = x0 + 4, w - 8
    cx = inner_x + inner_w / 2
    for i in range(int(H / CELL)):
        cy = i * CELL + CELL / 2
        diamond(cx, cy, inner_w / 2, CELL / 2 - 0.8, None, DRED, 1.6)
        diamond(cx, cy, inner_w / 2 - 4.5, CELL / 2 - 6, DRED)
        diamond(cx, cy, 1.8, 1.8, WHT)
        for sx in (inner_x, inner_x + inner_w):
            diamond(sx, i * CELL, 2.2, 2.2, DRED)
    return w


# stripe group (from band outward); (colour, relative width, dotted?)
GROUP = [
    (PNK, 2.5, False), (DRK, 1.2, False), (PNK, 3, False), (GRN, 6, False),
    (YEL, 1.6, True), (PNK, 2, False), (BLU, 4, False), (PNK, 2.5, False),
    (GRN, 3, False), (DRK, 2, False), (ORG, 1.6, True), (PNK, 2, False),
    (PUR, 3, False), (PNK, 1.5, False),
]


def stripes(x0, width, reverse=False):
    items = GROUP[::-1] if reverse else GROUP
    total = sum(w for _, w, _ in items)
    k = width / total
    x = x0
    for col, w, dot in items:
        ww = w * k
        rect(x, 0, ww, H, col)
        if dot:
            step = 3.0
            for i in range(int(H / step)):
                rect(x + ww / 2 - 0.55, i * step + step / 2 - 0.55, 1.1, 1.1, DRK)
        x += ww
    return width


def red_field(x0, w):
    rect(x0, 0, w, H, RED)
    return w


x = 0.0
SW, RW = 52.0, 70.0
x += yellow_band(x)
x += stripes(x, SW)
x += red_field(x, RW)
x += stripes(x, SW, True)
x += white_band(x)
x += stripes(x, SW)
x += red_field(x, RW)
x += stripes(x, SW, True)
W = x
print("tile size", W, "x", H)

# ---------- SVG ----------
def f(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(W)}mm" height="{f(H)}mm" viewBox="0 0 {f(W)} {f(H)}">',
       '<title>Tho cam pattern - 1 seamless horizontal repeat (418 x 240 mm)</title>',
       f'<defs><clipPath id="c"><rect width="{f(W)}" height="{f(H)}"/></clipPath></defs><g clip-path="url(#c)">']
for s in shapes:
    if s[0] == "rect":
        _, x_, y_, w_, h_, fill = s
        svg.append(f'<rect x="{f(x_)}" y="{f(y_)}" width="{f(w_)}" height="{f(h_)}" fill="{fill}"/>')
    else:
        _, pts, fill, stroke, sw = s
        p = " ".join(f"{f(a)},{f(b)}" for a, b in pts)
        a = f'fill="{fill}"' if fill else 'fill="none"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{f(sw)}" stroke-linejoin="miter"'
        svg.append(f'<polygon points="{p}" {a}/>')
svg.append("</g></svg>")
open(OUT + "/tho-cam-pattern.svg", "w").write("\n".join(svg))

# ---------- PDF ----------
MM = 72 / 25.4
c = canvas.Canvas(OUT + "/tho-cam-pattern.pdf", pagesize=(W * MM, H * MM))
c.setTitle("Tho cam pattern")
c.saveState()
p = c.beginPath(); p.rect(0, 0, W * MM, H * MM); c.clipPath(p, stroke=0, fill=0)
for s in shapes:
    if s[0] == "rect":
        _, x_, y_, w_, h_, fill = s
        c.setFillColor(HexColor(fill))
        c.rect(x_ * MM, (H - y_ - h_) * MM, w_ * MM, h_ * MM, stroke=0, fill=1)
    else:
        _, pts, fill, stroke, sw = s
        pp = c.beginPath()
        for i, (a, b) in enumerate(pts):
            (pp.moveTo if i == 0 else pp.lineTo)(a * MM, (H - b) * MM)
        pp.close()
        if fill: c.setFillColor(HexColor(fill))
        if stroke:
            c.setStrokeColor(HexColor(stroke)); c.setLineWidth(sw * MM); c.setLineJoin(0)
        c.drawPath(pp, stroke=1 if stroke else 0, fill=1 if fill else 0)
c.restoreState()
c.showPage(); c.save()
