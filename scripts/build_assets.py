#!/usr/bin/env python3
"""Rebuilds the profile SVGs. Needs: numpy, fonttools.

Put these Google Fonts files in scripts/fonts/ (or set FONT_DIR):
B612-Regular, B612-Bold, IMFeENrm28P, IMFeENit28P, NotoMusic-Regular,
EBGaramond[wght], EBGaramond-Italic[wght] (.ttf)
Text is converted to paths because GitHub cannot load web fonts inside SVGs.
"""
import os
from pathlib import Path
from xml.sax.saxutils import escape
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = Path(os.environ.get("FONT_DIR", ROOT / "scripts" / "fonts"))
FILES = {"tech": "B612-Regular", "techb": "B612-Bold", "fell": "IMFeENrm28P",
         "felli": "IMFeENit28P", "music": "NotoMusic-Regular",
         "serif": "EBGaramond[wght]", "serifi": "EBGaramond-Italic[wght]"}
FONTS = {}

def font(key):
    if key not in FONTS:
        name = FILES[key]
        path = FONT_DIR / f"{name}.ttf"
        if not path.exists():
            path = FONT_DIR / f"{name.replace('[', '%5B').replace(']', '%5D')}.ttf"
        f = TTFont(path)
        FONTS[key] = (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return FONTS[key]

class SVG:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.body, self.glyphs, self.css = [], {}, ""

    def add(self, s):
        self.body.append(s)

    def width(self, s, key, size, track=0):
        gs, cmap, upm = font(key)
        return sum(gs[cmap[ord(c)]].width * size / upm + track for c in s) - track

    def text(self, x, y, s, key, size, fill, anchor="start", track=0):
        gs, cmap, upm = font(key)
        x -= self.width(s, key, size, track) * {"start": 0, "middle": .5, "end": 1}[anchor]
        k = size / upm
        out = []
        for c in s:
            g = cmap[ord(c)]
            gid = f"{key}-{ord(c)}"
            if gid not in self.glyphs:
                pen = SVGPathPen(gs)
                gs[g].draw(pen)
                self.glyphs[gid] = pen.getCommands()
            if self.glyphs[gid]:
                out.append(f'<use href="#{gid}" transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})"/>')
            x += gs[g].width * k + track
        self.add(f'<g fill="{fill}">{"".join(out)}</g>')

    def line(self, x1, y1, x2, y2, stroke, w=1, extra=""):
        self.add(f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{stroke}" stroke-width="{w}" fill="none" {extra}/>')

    def save(self, name):
        defs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.glyphs.items() if d)
        (ROOT / "assets" / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img"><title>{escape(self.title)}</title>'
            f'<style>{self.css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.d{{display:none}}}}</style>'
            f'<defs>{defs}</defs>{"".join(self.body)}</svg>\n', encoding="utf-8")

def poly(pts):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

# ---------- header: one line that passes through all four interests ----------
def header():
    s = SVG(900, 300, "Danish Tanvir. Aerospace Engineering, Computing, Music, Writing. Building things. Understanding how they work.")
    s.css = ".l{stroke-dasharray:1;stroke-dashoffset:0;animation:d 3s ease-in-out}@keyframes d{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}.n{animation:n 3.4s ease-in}@keyframes n{0%,60%{opacity:0}to{opacity:1}}"
    s.add('<rect width="900" height="300" rx="10" fill="#10151f"/>')
    s.add('<g class="n">')
    s.text(450, 92, "Danish Tanvir", "serif", 68, "#f3efe6", "middle")
    s.text(450, 128, "Building things. Understanding how they work.", "serifi", 23, "#aeb6c4", "middle")
    s.add('</g>')
    y = 206
    def path(d, color):
        s.add(f'<path class="l" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    path("M40 206C80 206 90 182 135 182S200 206 255 206", "#78b7ff")
    path("M255 206H285V184H310V206H335V184H375V206H400V184H425V206H465", "#7ee0b0")
    path(poly((x, y - 24*np.sin(np.pi*(x-465)/210)*np.sin((x-465)/210*10*np.pi)) for x in np.arange(465, 676, 1.5)), "#f0b65a")
    path("M675 206C705 206 728 176 742 184S715 230 735 226S765 190 778 196S770 222 788 216S815 198 860 206", "#e58c86")
    for x, label, color in [(147, "Aerospace Engineering", "#78b7ff"), (360, "Computing", "#7ee0b0"), (570, "Music", "#f0b65a"), (767, "Writing", "#e58c86")]:
        s.text(x, 262, label, "serif", 22, color, "middle")
    s.add('<circle class="d" r="4" fill="#fff"><animateMotion dur="7s" repeatCount="indefinite" path="M40 206H860"/></circle>')
    s.save("header.svg")

# ---------- aerospace: engineering drawing with a computed flow field ----------
def naca2412(n=80):
    x = (1 - np.cos(np.linspace(0, np.pi, n + 1))) / 2
    t, m, p = .12, .02, .4
    yt = 5*t*(.2969*np.sqrt(x) - .1260*x - .3516*x**2 + .2843*x**3 - .1036*x**4)
    yc = np.where(x < p, m/p**2*(2*p*x - x**2), m/(1-p)**2*(1 - 2*p + 2*p*x - x**2))
    d = np.where(x < p, 2*m/p**2*(p - x), 2*m/(1-p)**2*(p - x))
    th = np.arctan(d)
    up = np.c_[x - yt*np.sin(th), yc + yt*np.cos(th)]
    lo = np.c_[x + yt*np.sin(th), yc - yt*np.cos(th)]
    return np.vstack([lo[::-1], up[1:]])   # clockwise: TE -> lower -> LE -> upper -> TE

def solve(P):
    """Hess-Smith panel method: constant sources plus one shared vortex strength."""
    a, b = P[:-1], P[1:]
    d = b - a
    L = np.hypot(*d.T)
    th = np.arctan2(d[:, 1], d[:, 0])
    n = len(L)

    def influence(pts):
        r = pts[:, None, :] - a[None]
        c, s = np.cos(th), np.sin(th)
        x = r[..., 0]*c + r[..., 1]*s
        y = -r[..., 0]*s + r[..., 1]*c
        lnr = .5*np.log((x**2 + y**2) / ((x - L)**2 + y**2))
        beta = np.arctan2(y, x - L) - np.arctan2(y, x)
        beta = (beta + np.pi) % (2*np.pi) - np.pi
        return x, y, lnr, beta

    def velocity_matrices(lnr, beta):
        c, s = np.cos(th), np.sin(th)
        su, sv = lnr/(2*np.pi), beta/(2*np.pi)     # source, panel frame
        vu, vv = beta/(2*np.pi), -lnr/(2*np.pi)    # vortex, panel frame
        return (su*c - sv*s, su*s + sv*c, vu*c - vv*s, vu*s + vv*c)

    mid = (a + b) / 2
    x, y, lnr, beta = influence(mid)
    np.fill_diagonal(beta, np.pi)                  # self-influence, outer side
    np.fill_diagonal(lnr, 0)
    Su, Sv, Vu, Vv = velocity_matrices(lnr, beta)
    nx, ny, tx, ty = -np.sin(th), np.cos(th), np.cos(th), np.sin(th)
    A = np.zeros((n+1, n+1))
    A[:n, :n] = Su*nx[:, None] + Sv*ny[:, None]
    A[:n, n] = (Vu*nx[:, None] + Vv*ny[:, None]).sum(1)
    Tg = np.c_[Su*tx[:, None] + Sv*ty[:, None], (Vu*tx[:, None] + Vv*ty[:, None]).sum(1)]
    A[n] = Tg[0] + Tg[-1]                          # Kutta condition
    rhs = np.r_[-nx, -(tx[0] + tx[-1])]
    sol = np.linalg.solve(A, rhs)
    vt = tx + Tg @ sol
    cp = 1 - vt**2
    cn = -(cp * L * ny).sum()
    print(f"lift check: Cl ~ {cn:.3f}")

    def vel(p):
        _, _, lnr, beta = influence(p[None])
        Su, Sv, Vu, Vv = velocity_matrices(lnr, beta)
        g = sol[n]
        return np.array([1 + Su[0] @ sol[:n] + g*Vu[0].sum(), Sv[0] @ sol[:n] + g*Vv[0].sum()])
    return vel

def aerospace(deg=8, name="aerospace.svg"):
    s = SVG(900, 790, "Aerospace engineering drawing: flow around a NACA 2412 aerofoil. Interests: aerodynamics and fluid mechanics; computational fluid dynamics; aircraft and flight mechanics; propulsion systems; orbital mechanics and spaceflight; aerospace structures and systems.")
    ink, soft, hot = "#eef6ff", "#8fb6dc", "#ffd27a"
    s.css = ".f{stroke-dasharray:22 8;animation:f 1.2s linear infinite}@keyframes f{to{stroke-dashoffset:-30}}"
    s.add('<rect width="900" height="790" fill="#0f3a66"/>')
    for x in range(30, 871, 30): s.line(x, 14, x, 776, "#ffffff", .5, 'opacity=".07"')
    for y in range(30, 761, 30): s.line(14, y, 886, y, "#ffffff", .5, 'opacity=".07"')
    s.add(f'<rect x="14" y="14" width="872" height="762" fill="none" stroke="{ink}" stroke-width="2"/>')
    s.text(34, 58, "Aerospace Engineering", "techb", 30, ink)

    al = np.radians(deg)
    R = np.array([[np.cos(al), np.sin(al)], [-np.sin(al), np.cos(al)]])
    P = (naca2412() - [.5, 0]) @ R.T
    vel = solve(P)
    k, cx, cy = 390, 450, 245
    to = lambda q: np.c_[cx + q[:, 0]*k, cy - q[:, 1]*k]
    for y0 in np.linspace(-.42, .36, 14):
        p, pts, times = np.array([-1.07, y0]), [], [0.0]
        for _ in range(400):
            pts.append(p)
            h = .012
            v1 = vel(p); speed = max(np.linalg.norm(v1), .15); v1 = v1/np.linalg.norm(v1)
            times.append(times[-1] + h/speed)
            v2 = vel(p + h/2*v1); p = p + h*v2/np.linalg.norm(v2)
            if p[0] > 1.07: break
        s.add(f'<path class="f" d="{poly(to(np.array(pts)))}" fill="none" stroke="{soft}" stroke-width="1.4"/>')
        xy = to(np.array(pts))
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
        T = np.array(times[:len(pts)])
        ix = np.unique(np.r_[0:len(pts):8, len(pts)-1])
        kp = ";".join(f"{v:.3f}" for v in L[ix]/L[-1])
        kt = ";".join(f"{v:.3f}" for v in T[ix]/T[-1])
        dur = T[-1]*2.2
        for off in (0, .5):
            s.add(f'<circle class="d" r="3" fill="{hot}"><animateMotion dur="{dur:.2f}s" begin="-{off*dur:.2f}s" repeatCount="indefinite" calcMode="linear" keyPoints="{kp}" keyTimes="{kt}" path="{poly(xy)}"/></circle>')
    s.add(f'<path d="{poly(to(P))}Z" fill="#0f3a66" stroke="{ink}" stroke-width="2.5"/>')
    le, te = to(P[[80, 0]])
    s.line(le[0]-70, le[1], te[0]+30, te[1], hot, 1, 'stroke-dasharray="12 4 2 4"')
    s.line(le[0]-70, le[1], le[0], le[1], ink, 1)
    s.add(f'<path d="M{le[0]-55:.1f} {le[1]:.1f}A55 55 0 0 1 {le[0]-55*np.cos(al):.1f} {le[1]-55*np.sin(al):.1f}" fill="none" stroke="{ink}"/>')
    s.text(le[0]-78, le[1]-9, f"α {deg}°", "tech", 16, hot, "end")
    s.text(34, 444, "NACA 2412. Streamlines from an inviscid panel method.", "tech", 15, soft)

    items = [("Aerodynamics &", "Fluid Mechanics"), ("Computational Fluid", "Dynamics"),
             ("Aircraft &", "Flight Mechanics"), ("Propulsion", "Systems"),
             ("Orbital Mechanics &", "Spaceflight"), ("Aerospace Structures", "& Systems")]
    top = 466
    s.line(14, top, 886, top, ink, 2)
    s.line(450, top, 450, top+204, ink)
    for i, (a, b) in enumerate(items):
        col, row = divmod(i, 3)
        x, y = 14 + col*436, top + row*68
        s.line(x, y+68, x+436, y+68, ink)
        s.add(f'<circle cx="{x+36}" cy="{y+34}" r="17" fill="none" stroke="{hot}" stroke-width="1.5"/>')
        s.text(x+36, y+41, str(i+1), "techb", 18, hot, "middle")
        s.text(x+70, y+29, a, "tech", 20, ink)
        s.text(x+70, y+55, b, "tech", 20, ink)

    y = 670
    s.line(14, y, 886, y, ink, 2)
    s.line(450, y, 450, 776, ink); s.line(14, y+53, 886, y+53, ink)
    for x, yy, label, val in [(28, y, "Drawn by", "Danish Tanvir"), (464, y, "Institution", "IIEST Shibpur"),
                              (28, y+53, "Status", "Undergraduate"), (464, y+53, "Formula Bharat target", "2028 or 2029")]:
        s.text(x, yy+19, label, "tech", 13, soft)
        s.text(x, yy+43, val, "techb", 19, ink)
    s.save(name)

# ---------- music: a page of score ----------
def music():
    s = SVG(900, 510, "Music and sound, shown as an orchestral score: composition, production, orchestration, sound engineering.")
    ink, red = "#231d18", "#8c2f22"
    s.css = ".p{animation:p 9.6s linear infinite}@keyframes p{from{transform:translateX(0)}to{transform:translateX(620px)}}"
    s.add('<rect width="900" height="510" rx="4" fill="#f6f1e4"/>')
    s.text(450, 56, "Music & Sound", "serif", 38, ink, "middle")
    s.text(235, 96, "Con curiosità", "serifi", 22, ink)
    s.text(866, 96, "hobbyist musician & sound engineer", "serifi", 19, ink, "end")
    x0, x1, start = 190, 866, 246
    bar = (x1 - start) / 4
    tops = [130, 232, 334, 436]
    # pitch = staff steps above the bottom line; (pitch, beats). Four bars of 3/4: Am F Dm E
    parts = [
        ("Composition", "\U0001D11E", [[(3,1),(5,1),(7,1)], [(8,2),(7,1)], [(6,1),(5,1),(3,1)], [(4,3)]]),
        ("Orchestration", "\U0001D11E", [[(0,3)], [(1,3)], [(1,2),(-1,1)], [(0,3)]]),
        ("Production", "\U0001D122", [[(3,1),(5,1),(5,1)], [(3,1),(6,1),(6,1)], [(4,1),(6,1),(6,1)], [(2,1),(5,1),(5,1)]]),
        ("Sound", "\U0001D122", [[(1,3)], [(-1,3)], [(4,3)], [(-2,3)]]),
    ]
    for (name, clef, bars), t in zip(parts, tops):
        for i in range(5): s.line(x0, t+i*11, x1, t+i*11, ink, 1)
        s.text(x0-14, t+29, name, "serifi", 22, ink, "end")
        if clef == "\U0001D11E":
            s.text(x0+8, t+40, clef, "music", 46, ink)
        else:
            s.text(x0+8, t+39, clef, "music", 44, ink)
        s.text(x0+45, t+21, "3", "serif", 30, ink, "middle")
        s.text(x0+45, t+43, "4", "serif", 30, ink, "middle")
        for b, notes in enumerate(bars):
            beat = 0
            for pitch, dur in notes:
                x, y = start + b*bar + 26 + beat*(bar-30)/3, t + 44 - pitch*5.5
                if pitch <= -2:
                    s.line(x-12, t+55, x+12, t+55, ink)
                hollow = dur > 1
                s.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="7" ry="5" transform="rotate(-20 {x:.1f} {y:.1f})" fill="{"none" if hollow else ink}" stroke="{ink}" stroke-width="1.8"/>')
                up = pitch < 4
                sx = x+6.4 if up else x-6.4
                s.line(sx, y, sx, y-34 if up else y+34, ink, 1.5)
                if dur == 3 or (dur == 2 and pitch > 0):
                    dy = y - 5.5 if pitch % 2 == 0 else y
                    s.add(f'<circle cx="{x+13:.1f}" cy="{dy:.1f}" r="2.2" fill="{ink}"/>')
                beat += dur
    for x in [x0, *(start+i*bar for i in range(1, 4)), x1]:
        for t in tops: s.line(x, t, x, t+44, ink, 1)
    s.line(x0-5, tops[0], x0-5, tops[-1]+44, ink, 4)
    s.text(start+10, 205, "p", "serifi", 24, red)
    s.add(f'<g class="p"><path d="M{start} 120V486" stroke="{red}" stroke-width="2" opacity=".55"/></g>')
    s.save("music.svg")

# ---------- writing: a printed page with a fork in history ----------
def writing():
    s = SVG(900, 450, "Writing and literature: historical writing, alternate-history fiction and storytelling.")
    ink, red = "#2b2119", "#94301f"
    s.add('<rect width="900" height="450" rx="4" fill="#e9dcc0"/>')
    s.add(f'<rect x="20" y="20" width="860" height="410" fill="none" stroke="{ink}" stroke-width="2.5"/><rect x="27" y="27" width="846" height="396" fill="none" stroke="{ink}" stroke-width=".8"/>')
    s.text(450, 80, "Of Writing & Literature", "fell", 40, ink, "middle")
    s.text(54, 178, "H", "fell", 98, red)
    s.text(130, 136, "istorical writing, alternate-history fiction", "fell", 28, ink)
    s.text(130, 174, "and storytelling. I enjoy exploring historical", "fell", 28, ink)
    s.text(54, 214, "events, developing fictional worlds and working with narratives.", "fell", 28, ink)
    s.line(60, 320, 840, 320, ink, 2)
    for x in (110, 290, 660, 790):
        s.add(f'<circle cx="{x}" cy="320" r="5" fill="{ink}"/>')
    s.add(f'<path d="M390 320C460 320 465 262 540 262H830" fill="none" stroke="{red}" stroke-width="2.5" stroke-dasharray="9 6"/>')
    s.add(f'<circle cx="390" cy="320" r="8" fill="#e9dcc0" stroke="{red}" stroke-width="3"/>')
    for x in (620, 740):
        s.add(f'<circle cx="{x}" cy="262" r="5" fill="{red}"/>')
    s.text(682, 248, "what might have been", "felli", 25, red, "middle")
    s.text(390, 358, "what if?", "felli", 27, red, "middle")
    s.text(840, 352, "what happened", "felli", 25, ink, "end")
    s.save("writing.svg")

if __name__ == "__main__":
    header(); aerospace(); music(); writing()
