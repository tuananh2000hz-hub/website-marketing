#!/usr/bin/env python3
"""Tho cam pattern v2 - stripes redrawn from the close-up photo (IMG_3999).
Pure vector: SVG + PDF. 1 unit = 1 mm."""
import sys
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

OUT = sys.argv[1]

# colours sampled by eye from the close-up
RED = "#A22B3B"     # red field
MAR = "#78182F"     # maroon / dark red
BLK = "#2A1A20"     # black-brown
GRN = "#47A33A"     # bright green
YEL = "#F2C21A"     # yellow thread
BLU = "#2B3797"     # navy blue
WHT = "#EDE8EA"     # off white
ORG = "#E8902A"
PNK = "#F4DCE3"
DRED = "#8A1F3A"

H = 240.0
CELL = 30.0
shapes = []


def rect(x, y, w, h, fill):
    shapes.append(("rect", x, y, w, h, fill))


def poly(pts, fill=None, stroke=None, sw=0):
    shapes.append(("poly", pts, fill, stroke, sw))


def diamond(cx, cy, hw, hh, fill=None, stroke=None, sw=0):
    poly([(cx, cy - hh), (cx + hw, cy), (cx, cy + hh), (cx - hw, cy)], fill, stroke, sw)


def dashes(x, w, color, length=2.6, gap=1.0, offset=0.0):
    y = offset
    while y < H:
        rect(x, y, w, min(length, H - y), color)
        y += length + gap


# ---------------- diamond bands (unchanged) ----------------
def dotted_edge(x, w, base, dot, step=3.0):
    rect(x, 0, w, H, base)
    for i in range(int(H / step)):
        rect(x + w / 2 - 0.6, i * step + step / 2 - 0.6, 1.2, 1.2, dot)


def yellow_band(x0):
    w = 40.0
    rect(x0, 0, w, H, "#F1B71C")
    dotted_edge(x0, 4, WHT, "#3D1C26")
    dotted_edge(x0 + w - 4, 4, WHT, "#3D1C26")
    ix, iw = x0 + 4, w - 8
    cx = ix + iw / 2
    for i in range(int(H / CELL)):
        cy = i * CELL + CELL / 2
        diamond(cx, cy, iw / 2 - 0.6, CELL / 2 - 0.6, None, "#3D1C26", 2.0)
        diamond(cx, cy, iw / 2 - 6, CELL / 2 - 6, "#3D1C26")
        diamond(cx, cy, 2.2, 2.2, "#F1B71C")
        for sx in (ix, ix + iw):
            diamond(sx, i * CELL, 3, 3, "#3D1C26")
    return w


def white_band(x0):
    w = 30.0
    rect(x0, 0, w, H, "#F8F4F4")
    rect(x0 + 1.5, 0, 1.3, H, DRED)
    rect(x0 + w - 2.8, 0, 1.3, H, DRED)
    ix, iw = x0 + 4, w - 8
    cx = ix + iw / 2
    for i in range(int(H / CELL)):
        cy = i * CELL + CELL / 2
        diamond(cx, cy, iw / 2, CELL / 2 - 0.8, None, DRED, 1.6)
        diamond(cx, cy, iw / 2 - 4.5, CELL / 2 - 6, DRED)
        diamond(cx, cy, 1.8, 1.8, "#F8F4F4")
        for sx in (ix, ix + iw):
            diamond(sx, i * CELL, 2.2, 2.2, DRED)
    return w


# ---------------- stripe types ----------------
def solid(x, w, c):
    rect(x, 0, w, H, c)


def stitch(x, w):
    """maroon strip with two columns of yellow dashes (the yellow 'sewn' line)"""
    rect(x, 0, w, H, MAR)
    cw = w * 0.22
    dashes(x + w * 0.2, cw, YEL, 3.2, 1.3, 0)
    dashes(x + w * 0.58, cw, YEL, 3.2, 1.3, 2.2)


def yellow_lines(x, w):
    """block of 5 thin yellow dashed lines separated by maroon"""
    rect(x, 0, w, H, MAR)
    n = 5
    lw = w / (n * 2 + 1)
    for i in range(n):
        dashes(x + lw * (1 + 2 * i), lw * 1.15, YEL, 3.4, 0.9, (i % 2) * 1.8)


def white_dots(x, w):
    rect(x, 0, w, H, MAR)
    cw = w * 0.2
    dashes(x + w * 0.15, cw, WHT, 2.4, 1.0, 0)
    dashes(x + w * 0.65, cw, WHT, 2.4, 1.0, 1.6)


# left of each red field: (type, width, colour)  -- far from red -> near red
GROUP_L = [
    ("s", 8, BLK), ("s", 7, GRN), ("stitch", 4, None), ("s", 8, GRN),
    ("s", 1, BLU), ("s", 10, BLK), ("s", 6, WHT), ("s", 8, MAR),
    ("s", 1.2, BLU), ("dots", 4, None),
]
# right of each red field: near red -> far
GROUP_R = [
    ("s", 1.2, BLU), ("s", 1.5, MAR), ("lines", 5.5, None), ("s", 1.2, GRN),
    ("s", 6, BLU), ("s", 6, MAR),
]


def draw_group(x0, group, scale=1.0):
    x = x0
    for kind, w, col in group:
        w *= scale
        if kind == "s":
            solid(x, w, col)
        elif kind == "stitch":
            stitch(x, w)
        elif kind == "lines":
            yellow_lines(x, w)
        elif kind == "dots":
            white_dots(x, w)
        x += w
    return x - x0


def red_field(x0, w):
    rect(x0, 0, w, H, RED)
    return w


x = 0.0
x += yellow_band(x)
for band in ("white", "yellow_end"):
    x += draw_group(x, GROUP_L, 1.45)
    x += red_field(x, 52)
    x += draw_group(x, GROUP_R, 1.8)
    if band == "white":
        x += white_band(x)
W = x
print("tile size", W, "x", H)


# ---------------- SVG ----------------
def f(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(W)}mm" height="{f(H)}mm" viewBox="0 0 {f(W)} {f(H)}">',
       f'<title>Tho cam pattern v2 - 1 seamless horizontal repeat ({f(W)} x {f(H)} mm)</title>',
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

# ---------------- PDF ----------------
MM = 72 / 25.4
c = canvas.Canvas(OUT + "/tho-cam-pattern.pdf", pagesize=(W * MM, H * MM))
c.setTitle("Tho cam pattern v2")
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
