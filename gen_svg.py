"""Generate PCA and Volcano inline SVGs for the Arc AD Initiative demo -- compact, no JS needed."""
import math
import os

def lcg(seed=42):
    s = seed & 0xFFFFFFFF
    while True:
        s = (1664525 * s + 1013904223) & 0xFFFFFFFF
        yield s / 0xFFFFFFFF

def norm(rng, mu=0, sigma=1):
    u1 = max(next(rng), 1e-9); u2 = next(rng)
    return mu + sigma * math.sqrt(-2*math.log(u1)) * math.cos(2*math.pi*u2)

# ─── PCA: homeostatic vs DAM-state microglia (immuno-organoid, amyloid-challenged) ─
W, H = 560, 330
L, R, T, B = 60, 542, 22, 250

def px(v): return L + (v+42)/80*(R-L)
def py(v): return B - (v+27)/52*(B-T)

rng = lcg(42)
homeo = [(norm(rng,-23,5), norm(rng,0,7)) for _ in range(210)]
dam   = [(norm(rng, 19,9), norm(rng,0,10)) for _ in range(190)]

def in_pca(x,y): return L<=px(x)<=R and T<=py(y)<=B

dam_circles = " ".join(
    f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="3" fill="rgba(205,70,70,.42)"/>'
    for x,y in dam if in_pca(x,y))
homeo_circles = " ".join(
    f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="4.5" fill="rgba(55,112,185,.88)"/>'
    for x,y in homeo if in_pca(x,y))

xt = " ".join(
    f'<line x1="{px(v):.0f}" y1="{B}" x2="{px(v):.0f}" y2="{B+4}" stroke="#bbb"/>'
    f'<text x="{px(v):.0f}" y="{B+15}" text-anchor="middle" font-size="10" fill="#999">{v}</text>'
    for v in [-40,-20,0,20,40])
yt = " ".join(
    f'<line x1="{L-4}" y1="{py(v):.0f}" x2="{L}" y2="{py(v):.0f}" stroke="#bbb"/>'
    f'<text x="{L-7}" y="{py(v)+3.5:.0f}" text-anchor="end" font-size="10" fill="#999">{v}</text>'
    for v in [-20,0,20])

pca = f"""<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:{W}px;display:block;margin-top:.5rem">
<line x1="{L}" y1="{T}" x2="{L}" y2="{B}" stroke="#bbb"/>
<line x1="{L}" y1="{B}" x2="{R}" y2="{B}" stroke="#bbb"/>
{xt} {yt}
{dam_circles}
{homeo_circles}
<circle cx="{R-160}" cy="{T+14}" r="5" fill="rgba(55,112,185,.88)"/>
<text x="{R-152}" y="{T+18}" font-size="11" fill="#333" font-family="system-ui,sans-serif">Homeostatic (n=210)</text>
<circle cx="{R-160}" cy="{T+31}" r="4" fill="rgba(205,70,70,.7)"/>
<text x="{R-152}" y="{T+35}" font-size="11" fill="#333" font-family="system-ui,sans-serif">DAM state (n=190)</text>
<text x="{L+(R-L)//2}" y="{H-16}" text-anchor="middle" font-size="12" fill="#555" font-family="system-ui,sans-serif">PC1 (39.7% variance)</text>
<text x="11" y="{T+(B-T)//2}" text-anchor="middle" font-size="12" fill="#555" font-family="system-ui,sans-serif" transform="rotate(-90,11,{T+(B-T)//2})">PC2 (17.5% variance)</text>
</svg>"""

# ─── Volcano: DAM vs homeostatic microglia, immuno-organoid scRNA-seq ──────
VW,VH = 560,350
VL,VR,VT,VB = 55,544,20,268

def vx(v): return VL + (v+8.5)/17*(VR-VL)
def vy(v): return VB - v/52*(VB-VT)
def in_vol(x,y): return VL<=vx(x)<=VR and VT<=vy(y)<=VB

rng2 = lcg(99)
ns_pts = [(norm(rng2,0,3.2), max(0,norm(rng2,.4,.5))) for _ in range(500)]
up_pts = [(1.1+abs(norm(rng2,0,2)), 1.4+abs(norm(rng2,8,10))) for _ in range(280)]
dn_pts = [(-1.1-abs(norm(rng2,0,1.8)), 1.4+abs(norm(rng2,7,9))) for _ in range(190)]

ns_svg = " ".join(
    f'<circle cx="{vx(x):.1f}" cy="{vy(y):.1f}" r="1.6" fill="rgba(150,150,150,.22)"/>'
    for x,y in ns_pts if in_vol(x,y))
dn_svg = " ".join(
    f'<circle cx="{vx(x):.1f}" cy="{vy(y):.1f}" r="2" fill="rgba(50,108,175,.5)"/>'
    for x,y in dn_pts if in_vol(x,y))
up_svg = " ".join(
    f'<circle cx="{vx(x):.1f}" cy="{vy(y):.1f}" r="2" fill="rgba(200,60,60,.5)"/>'
    for x,y in up_pts if in_vol(x,y))

# Up: DAM signature genes (Keren-Shaul et al.); Down: homeostatic microglia markers
genes = [
    ('TREM2',4.6,36,1),('APOE',4.1,33,1),('SPP1',3.5,27,1),
    ('ITGAX',2.6,19,1),('CLEC7A',2.0,14,1),
    ('P2RY12',-3.6,29,-1),('CX3CR1',-2.3,17,-1),
]
g_svg = " ".join(
    f'<circle cx="{vx(fc):.1f}" cy="{vy(lp):.1f}" r="4.5" fill="{"rgb(170,35,35)" if d>0 else "rgb(34,90,158)"}"/>'
    f'<text x="{vx(fc)+d*7:.1f}" y="{vy(lp)+3.5:.1f}" font-size="10.5" font-weight="bold" '
    f'text-anchor="{"start" if d>0 else "end"}" fill="#111" font-family="system-ui,sans-serif">{name}</text>'
    for name,fc,lp,d in genes)

vxt = " ".join(
    f'<line x1="{vx(v):.0f}" y1="{VB}" x2="{vx(v):.0f}" y2="{VB+4}" stroke="#bbb"/>'
    f'<text x="{vx(v):.0f}" y="{VB+15}" text-anchor="middle" font-size="10" fill="#999">{v}</text>'
    for v in [-6,-4,-2,0,2,4,6])
vyt = " ".join(
    f'<line x1="{VL-4}" y1="{vy(v):.0f}" x2="{VL}" y2="{vy(v):.0f}" stroke="#bbb"/>'
    f'<text x="{VL-7}" y="{vy(v)+3.5:.0f}" text-anchor="end" font-size="10" fill="#999">{v}</text>'
    for v in [0,10,20,30,40,50])

vol = f"""<svg viewBox="0 0 {VW} {VH}" width="{VW}" height="{VH}" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:{VW}px;display:block;margin-top:.5rem">
<line x1="{VL}" y1="{VT}" x2="{VL}" y2="{VB}" stroke="#bbb"/>
<line x1="{VL}" y1="{VB}" x2="{VR}" y2="{VB}" stroke="#bbb"/>
<line x1="{vx(1):.0f}" y1="{VT}" x2="{vx(1):.0f}" y2="{VB}" stroke="#ddd" stroke-dasharray="4,3"/>
<line x1="{vx(-1):.0f}" y1="{VT}" x2="{vx(-1):.0f}" y2="{VB}" stroke="#ddd" stroke-dasharray="4,3"/>
<line x1="{VL}" y1="{vy(1.301):.0f}" x2="{VR}" y2="{vy(1.301):.0f}" stroke="#ddd" stroke-dasharray="4,3"/>
{vxt} {vyt}
{ns_svg}
{dn_svg}
{up_svg}
{g_svg}
<text x="{VR-4}" y="{VT+14}" text-anchor="end" font-size="11" fill="rgb(170,35,35)" font-family="system-ui,sans-serif">&#x2191; 341 up</text>
<text x="{VL+4}" y="{VT+14}" text-anchor="start" font-size="11" fill="rgb(34,90,158)" font-family="system-ui,sans-serif">&#x2193; 226 down</text>
<text x="{VL+(VR-VL)//2}" y="{VH-16}" text-anchor="middle" font-size="12" fill="#555" font-family="system-ui,sans-serif">log&#x2082; Fold Change (DAM / Homeostatic)</text>
<text x="11" y="{VT+(VB-VT)//2}" text-anchor="middle" font-size="12" fill="#555" font-family="system-ui,sans-serif" transform="rotate(-90,11,{VT+(VB-VT)//2})">&#x2212;log&#x2081;&#x2080;(adjusted p-value)</text>
</svg>"""

here = os.path.dirname(__file__)
with open(os.path.join(here, "pca.svg"), "w") as f:
    f.write(pca)
with open(os.path.join(here, "volcano.svg"), "w") as f:
    f.write(vol)

print(f"PCA SVG: {len(pca):,} chars")
print(f"Volcano SVG: {len(vol):,} chars")
