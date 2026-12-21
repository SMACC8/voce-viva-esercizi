# -*- coding: utf-8 -*-
"""Feature graphic 1024x500 per Google Play — Voce Viva Esercizi.
Disegnata a 4x e rimpicciolita, così curve e bordi restano morbidi."""
from PIL import Image, ImageDraw, ImageFont
import math
import os
RADICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

S = 4                       # supercampionamento
W, H = 1024 * S, 500 * S

BG1   = (16, 32, 44)        # --bg2
BG2   = (12, 22, 32)        # --bg
PANEL = (19, 33, 45)        # --panel
TEAL  = (54, 214, 195)      # --teal
INK   = (234, 242, 245)     # --ink

AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
def font(px, idx=0):
    return ImageFont.truetype(AVENIR, px * S, index=idx)

# ============ 1. misure, prima di disegnare ============
f_tit = font(82, 0)         # Bold
f_sub = font(44, 2)         # Demi Bold
titolo, sub = "Voce Viva", "Esercizi di voce"

misuratore = ImageDraw.Draw(Image.new("RGB", (10, 10)))
def misura(t, f):
    b = misuratore.textbbox((0, 0), t, font=f)
    return b[2] - b[0], b[3] - b[1], b[1]      # larghezza, altezza, scarto in alto

w_tit, h_tit, o_tit = misura(titolo, f_tit)
w_sub, h_sub, o_sub = misura(sub, f_sub)

LS      = 148 * S                               # lato del riquadro del logo
divario = 50 * S
gap     = 24 * S
larghezza = LS + divario + max(w_tit, w_sub)
LX = (W - larghezza) / 2                        # gruppo centrato in orizzontale
LY = (H - LS) / 2
TX = LX + LS + divario

blocco = h_tit + gap + h_sub
TY = (H - blocco) / 2

# ============ 2. sfondo: alone radiale in alto, come nell'app ============
img = Image.new("RGB", (W, H), BG2)
px = img.load()
cx, cy = W * 0.5, -H * 0.10
rmax = math.hypot(W * 0.62, H * 0.95)
for y in range(H):
    for x in range(0, W, S):
        t = min(1.0, math.hypot(x - cx, y - cy) / rmax)
        t = t * t * (3 - 2 * t)                 # smoothstep
        c = (int(BG1[0] + (BG2[0] - BG1[0]) * t),
             int(BG1[1] + (BG2[1] - BG1[1]) * t),
             int(BG1[2] + (BG2[2] - BG1[2]) * t))
        for k in range(S):
            if x + k < W:
                px[x + k, y] = c

d = ImageDraw.Draw(img, "RGBA")

# ============ 3. onde decorative, appena accennate ============
def onda(ampiezza, periodo, base, colore, spessore, fase=0.0):
    punti = [(x, base + ampiezza * math.sin(x / periodo + fase)
                     * math.sin(x / (periodo * 3.1) + 0.6))
             for x in range(0, W + 1, 6)]
    d.line(punti, fill=colore, width=spessore, joint="curve")

onda(62 * S, 95 * S, H * 0.76, TEAL + (26,), 5 * S, 0.0)
onda(44 * S, 70 * S, H * 0.84, TEAL + (15,), 4 * S, 1.9)

# ============ 4. il logo dell'app ============
d.rounded_rectangle([LX, LY, LX + LS, LY + LS], radius=34 * S, fill=PANEL)

def quad(p0, p1, p2, n=180):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u*u*p0[0] + 2*u*t*p1[0] + t*t*p2[0],
                    u*u*p0[1] + 2*u*t*p1[1] + t*t*p2[1]))
    return out

# stesso tracciato dell'app: M40 96 Q60 40 76 96 T112 96 T148 96 (viewBox 192)
k = LS / 192.0
def P(x, y): return (LX + x * k, LY + y * k)
c1 = (60, 40)
seg  = quad(P(40, 96), P(*c1), P(76, 96))
c2 = (2*76 - c1[0], 2*96 - c1[1])
seg += quad(P(76, 96), P(*c2), P(112, 96))[1:]
c3 = (2*112 - c2[0], 2*96 - c2[1])
seg += quad(P(112, 96), P(*c3), P(148, 96))[1:]

def tratto(punti, colore, spessore):
    """Timbra cerchi lungo la curva: nessun giunto, nessuna perlina."""
    r = spessore / 2.0
    for i in range(len(punti) - 1):
        (x0, y0), (x1, y1) = punti[i], punti[i+1]
        passi = max(1, int(math.hypot(x1-x0, y1-y0) / (r * 0.2)))
        for j in range(passi + 1):
            t = j / passi
            x, y = x0 + (x1-x0)*t, y0 + (y1-y0)*t
            d.ellipse([x-r, y-r, x+r, y+r], fill=colore)

tratto(seg, TEAL, 10 * k)

# ============ 5. testo ============
d.text((TX, TY - o_tit), titolo, font=f_tit, fill=INK, anchor="la")
d.text((TX, TY + h_tit + gap - o_sub), sub, font=f_sub, fill=TEAL, anchor="la")

# ============ 6. salvataggio ============
out = img.resize((1024, 500), Image.LANCZOS)
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "feature-graphic.png"),
         "PNG", optimize=True)
print("fatta:", out.size, out.mode)
