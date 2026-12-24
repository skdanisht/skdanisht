#!/usr/bin/env python3
"""Builds every asset: the four scenes, angle-of-attack variants, the line's handoffs, computing and credits."""
import numpy as np
import build_assets as B

B.header(); B.music(); B.writing()
for deg, name in [(8, "aerospace.svg"), (0, "alpha0.svg"), (4, "alpha4.svg")]:
    B.aerospace(deg, name)

DRAW = ".l{stroke-dasharray:1;animation:d 4s ease-in-out infinite}@keyframes d{0%{stroke-dashoffset:1}55%,100%{stroke-dashoffset:0}}"

def stroke(s, d, color):
    s.add(f'<path class="l" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')

# handoffs: the line always enters and leaves at x = 450
def join(name, d, color):
    s = B.SVG(900, 90, "The line continues")
    s.css = DRAW
    stroke(s, d, color)
    s.save(name)

join("join1.svg", "M450 0C450 30 420 30 450 45S450 70 450 90", "#3b82d6")
join("join2.svg", "M450 0V15H425V30H475V45H425V60H450V90", "#2fa874")
t = np.linspace(0, 1, 120)
join("join3.svg", B.poly(zip(450 + 40*np.sin(np.pi*t)*np.sin(10*np.pi*t), 90*t)), "#c98a22")

def computing():
    s = B.SVG(900, 330, "Computing: Nova, a programming language with a compiler written in Rust on LLVM. devgit, a one-command Git and GitHub workflow script.")
    s.css = ".c{animation:c 1s steps(1) infinite}@keyframes c{50%{opacity:0}}.r{animation:r 2.4s ease-out}@keyframes r{0%,40%{opacity:0}}"
    s.add('<rect width="900" height="330" rx="10" fill="#0d1512"/>')
    g, w, dim = "#7ee0b0", "#eef6f1", "#8aa89a"
    s.text(36, 56, "Computing", "techb", 30, w)
    for y, cmd, lines in [(108, "$ nova", ["A programming language, compiler written in Rust on LLVM.", "Built with F1 and CFD research in mind."]),
                          (222, "$ devgit", ["A one-command Git and GitHub workflow script", "for PowerShell, Bash and Zsh."])]:
        s.text(36, y, cmd, "techb", 24, g)
        s.add('<g class="r">')
        for i, line in enumerate(lines):
            s.text(36, y + 34 + 28*i, line, "tech", 20, dim)
        s.add('</g>')
    s.add(f'<rect class="c" x="180" y="203" width="12" height="23" fill="{g}"/>')
    s.save("computing.svg")

def credits():
    s = B.SVG(900, 230, "The line forks: what happened, and what might have been.")
    s.css = DRAW
    s.add('<rect width="900" height="230" rx="10" fill="#10151f"/>')
    stroke(s, "M450 0V90C450 130 300 110 230 150", "#f3efe6")
    stroke(s, "M450 90C450 130 600 110 670 150", "#e58c86")
    s.text(230, 188, "what happened", "serifi", 28, "#f3efe6", "middle")
    s.text(670, 188, "what might have been", "serifi", 28, "#e58c86", "middle")
    s.save("credits.svg")

computing(); credits()
