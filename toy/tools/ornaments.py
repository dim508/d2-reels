#!/usr/bin/env python3
"""Ою-өрнек SVG-лерін жасайды (қошқар мүйіз, медальон, шаңырақ, бөлгіш, бұрыш).
python3 toy/tools/ornaments.py  →  toy/assets/orn/*.svg"""
import math, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "orn")

def horn(mirror=1, n=120):
    pts = []
    for i in range(12):
        k = i / 12; pts.append((0.0, -0.42 * k, 0.056 - 0.004 * k))
    cx, cy, r0, kk, turns = 0.22, -0.42, 0.22, 0.22, 2.25 * math.pi
    for i in range(n):
        s = i / (n - 1) * turns; th = math.pi - s; r = r0 * math.exp(-kk * s)
        pts.append(((cx + r * math.cos(th)) * mirror, cy - r * math.sin(th), 0.05 * (1 - s / turns) + 0.014))
    return pts

def outline(pts):
    L, R = [], []
    for i, (x, y, w) in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l
        L.append((x + nx * w / 2, y + ny * w / 2)); R.append((x - nx * w / 2, y - ny * w / 2))
    return L + R[::-1]

def tf(pts, ox, oy, sc, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(ox + (x * ca - y * sa) * sc, oy + (x * sa + y * ca) * sc) for x, y in pts]

def path(pts):
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + "Z"

def motif(ox, oy, sc, ang, extra=True):
    out = []
    for m in (1, -1):
        h = horn(m); out.append(path(tf(outline(h), ox, oy, sc, ang)))
        ex, ey, ew = h[-1]; (px, py), = tf([(ex, ey)], ox, oy, sc, ang)
        out.append(circle_path(px, py, ew * sc * 0.9))
    if extra:
        for (x, y, s) in ((0, -0.66, 0.05), (0, 0.07, 0.035)):
            out.append(path(tf([(x, y - s * 1.3), (x + s, y), (x, y + s * 1.3), (x - s, y)], ox, oy, sc, ang)))
    return out

def circle_path(cx, cy, r):
    return f"M{cx - r:.2f},{cy:.2f}a{r:.2f},{r:.2f} 0 1,0 {2 * r:.2f},0a{r:.2f},{r:.2f} 0 1,0 {-2 * r:.2f},0Z"

def diamond(x, y, s, ang=0):
    return path(tf([(0, -1.4), (1, 0), (0, 1.4), (-1, 0)], x, y, s, ang))

def svg(name, w, h, paths, extra=""):
    body = "".join(f'<path d="{p}"/>' for p in paths)
    with open(os.path.join(OUT, name), "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="#000">{extra}{body}</svg>')

def ring(cx, cy, r, w):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#000" stroke-width="{w}"/>'

os.makedirs(OUT, exist_ok=True)
# медальон
S = 1000; c = 500; P = []; X = ""
X += ring(c, c, 205, 6) + ring(c, c, 225, 3) + ring(c, c, 425, 4) + ring(c, c, 495, 3)
for i in range(8):
    a = 2 * math.pi * i / 8
    P += motif(c + 235 * math.sin(a), c - 235 * math.cos(a), 240, a)
    a2 = a + math.pi / 8
    P.append(diamond(c + 300 * math.sin(a2), c - 300 * math.cos(a2), 16, a2))
for i in range(64):
    a = 2 * math.pi * i / 64; P.append(circle_path(c + 440 * math.cos(a), c + 440 * math.sin(a), 4.5))
for i in range(16):
    a = 2 * math.pi * (i + .5) / 16
    P += motif(c + 452 * math.sin(a), c - 452 * math.cos(a), 75, a, False)
svg("medallion.svg", S, S, P, X)
# бөлгіш
P = []; X = ""
for sg in (-1, 1):
    X += f'<line x1="{260 + sg * 46}" y1="35" x2="{260 + sg * 238}" y2="35" stroke="#000" stroke-width="2"/>'
    P.append(diamond(260 + sg * 246, 35, 6)); P.append(diamond(260 + sg * 40, 35, 4))
for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
    P += motif(260, 35, 30, a, False)
svg("divider.svg", 520, 70, P, X)
# бұрыш
P = motif(28, 28, 140, math.radians(135))
for k in (1, 2):
    P += motif(28 + k * 66, 14, 38, math.radians(90), False)
    P += motif(14, 28 + k * 66, 38, math.radians(180), False)
svg("corner.svg", 230, 230, P)
# бір мотив
svg("motif.svg", 100, 100, motif(50, 88, 110, 0))
# шаңырақ
S = 420; c = 210; Ro, Ri = 168, 139; X = ""
for i in range(36):
    a = 2 * math.pi * i / 36
    x1, y1, x2, y2 = c + Ro * math.cos(a), c + Ro * math.sin(a), c + 205 * math.cos(a), c + 205 * math.sin(a)
    X += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#000" stroke-width="5"/>'
    X += f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="4"/>'
X += ring(c, c, (Ro + Ri) / 2, Ro - Ri - 4)
X += f'<clipPath id="k"><circle cx="{c}" cy="{c}" r="{Ri}"/></clipPath><g clip-path="url(#k)" fill="none" stroke="#000" stroke-width="18">'
for vert in (0, 1):
    for off in (-48, 0, 48):
        pts = []
        for k in range(41):
            u = -1 + 2 * k / 40; al = u * Ri; ac = off - 15 * (1 - u * u)
            pts.append((c + ac, c + al) if vert else (c + al, c + ac))
        X += f'<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '"/>'
X += "</g>"
svg("shanyraq.svg", S, S, [], X)
print("ok", os.listdir(OUT))
