# -*- coding: utf-8 -*-
"""Genera icon-512-maskable.png: icona Android a pieno campo.

Una icona "maskable" viene ritagliata dal launcher con la propria forma
(cerchio, goccia, quadrato stondato). Quindi deve essere opaca fino al
bordo, e il disegno deve stare nella zona sicura: il cerchio centrale
largo l'80% del lato. L'icona normale ha gli angoli trasparenti e non
va bene per questo scopo.
"""
from PIL import Image, ImageDraw
import math
import os
RADICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

LATO = 512
S = 4                         # supercampionamento
N = LATO * S

PANEL = (19, 33, 45)          # --panel, lo stesso fondo dell'icona attuale
TEAL  = (54, 214, 195)        # --teal

img = Image.new("RGB", (N, N), PANEL)     # opaca fino al bordo
d = ImageDraw.Draw(img)

# --- stesso tracciato dell'app: M40 96 Q60 40 76 96 T112 96 T148 96 (viewBox 192)
def quad(p0, p1, p2, n=200):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u*u*p0[0] + 2*u*t*p1[0] + t*t*p2[0],
                    u*u*p0[1] + 2*u*t*p1[1] + t*t*p2[1]))
    return out

SPESSORE = 10.0               # come nell'SVG dell'app
c1 = (60, 40)
c2 = (2*76 - c1[0], 2*96 - c1[1])
c3 = (2*112 - c2[0], 2*96 - c2[1])
grezzo  = quad((40, 96), c1, (76, 96))
grezzo += quad((76, 96), c2, (112, 96))[1:]
grezzo += quad((112, 96), c3, (148, 96))[1:]

# riquadro del tracciato, mezzo spessore compreso
xs = [p[0] for p in grezzo]; ys = [p[1] for p in grezzo]
x0, x1 = min(xs) - SPESSORE/2, max(xs) + SPESSORE/2
y0, y1 = min(ys) - SPESSORE/2, max(ys) + SPESSORE/2
larg, alt = x1 - x0, y1 - y0

# scala: il disegno occupa il 55% del lato, così gli estremi restano
# dentro il cerchio di sicurezza (raggio 40% del lato)
k = (0.55 * N) / larg
cx_src, cy_src = (x0 + x1) / 2, (y0 + y1) / 2
def P(p): return (N/2 + (p[0] - cx_src) * k, N/2 + (p[1] - cy_src) * k)
punti = [P(p) for p in grezzo]

# verifica: nessun punto fuori dalla zona sicura
raggio_sicuro = 0.40 * N
fuori = max(math.hypot(x - N/2, y - N/2) + SPESSORE*k/2 for x, y in punti)
assert fuori <= raggio_sicuro, "il disegno esce dalla zona sicura: %.1f > %.1f" % (fuori, raggio_sicuro)

# --- tratto timbrato a cerchi: bordi continui, terminali tondi
r = SPESSORE * k / 2
for i in range(len(punti) - 1):
    (ax, ay), (bx, by) = punti[i], punti[i+1]
    passi = max(1, int(math.hypot(bx-ax, by-ay) / (r * 0.2)))
    for j in range(passi + 1):
        t = j / passi
        x, y = ax + (bx-ax)*t, ay + (by-ay)*t
        d.ellipse([x-r, y-r, x+r, y+r], fill=TEAL)

out = img.resize((LATO, LATO), Image.LANCZOS)
out.save(os.path.join(RADICE, "icon-512-maskable.png"),
         "PNG", optimize=True)
print("fatta: %dx%d %s — margine di sicurezza usato %.0f%% del massimo"
      % (out.size[0], out.size[1], out.mode, 100 * fuori / raggio_sicuro))
