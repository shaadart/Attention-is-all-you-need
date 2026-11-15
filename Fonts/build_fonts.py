#!/usr/bin/env python3
"""
Attention Is All You Need — Custom Font Foundry & Compiler
Builds 6 structurally distinct TrueType (.ttf) and Web (.woff2) fonts from scratch:
  1. AIAYN-Monitor16   — 16x16 pixel-grid CRT terminal & CCTV font (Boot, Logs, Prompts)
  2. AIAYN-Room4417    — Octagonal 45°-chamfered military/school stencil (Props, Badge, Plate 4417, Map)
  3. AIAYN-HerClub     — High-contrast Art-Deco/Disco neon display (Track II 'Her' column, Jukebox)
  4. AIAYN-Dovecote    — Mechanical slab-serif typewriter with worn-ferrule strike (Track III letter pad)
  5. AIAYN-TwentySeven — Human x Machine proportional cinema subtitle sans (Subtitles, Lyrics, Credits)
  6. AIAYN-Crayon4417  — Primary-school uneven hand-drawn marker/crayon (Track I GOOD JOB!, Pinboard)

Zero external font libraries required; compiles binary TrueType tables directly
and compresses to .woff2 via system woff2_compress.
"""

import math
import os
import struct
import subprocess
import time
import cairo
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "dist")
os.makedirs(DIST, exist_ok=True)

EXTRA_CHARS = [
    "\u00A0",  # NBSP
    "\u00B0",  # ° degree
    "\u00B7",  # · middle dot
    "\u00D7",  # × multiply
    "\u2013",  # – en dash
    "\u2014",  # — em dash
    "\u2018",  # ‘ left single quote
    "\u2019",  # ’ right single quote
    "\u201C",  # “ left double quote
    "\u201D",  # ” right double quote
    "\u2022",  # • bullet
    "\u2026",  # … ellipsis
    "\u2190",  # ← left arrow
    "\u2191",  # ↑ up arrow
    "\u2192",  # → right arrow
    "\u2193",  # ↓ down arrow
    "\u2588",  # █ full block (cursor / attention bar)
    "\u2591",  # ░ light shade
    "\u2592",  # ▒ medium shade
    "\u2593",  # ▓ dark shade
    "\u2605",  # ★ gold star
]
CHARSET = [chr(c) for c in range(0x20, 0x7F)] + EXTRA_CHARS


# ============================================================================
# 1. EXPLICIT BEZIER / OCTAGONAL / CRAYON GLYPH DRAWER
# ============================================================================
# Coordinate system:
#   x in [0 .. W] where W is the glyph's proportional or monospace width ratio (default 1.0)
#   y in [-0.28 .. 1.0]: 0.0 is baseline, 1.0 is cap height, xh (~0.70) is x-height.
# All curves use explicit (x, y) control points (no upside-down arc angle ambiguity).


def glyph_width_factor(ch, monospace=True):
    if monospace:
        return 1.0
    if ch in "ilI.,:;!'|‘’":
        return 0.44
    if ch in "jftJr()[]{}":
        return 0.62
    if ch in "MWm@—%":
        return 1.24
    if ch.isupper() or ch in "0123456789":
        return 1.02
    return 0.90


def draw_glyph(ctx, ch, W, style):
    mode = style["archetype"]  # 'pixel', 'octagonal', 'deco', 'typewriter', 'subtitle', 'crayon'
    xh = style.get("xh", 0.70)
    desc = style.get("desc", -0.26)
    sw = style.get("sw", 0.135)
    thin = style.get("thin", sw)
    serif = style.get("serif", 0.0)
    naive = style.get("naive", 0.0)
    octa = mode == "octagonal"
    deco = mode == "deco"
    crayon = mode == "crayon"

    rng = np.random.default_rng(ord(ch) * 4417 + style.get("seed", 0))

    def jx(v):
        return v + (rng.uniform(-0.028, 0.028) * naive if naive else 0.0)

    def jy(v):
        return v + (rng.uniform(-0.028, 0.028) * naive if naive else 0.0)

    # Margin inside [0 .. W]
    pad = 0.13 if W >= 0.8 else (0.10 if W >= 0.55 else 0.08)
    L = pad
    R = W - pad
    M = W * 0.50

    def stroke_W(w):
        ctx.set_line_width(w)
        ctx.stroke()

    def line(x0, y0, x1, y1, w=None):
        w = w or sw
        ctx.save()
        ctx.move_to(jx(x0), jy(y0))
        ctx.line_to(jx(x1), jy(y1))
        stroke_W(w)
        if crayon:
            # Second slightly offset wax-crayon pass
            ctx.move_to(jx(x0) + 0.012, jy(y0) - 0.008)
            ctx.line_to(jx(x1) - 0.010, jy(y1) + 0.010)
            stroke_W(w * 0.65)
        ctx.restore()

    def hline(x0, x1, y, w=None):
        line(x0, y, x1, y, w=w or thin)

    def vline(x, y0, y1, w=None, s_top=False, s_bot=False, s_left=False, s_right=False):
        line(x, y0, x, y1, w=w or sw)
        if serif > 0:
            sh = max(thin * 0.82, 0.065)
            sl = serif
            if s_bot:
                hline(x - sl, x + (0 if s_left else sl), y0 + sh * 0.4, w=sh)
            if s_top:
                hline(x - sl, x + (0 if s_left else (0 if not s_right and s_left else sl)), y1 - sh * 0.4, w=sh)

    def poly(pts, close=False, w=None, fill=False):
        w = w or sw
        ctx.save()
        ctx.move_to(jx(pts[0][0]), jy(pts[0][1]))
        for px, py in pts[1:]:
            ctx.line_to(jx(px), jy(py))
        if close:
            ctx.close_path()
        if fill:
            ctx.fill()
        else:
            stroke_W(w)
        ctx.restore()

    def loop_box(x0, y0, x1, y1, w=None, open_side=None):
        """Draws a closed loop or open C/U/n bowl: octagonal if `octa`, smooth cubic Bezier otherwise."""
        w = w or sw
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5
        rx = (x1 - x0) * 0.5
        ry = (y1 - y0) * 0.5
        c = min(rx, ry) * (0.48 if octa else 0.552)

        if octa:
            # 8-vertex chamfered military/industrial octagon
            p_top_l = (x0 + c, y1)
            p_top_r = (x1 - c, y1)
            p_rt_t = (x1, y1 - c)
            p_rt_b = (x1, y0 + c)
            p_bot_r = (x1 - c, y0)
            p_bot_l = (x0 + c, y0)
            p_lt_b = (x0, y0 + c)
            p_lt_t = (x0, y1 - c)
            if open_side == "right":  # C, c
                poly([p_rt_t, p_top_r, p_top_l, p_lt_t, p_lt_b, p_bot_l, p_bot_r, p_rt_b], w=w)
            elif open_side == "top":  # U, u
                poly([(x0, y1), p_lt_b, p_bot_l, p_bot_r, p_rt_b, (x1, y1)], w=w)
            elif open_side == "bottom":  # n, h arch
                poly([(x0, y0), p_lt_t, p_top_l, p_top_r, p_rt_t, (x1, y0)], w=w)
            elif open_side == "left":  # right D/B/P/R bowl
                poly([(x0, y1), p_top_r, p_rt_t, p_rt_b, p_bot_r, (x0, y0)], w=thin if deco else w)
            else:
                poly([p_top_l, p_top_r, p_rt_t, p_rt_b, p_bot_r, p_bot_l, p_lt_b, p_lt_t], close=True, w=w)
        else:
            # Smooth cubic Bezier super-ellipse in explicit (x, y)
            k = 0.552
            ctx.save()
            if open_side == "right":  # C, c
                ctx.move_to(jx(x1 - rx * 0.08), jy(cy + ry * 0.52))
                ctx.curve_to(jx(x1 - rx * 0.15), jy(y1), jx(cx + rx * k), jy(y1), jx(cx), jy(y1))
                ctx.curve_to(jx(cx - rx * k), jy(y1), jx(x0), jy(cy + ry * k), jx(x0), jy(cy))
                ctx.curve_to(jx(x0), jy(cy - ry * k), jx(cx - rx * k), jy(y0), jx(cx), jy(y0))
                ctx.curve_to(jx(cx + rx * k), jy(y0), jx(x1 - rx * 0.15), jy(y0), jx(x1 - rx * 0.08), jy(cy - ry * 0.52))
                stroke_W(w)
            elif open_side == "top":  # U, u
                ctx.move_to(jx(x0), jy(y1))
                ctx.line_to(jx(x0), jy(y0 + ry * 0.65))
                ctx.curve_to(jx(x0), jy(y0 + ry * 0.15), jx(cx - rx * k), jy(y0), jx(cx), jy(y0))
                ctx.curve_to(jx(cx + rx * k), jy(y0), jx(x1), jy(y0 + ry * 0.15), jx(x1), jy(y0 + ry * 0.65))
                ctx.line_to(jx(x1), jy(y1))
                stroke_W(w)
            elif open_side == "bottom":  # n, h arch
                ctx.move_to(jx(x0), jy(y0))
                ctx.line_to(jx(x0), jy(y1 - ry * 0.55))
                ctx.curve_to(jx(x0), jy(y1 - ry * 0.10), jx(cx - rx * k), jy(y1), jx(cx), jy(y1))
                ctx.curve_to(jx(cx + rx * k), jy(y1), jx(x1), jy(y1 - ry * 0.10), jx(x1), jy(y1 - ry * 0.55))
                ctx.line_to(jx(x1), jy(y0))
                stroke_W(w)
            elif open_side == "left":  # D, B, P, R right lobe
                ctx.move_to(jx(x0), jy(y1))
                ctx.line_to(jx(cx), jy(y1))
                ctx.curve_to(jx(cx + rx * k), jy(y1), jx(x1), jy(cy + ry * k), jx(x1), jy(cy))
                ctx.curve_to(jx(x1), jy(cy - ry * k), jx(cx + rx * k), jy(y0), jx(cx), jy(y0))
                ctx.line_to(jx(x0), jy(y0))
                stroke_W(w)
            else:  # Full closed O, 0, o, b, d, p, q bowl
                ctx.move_to(jx(cx), jy(y1))
                ctx.curve_to(jx(cx + rx * k), jy(y1), jx(x1), jy(cy + ry * k), jx(x1), jy(cy))
                ctx.curve_to(jx(x1), jy(cy - ry * k), jx(cx + rx * k), jy(y0), jx(cx), jy(y0))
                ctx.curve_to(jx(cx - rx * k), jy(y0), jx(x0), jy(cy - ry * k), jx(x0), jy(cy))
                ctx.curve_to(jx(x0), jy(cy + ry * k), jx(cx - rx * k), jy(y1), jx(cx), jy(y1))
                ctx.close_path()
                stroke_W(w)
            ctx.restore()

    def draw_s_curve(x0, y0, x1, y1, w=None):
        """Draws a properly oriented S / s / 5 / 2 spine in explicit (x, y) coordinates."""
        w = w or sw
        ym = (y0 + y1) * 0.51
        c = min(x1 - x0, y1 - y0) * 0.22
        if octa:
            poly([
                (x1, y1 - c),
                (x1 - c, y1),
                (x0 + c, y1),
                (x0, y1 - c),
                (x0, ym + c * 0.4),
                (x1, ym - c * 0.4),
                (x1, y0 + c),
                (x1 - c, y0),
                (x0 + c, y0),
                (x0, y0 + c),
            ], w=w)
        else:
            ctx.save()
            ctx.move_to(jx(x1 - 0.02), jy(y1 - (y1 - y0) * 0.20))
            ctx.curve_to(jx(x1 - 0.04), jy(y1 + 0.02), jx(x0), jy(y1 + 0.02), jx(x0), jy(y1 - (y1 - y0) * 0.24))
            ctx.curve_to(jx(x0), jy(ym + (y1 - y0) * 0.06), jx(x1), jy(ym - (y1 - y0) * 0.06), jx(x1), jy(y0 + (y1 - y0) * 0.24))
            ctx.curve_to(jx(x1), jy(y0 - 0.02), jx(x0 + 0.04), jy(y0 - 0.02), jx(x0 + 0.02), jy(y0 + (y1 - y0) * 0.20))
            stroke_W(w)
            ctx.restore()

    def dot(cx, cy, r=None):
        r = r or (sw * 0.68)
        ctx.save()
        if deco:
            # Diamond dot for HerClub
            dr = r * 1.25
            poly([(cx, cy + dr), (cx + dr, cy), (cx, cy - dr), (cx - dr, cy)], close=True, fill=True)
        elif style.get("square_dots", False):
            ctx.rectangle(cx - r, cy - r, 2 * r, 2 * r)
            ctx.fill()
        else:
            ctx.arc(jx(cx), jy(cy), r, 0, 2 * math.pi)
            ctx.fill()
        ctx.restore()

    def clear_rect(x, y, w, h):
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_CLEAR)
        ctx.rectangle(x, y, w, h)
        ctx.fill()
        ctx.restore()

    # Crossbar height (raised in Deco 'HerClub' for architectural elegance)
    mid_y = 0.60 if deco else 0.51

    # ---- UPPERCASE ----
    if ch == "A":
        poly([(L, 0.0), (M, 0.98), (R, 0.0)])
        hline(L + (R - L) * 0.18, R - (R - L) * 0.18, 0.34 if not deco else 0.28)
        if serif:
            hline(L - serif * 0.6, L + serif * 0.7, sw * 0.35, w=thin)
            hline(R - serif * 0.7, R + serif * 0.6, sw * 0.35, w=thin)
    elif ch == "B":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_bot=True, s_left=True)
        loop_box(L + 0.02, mid_y, R - 0.03, 1.0 - thin * 0.35, open_side="left")
        loop_box(L + 0.02, thin * 0.35, R, mid_y, open_side="left")
    elif ch == "C":
        loop_box(L + 0.02, thin * 0.35, R - 0.02, 1.0 - thin * 0.35, open_side="right")
        if serif:
            vline(R - 0.04, 0.74, 0.96, w=thin)
            vline(R - 0.04, 0.04, 0.26, w=thin)
    elif ch == "D":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_bot=True, s_left=True)
        loop_box(L + 0.02, thin * 0.35, R - 0.02, 1.0 - thin * 0.35, open_side="left")
    elif ch == "E":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_bot=True, s_left=True)
        hline(L + 0.02, R - 0.02, 1.0 - thin * 0.4)
        hline(L + 0.02, R - 0.14, mid_y)
        hline(L + 0.02, R, thin * 0.4)
        if serif:
            vline(R - 0.02, 0.78, 1.0, w=thin)
            vline(R, 0.0, 0.22, w=thin)
    elif ch == "F":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_bot=True)
        hline(L + 0.02, R - 0.02, 1.0 - thin * 0.4)
        hline(L + 0.02, R - 0.14, mid_y)
        if serif:
            vline(R - 0.02, 0.78, 1.0, w=thin)
    elif ch == "G":
        loop_box(L + 0.02, thin * 0.35, R - 0.02, 1.0 - thin * 0.35, open_side="right")
        vline(R - 0.04, 0.04, 0.48)
        hline(M, R, 0.46)
    elif ch == "H":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_bot=True)
        vline(R - 0.02, 0.0, 1.0, s_top=True, s_bot=True)
        hline(L + 0.02, R - 0.02, mid_y)
    elif ch == "I":
        vline(M, 0.0, 1.0)
        sb = serif * 1.35 if serif else (0.20 if style.get("mono_bars", False) else 0.0)
        if sb > 0:
            hline(M - sb, M + sb, 1.0 - thin * 0.4)
            hline(M - sb, M + sb, thin * 0.4)
    elif ch == "J":
        vline(R - 0.06, 0.32, 1.0, s_top=True)
        loop_box(L + 0.04, thin * 0.35, R - 0.06, 0.42, open_side="top")
        if serif or style.get("mono_bars", False):
            hline(M - 0.12, R + 0.04, 1.0 - thin * 0.4)
    elif ch == "K":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_bot=True)
        line(L + 0.04, 0.48, R - 0.02, 1.0, w=thin if deco else sw * 0.9)
        line(L + 0.20, 0.58, R, 0.0)
    elif ch == "L":
        vline(L + 0.04, 0.0, 1.0, s_top=True, s_bot=True)
        hline(L + 0.04, R, thin * 0.4)
        if serif:
            vline(R, 0.0, 0.24, w=thin)
    elif ch == "M":
        vline(L, 0.0, 1.0, s_top=True, s_bot=True)
        vline(R, 0.0, 1.0, s_top=True, s_bot=True)
        poly([(L, 0.96), (M, 0.18), (R, 0.96)], w=thin if deco else sw * 0.9)
    elif ch == "N":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_bot=True)
        vline(R - 0.02, 0.0, 1.0, s_top=True, s_bot=True)
        line(L + 0.04, 0.96, R - 0.04, 0.04)
    elif ch == "O":
        loop_box(L + 0.02, thin * 0.35, R - 0.02, 1.0 - thin * 0.35)
    elif ch == "P":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_bot=True)
        loop_box(L + 0.02, 0.46, R - 0.02, 1.0 - thin * 0.35, open_side="left")
    elif ch == "Q":
        loop_box(L + 0.02, thin * 0.35, R - 0.02, 1.0 - thin * 0.35)
        line(M + 0.04, 0.26, R + 0.04, -0.08)
    elif ch == "R":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_bot=True)
        loop_box(L + 0.02, 0.48, R - 0.02, 1.0 - thin * 0.35, open_side="left")
        line(M + 0.02, 0.48, R, 0.0)
    elif ch == "S":
        draw_s_curve(L + 0.04, thin * 0.4, R - 0.04, 1.0 - thin * 0.4)
    elif ch == "T":
        vline(M, 0.0, 1.0, s_bot=True)
        hline(L - 0.02, R + 0.02, 1.0 - thin * 0.4)
        if serif:
            vline(L - 0.02, 0.76, 1.0, w=thin)
            vline(R + 0.02, 0.76, 1.0, w=thin)
    elif ch == "U":
        loop_box(L + 0.02, thin * 0.35, R - 0.02, 1.0, open_side="top")
    elif ch == "V":
        poly([(L, 1.0), (M, 0.02), (R, 1.0)])
    elif ch == "W":
        poly([(L - 0.02, 1.0), (L + (R - L) * 0.24, 0.02), (M, 0.66), (R - (R - L) * 0.24, 0.02), (R + 0.02, 1.0)])
    elif ch == "X":
        line(L, 1.0, R, 0.0)
        line(R, 1.0, L, 0.0, w=thin if deco else sw * 0.92)
    elif ch == "Y":
        poly([(L, 1.0), (M, 0.46), (R, 1.0)], w=thin if deco else sw)
        vline(M, 0.0, 0.48, s_bot=True)
    elif ch == "Z":
        hline(L, R, 1.0 - thin * 0.4)
        line(R - 0.02, 0.96, L + 0.02, 0.04)
        hline(L, R, thin * 0.4)

    # ---- LOWERCASE ----
    elif ch == "a":
        if crayon or deco:
            # Single-storey childlike / geometric 'a'
            loop_box(L + 0.02, thin * 0.35, R - 0.06, xh - thin * 0.35)
            vline(R - 0.04, 0.0, xh, s_bot=True)
        else:
            # Double-storey humanist / typewriter 'a'
            ctx.save()
            ctx.move_to(jx(L + 0.06), jy(xh * 0.80))
            ctx.curve_to(jx(L + 0.10), jy(xh), jx(R - 0.06), jy(xh), jx(R - 0.06), jy(xh * 0.68))
            ctx.line_to(jx(R - 0.06), jy(0.0))
            stroke_W(sw)
            ctx.restore()
            loop_box(L + 0.02, thin * 0.35, R - 0.06, xh * 0.54)
            if serif:
                hline(R - 0.06, R + 0.06, thin * 0.35, w=thin)
    elif ch == "b":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_left=True)
        loop_box(L + 0.02, thin * 0.35, R - 0.02, xh - thin * 0.35)
    elif ch == "c":
        loop_box(L + 0.02, thin * 0.35, R - 0.02, xh - thin * 0.35, open_side="right")
    elif ch == "d":
        vline(R - 0.02, 0.0, 1.0, s_top=True, s_bot=True)
        loop_box(L + 0.02, thin * 0.35, R - 0.02, xh - thin * 0.35)
    elif ch == "e":
        loop_box(L + 0.02, thin * 0.35, R - 0.02, xh - thin * 0.35, open_side="right")
        hline(L + 0.02, R - 0.02, xh * 0.54)
        vline(R - 0.02, xh * 0.52, xh * 0.72, w=thin)
    elif ch == "f":
        vline(M - 0.04, 0.0, 0.86, s_bot=True)
        hline(M - 0.04, R - 0.04, 0.96 - thin * 0.3)
        hline(L + 0.04, R - 0.08, xh)
    elif ch == "g":
        loop_box(L + 0.02, thin * 0.35, R - 0.04, xh - thin * 0.35)
        vline(R - 0.04, desc + 0.08, xh)
        hline(L + 0.06, R - 0.04, desc + 0.04)
    elif ch == "h":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_bot=True)
        loop_box(L + 0.02, 0.0, R - 0.02, xh - thin * 0.35, open_side="bottom")
    elif ch == "i":
        vline(M, 0.0, xh, s_top=True, s_bot=True)
        if serif or style.get("mono_bars", False):
            hline(M - 0.16, M + 0.02, xh - thin * 0.35)
            hline(M - 0.18, M + 0.18, thin * 0.35)
        dot(M, 0.91)
    elif ch == "j":
        vline(M + 0.06, desc + 0.06, xh, s_top=True)
        hline(M - 0.16, M + 0.06, desc + 0.04)
        dot(M + 0.06, 0.91)
    elif ch == "k":
        vline(L + 0.02, 0.0, 1.0, s_top=True, s_bot=True)
        line(L + 0.04, xh * 0.46, R - 0.02, xh, w=thin)
        line(L + 0.18, xh * 0.58, R, 0.0)
    elif ch == "l":
        vline(M, 0.0, 1.0, s_top=True, s_bot=True)
        if serif or style.get("mono_bars", False):
            hline(M - 0.16, M + 0.02, 1.0 - thin * 0.35)
            hline(M - 0.18, M + 0.18, thin * 0.35)
    elif ch == "m":
        vline(L, 0.0, xh, s_top=True, s_bot=True)
        loop_box(L, 0.0, M, xh - thin * 0.35, open_side="bottom")
        loop_box(M, 0.0, R, xh - thin * 0.35, open_side="bottom")
    elif ch == "n":
        vline(L + 0.02, 0.0, xh, s_top=True, s_bot=True)
        loop_box(L + 0.02, 0.0, R - 0.02, xh - thin * 0.35, open_side="bottom")
    elif ch == "o":
        loop_box(L + 0.02, thin * 0.35, R - 0.02, xh - thin * 0.35)
    elif ch == "p":
        vline(L + 0.02, desc, xh, s_top=True, s_bot=True)
        loop_box(L + 0.02, thin * 0.35, R - 0.02, xh - thin * 0.35)
    elif ch == "q":
        vline(R - 0.02, desc, xh, s_top=True, s_bot=True)
        loop_box(L + 0.02, thin * 0.35, R - 0.02, xh - thin * 0.35)
    elif ch == "r":
        vline(L + 0.08, 0.0, xh, s_top=True, s_bot=True)
        hline(L + 0.08, R - 0.06, xh - thin * 0.4)
        if serif:
            vline(R - 0.06, xh - 0.18, xh, w=thin)
    elif ch == "s":
        draw_s_curve(L + 0.04, thin * 0.35, R - 0.04, xh - thin * 0.35)
    elif ch == "t":
        vline(M - 0.04, 0.08, 0.90)
        hline(L + 0.04, R - 0.06, xh)
        hline(M - 0.04, R - 0.06, thin * 0.4)
    elif ch == "u":
        loop_box(L + 0.02, thin * 0.35, R - 0.02, xh, open_side="top")
        vline(R - 0.02, 0.0, xh, s_bot=True)
    elif ch == "v":
        poly([(L, xh), (M, 0.02), (R, xh)])
    elif ch == "w":
        poly([(L - 0.02, xh), (L + (R - L) * 0.24, 0.02), (M, xh * 0.66), (R - (R - L) * 0.24, 0.02), (R + 0.02, xh)])
    elif ch == "x":
        line(L + 0.02, xh, R - 0.02, 0.0)
        line(R - 0.02, xh, L + 0.02, 0.0, w=thin)
    elif ch == "y":
        line(L + 0.02, xh, M, 0.04)
        line(R - 0.02, xh, L + 0.08, desc, w=thin if deco else sw)
    elif ch == "z":
        hline(L + 0.02, R - 0.02, xh - thin * 0.35)
        line(R - 0.04, xh - 0.04, L + 0.04, 0.04)
        hline(L + 0.02, R - 0.02, thin * 0.35)

    # ---- DIGITS ----
    elif ch == "0":
        loop_box(L + 0.02, thin * 0.35, R - 0.02, 1.0 - thin * 0.35)
        if style.get("slashed_zero", False):
            line(L + 0.08, 0.16, R - 0.08, 0.84, w=thin * 0.85)
    elif ch == "1":
        vline(M + 0.02, 0.0, 1.0)
        line(L + 0.10, 0.78, M + 0.02, 0.98, w=thin)
        hline(L + 0.08, R - 0.08, thin * 0.4)
    elif ch == "2":
        if octa:
            c = 0.14
            poly([
                (L + 0.02, 0.76),
                (L + 0.02 + c, 1.0 - thin * 0.4),
                (R - 0.02 - c, 1.0 - thin * 0.4),
                (R - 0.02, 1.0 - thin * 0.4 - c),
                (R - 0.02, 0.62),
                (L + 0.02, thin * 0.4),
                (R, thin * 0.4),
            ])
        else:
            ctx.save()
            ctx.move_to(jx(L + 0.04), jy(0.72))
            ctx.curve_to(jx(L + 0.04), jy(1.0 - thin * 0.2), jx(R - 0.02), jy(1.0 - thin * 0.2), jx(R - 0.02), jy(0.70))
            ctx.curve_to(jx(R - 0.02), jy(0.52), jx(M), jy(0.32), jx(L + 0.02), jy(thin * 0.4))
            ctx.line_to(jx(R), jy(thin * 0.4))
            stroke_W(sw)
            ctx.restore()
    elif ch == "3":
        hline(L + 0.04, R - 0.02, 1.0 - thin * 0.4)
        line(R - 0.04, 0.96, M, 0.54)
        loop_box(L + 0.04, thin * 0.35, R - 0.02, 0.54, open_side="left")
    elif ch == "4":
        vline(R - 0.12, 0.0, 1.0, s_bot=True)
        poly([(R - 0.12, 0.98), (L, 0.30), (R + 0.02, 0.30)])
    elif ch == "5":
        hline(L + 0.04, R - 0.04, 1.0 - thin * 0.4)
        vline(L + 0.04, 0.52, 1.0)
        loop_box(L + 0.04, thin * 0.35, R - 0.02, 0.56, open_side="left")
    elif ch == "6":
        loop_box(L + 0.02, thin * 0.35, R - 0.02, 0.54)
        vline(L + 0.02, 0.28, 0.92)
        hline(L + 0.02, R - 0.08, 1.0 - thin * 0.4)
    elif ch == "7":
        hline(L, R, 1.0 - thin * 0.4)
        line(R - 0.02, 0.96, M - 0.08, 0.0)
        if style.get("crossed_seven", False):
            hline(M - 0.18, M + 0.20, 0.48, w=thin * 0.85)
    elif ch == "8":
        loop_box(L + 0.04, 0.50, R - 0.04, 1.0 - thin * 0.35)
        loop_box(L + 0.02, thin * 0.35, R - 0.02, 0.52)
    elif ch == "9":
        loop_box(L + 0.02, 0.46, R - 0.02, 1.0 - thin * 0.35)
        vline(R - 0.02, 0.08, 0.72)
        hline(L + 0.08, R - 0.02, thin * 0.4)

    # ---- PUNCTUATION & SYMBOLS ----
    elif ch == ".":
        dot(M, sw * 0.65)
    elif ch == ",":
        dot(M, sw * 0.65)
        line(M + 0.02, sw * 0.65, M - 0.08, -0.16, w=thin * 0.9)
    elif ch == ":":
        dot(M, sw * 0.65)
        dot(M, xh * 0.78)
    elif ch == ";":
        dot(M, xh * 0.78)
        dot(M, sw * 0.65)
        line(M + 0.02, sw * 0.65, M - 0.08, -0.16, w=thin * 0.9)
    elif ch == "!":
        vline(M, 0.38, 1.0)
        dot(M, sw * 0.60, r=sw * 0.58)
    elif ch == "?":
        if octa:
            c = 0.14
            poly([
                (L + 0.04, 0.76),
                (L + 0.04 + c, 1.0 - thin * 0.4),
                (R - 0.04 - c, 1.0 - thin * 0.4),
                (R - 0.04, 1.0 - thin * 0.4 - c),
                (R - 0.04, 0.62),
                (M, 0.50),
                (M, 0.36),
            ])
        else:
            ctx.save()
            ctx.move_to(jx(L + 0.06), jy(0.74))
            ctx.curve_to(jx(L + 0.06), jy(1.0 - thin * 0.2), jx(R - 0.04), jy(1.0 - thin * 0.2), jx(R - 0.04), jy(0.70))
            ctx.curve_to(jx(R - 0.04), jy(0.54), jx(M), jy(0.52), jx(M), jy(0.36))
            stroke_W(sw)
            ctx.restore()
        dot(M, sw * 0.60, r=sw * 0.58)
    elif ch in ("'", "\u2018", "\u2019"):
        vline(M, 0.70, 1.0, w=thin * 1.1)
    elif ch in ('"', "\u201C", "\u201D"):
        vline(M - 0.14, 0.70, 1.0, w=thin * 1.1)
        vline(M + 0.14, 0.70, 1.0, w=thin * 1.1)
    elif ch in ("-", "\u2013"):
        hline(L + 0.04, R - 0.04, 0.44)
    elif ch == "\u2014":
        hline(0.04, W - 0.04, 0.44)
    elif ch == "_":
        hline(0.04, W - 0.04, 0.02, w=sw * 1.15)
    elif ch == "/":
        line(L + 0.02, -0.06, R - 0.02, 1.04, w=thin)
    elif ch == "\\":
        line(R - 0.02, -0.06, L + 0.02, 1.04, w=thin)
    elif ch == "|":
        vline(M, -0.12, 1.08, w=thin)
    elif ch == "(":
        poly([(R - 0.08, 1.04), (L + 0.08, 0.76), (L + 0.08, 0.18), (R - 0.08, -0.08)], w=thin * 1.1)
    elif ch == ")":
        poly([(L + 0.08, 1.04), (R - 0.08, 0.76), (R - 0.08, 0.18), (L + 0.08, -0.08)], w=thin * 1.1)
    elif ch == "[":
        vline(L + 0.08, -0.08, 1.04, w=thin * 1.1)
        hline(L + 0.08, R - 0.04, 1.04 - thin * 0.4)
        hline(L + 0.08, R - 0.04, -0.08 + thin * 0.4)
    elif ch == "]":
        vline(R - 0.08, -0.08, 1.04, w=thin * 1.1)
        hline(L + 0.04, R - 0.08, 1.04 - thin * 0.4)
        hline(L + 0.04, R - 0.08, -0.08 + thin * 0.4)
    elif ch == "{":
        poly([(R - 0.06, 1.02), (M, 1.02), (M, 0.56), (L + 0.06, 0.48), (M, 0.40), (M, -0.06), (R - 0.06, -0.06)], w=thin)
    elif ch == "}":
        poly([(L + 0.06, 1.02), (M, 1.02), (M, 0.56), (R - 0.06, 0.48), (M, 0.40), (M, -0.06), (L + 0.06, -0.06)], w=thin)
    elif ch == "<":
        poly([(R - 0.04, 0.80), (L + 0.04, 0.46), (R - 0.04, 0.12)])
    elif ch == ">":
        poly([(L + 0.04, 0.80), (R - 0.04, 0.46), (L + 0.04, 0.12)])
    elif ch == "+":
        vline(M, 0.16, 0.76, w=thin * 1.1)
        hline(L + 0.04, R - 0.04, 0.46)
    elif ch == "=":
        hline(L + 0.04, R - 0.04, 0.60)
        hline(L + 0.04, R - 0.04, 0.32)
    elif ch == "*":
        vline(M, 0.36, 0.92, w=thin * 0.9)
        line(L + 0.08, 0.80, R - 0.08, 0.48, w=thin * 0.9)
        line(L + 0.08, 0.48, R - 0.08, 0.80, w=thin * 0.9)
    elif ch == "#":
        vline(M - 0.16, 0.04, 0.96, w=thin * 1.05)
        vline(M + 0.16, 0.04, 0.96, w=thin * 1.05)
        hline(L, R, 0.66, w=thin * 1.05)
        hline(L, R, 0.34, w=thin * 1.05)
    elif ch == "%":
        line(L + 0.04, 0.04, R - 0.04, 0.96, w=thin)
        loop_box(L + 0.02, 0.66, L + 0.30, 0.96, w=thin)
        loop_box(R - 0.30, 0.04, R - 0.02, 0.34, w=thin)
    elif ch == "&":
        loop_box(L + 0.08, 0.56, R - 0.14, 0.96, w=thin)
        loop_box(L + 0.02, 0.04, R - 0.08, 0.56, open_side="right")
        line(L + 0.12, 0.58, R, 0.02)
    elif ch == "@":
        loop_box(L, 0.04, R, 0.94, open_side="right", w=thin)
        loop_box(M - 0.16, 0.28, M + 0.16, 0.68, w=thin)
        vline(M + 0.16, 0.26, 0.68, w=thin)
    elif ch == "$":
        draw_s_curve(L + 0.04, 0.08, R - 0.04, 0.92, w=thin)
        vline(M, -0.08, 1.08, w=thin * 0.9)
    elif ch == "^":
        poly([(L + 0.06, 0.62), (M, 0.98), (R - 0.06, 0.62)], w=thin * 1.1)
    elif ch == "~":
        poly([(L + 0.02, 0.46), (L + 0.24, 0.62), (R - 0.24, 0.34), (R - 0.02, 0.50)], w=thin * 1.1)
    elif ch == "`":
        line(M - 0.08, 1.0, M + 0.08, 0.76, w=thin * 1.1)
    elif ch in ("\u00B7", "\u2022"):
        dot(M, 0.48, r=sw * (0.65 if ch == "\u00B7" else 0.95))
    elif ch == "\u2026":
        dot(W * 0.20, sw * 0.60, r=sw * 0.52)
        dot(W * 0.50, sw * 0.60, r=sw * 0.52)
        dot(W * 0.80, sw * 0.60, r=sw * 0.52)
    elif ch == "\u00B0":
        loop_box(M - 0.16, 0.68, M + 0.16, 0.98, w=thin)
    elif ch == "\u00D7":
        line(L + 0.06, 0.72, R - 0.06, 0.20, w=thin * 1.1)
        line(R - 0.06, 0.72, L + 0.06, 0.20, w=thin * 1.1)
    elif ch == "\u2192":
        hline(L, R - 0.06, 0.46)
        poly([(M + 0.04, 0.74), (R - 0.02, 0.46), (M + 0.04, 0.18)])
    elif ch == "\u2190":
        hline(L + 0.06, R, 0.46)
        poly([(M - 0.04, 0.74), (L + 0.02, 0.46), (M - 0.04, 0.18)])
    elif ch == "\u2191":
        vline(M, 0.04, 0.92)
        poly([(L + 0.12, 0.62), (M, 0.96), (R - 0.12, 0.62)])
    elif ch == "\u2193":
        vline(M, 0.08, 0.96)
        poly([(L + 0.12, 0.38), (M, 0.04), (R - 0.12, 0.38)])
    elif ch == "\u2588":
        ctx.save()
        ctx.rectangle(0.06, -0.04, W - 0.12, 1.08)
        ctx.fill()
        ctx.restore()
    elif ch in ("\u2591", "\u2592", "\u2593"):
        step = 4 if ch == "\u2591" else (3 if ch == "\u2592" else 2)
        ctx.save()
        for gy in range(8):
            for gx in range(6):
                if (gx + gy) % step == 0:
                    ctx.rectangle(0.08 + gx * 0.14, gy * 0.125, 0.10, 0.09)
        ctx.fill()
        ctx.restore()
    elif ch == "\u2605":
        pts = []
        for i in range(10):
            r = 0.44 if i % 2 == 0 else 0.19
            ang = math.pi / 2 + i * math.pi / 5
            pts.append((M + r * math.cos(ang), 0.48 + r * math.sin(ang)))
        poly(pts, close=True, fill=True)

    # Stencil bridge cuts for Room4417
    if style.get("stencil", False) and ch in "ABDOPQR04689#@&":
        gap = style.get("stencil_gap", 0.075)
        clear_rect(M - gap * 0.5, -0.12, gap, 1.24)
    # Razor horizontal prism slice for HerClub
    if style.get("club_slice", False) and ch in "ABCDEFGHKMNOPQRSTUVWXYZ02345689":
        clear_rect(0.0, 0.46, W, 0.038)


# ============================================================================
# 2. CONTOUR EXTRACTION, SIMPLIFICATION & WINDING ENFORCEMENT
# ============================================================================

def extract_contours_from_mask(mask, x_scale, y_scale, x_off, y_off, chamfer=0.0, simplify_eps=1.5, curve_smooth=True):
    H, W = mask.shape
    P = np.zeros((H + 2, W + 2), dtype=np.uint8)
    P[1:H + 1, 1:W + 1] = (mask > 0).astype(np.uint8)

    adj = {}

    def add_edge(p0, p1):
        adj.setdefault(p0, []).append(p1)

    ys, xs = np.nonzero(P)
    for y, x in zip(ys.tolist(), xs.tolist()):
        if P[y + 1, x] == 0:
            add_edge((x - 1, y), (x, y))
        if P[y, x + 1] == 0:
            add_edge((x, y), (x, y - 1))
        if P[y - 1, x] == 0:
            add_edge((x, y - 1), (x - 1, y - 1))
        if P[y, x - 1] == 0:
            add_edge((x - 1, y - 1), (x - 1, y))

    loops = []
    while adj:
        start = next(iter(adj))
        loop = [start]
        curr = start
        prev_dx, prev_dy = 0, 1
        while True:
            outs = adj.get(curr)
            if not outs:
                break
            if len(outs) == 1:
                nxt = outs.pop()
            else:
                best_idx = 0
                for idx, cand in enumerate(outs):
                    dx, dy = cand[0] - curr[0], cand[1] - curr[1]
                    if prev_dx * dy - prev_dy * dx < 0:
                        best_idx = idx
                        break
                nxt = outs.pop(best_idx)
            if not outs:
                del adj[curr]
            prev_dx, prev_dy = nxt[0] - curr[0], nxt[1] - curr[1]
            curr = nxt
            if curr == start:
                break
            loop.append(curr)
        if len(loop) >= 4:
            loops.append(loop)

    tt_contours = []
    for loop in loops:
        corners = []
        n = len(loop)
        for i in range(n):
            p_prev = loop[(i - 1) % n]
            p_curr = loop[i]
            p_next = loop[(i + 1) % n]
            dx1, dy1 = p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]
            dx2, dy2 = p_next[0] - p_curr[0], p_next[1] - p_curr[1]
            if dx1 * dy2 - dy1 * dx2 != 0:
                corners.append(p_curr)
        if len(corners) < 3:
            continue

        pts = [(x * x_scale + x_off, y * y_scale + y_off) for x, y in corners]

        if chamfer > 0:
            chamfered = []
            m = len(pts)
            for i in range(m):
                p0 = pts[(i - 1) % m]
                p1 = pts[i]
                p2 = pts[(i + 1) % m]
                v1 = (p0[0] - p1[0], p0[1] - p1[1])
                v2 = (p2[0] - p1[0], p2[1] - p1[1])
                l1 = math.hypot(*v1)
                l2 = math.hypot(*v2)
                if l1 >= chamfer * 2.1 and l2 >= chamfer * 2.1:
                    c = chamfer
                    chamfered.append((p1[0] + v1[0] / l1 * c, p1[1] + v1[1] / l1 * c))
                    chamfered.append((p1[0] + v2[0] / l2 * c, p1[1] + v2[1] / l2 * c))
                else:
                    chamfered.append(p1)
            pts = chamfered

        if simplify_eps > 0 and len(pts) > 6:
            pts = simplify_closed_polygon(pts, simplify_eps)

        if len(pts) < 3:
            continue

        m = len(pts)
        contour = []
        for i in range(m):
            p0 = pts[(i - 1) % m]
            p1 = pts[i]
            p2 = pts[(i + 1) % m]
            v1x, v1y = p1[0] - p0[0], p1[1] - p0[1]
            v2x, v2y = p2[0] - p1[0], p2[1] - p1[1]
            l1 = math.hypot(v1x, v1y)
            l2 = math.hypot(v2x, v2y)
            if l1 < 1e-3 or l2 < 1e-3:
                continue
            cos_a = max(-1.0, min(1.0, (v1x * v2x + v1y * v2y) / (l1 * l2)))
            ang = math.degrees(math.acos(cos_a))
            is_on = (not curve_smooth) or (ang > 38.0) or (l1 > 105.0) or (l2 > 105.0)
            contour.append((int(round(p1[0])), int(round(p1[1])), is_on))

        if contour and not any(p[2] for p in contour):
            x0, y0, _ = contour[0]
            contour[0] = (x0, y0, True)
        elif contour:
            while not contour[0][2]:
                contour.append(contour.pop(0))

        if len(contour) >= 3:
            tt_contours.append(contour)

    return tt_contours


def rdp_open(pts, eps):
    if len(pts) <= 2:
        return pts
    x0, y0 = pts[0]
    x1, y1 = pts[-1]
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy
    max_d = -1.0
    max_i = 0
    for i in range(1, len(pts) - 1):
        px, py = pts[i]
        if l2 == 0:
            d = math.hypot(px - x0, py - y0)
        else:
            d = abs(dy * px - dx * py + x1 * y0 - y1 * x0) / math.sqrt(l2)
        if d > max_d:
            max_d = d
            max_i = i
    if max_d > eps:
        left = rdp_open(pts[: max_i + 1], eps)
        right = rdp_open(pts[max_i:], eps)
        return left[:-1] + right
    return [pts[0], pts[-1]]


def simplify_closed_polygon(pts, eps):
    n = len(pts)
    i0 = min(range(n), key=lambda i: (pts[i][0] + pts[i][1]))
    p0 = pts[i0]
    i1 = max(range(n), key=lambda i: math.hypot(pts[i][0] - p0[0], pts[i][1] - p0[1]))
    if i0 == i1:
        return pts
    if i0 > i1:
        i0, i1 = i1, i0
    half1 = pts[i0 : i1 + 1]
    half2 = pts[i1:] + pts[: i0 + 1]
    s1 = rdp_open(half1, eps)
    s2 = rdp_open(half2, eps)
    return s1[:-1] + s2[:-1]


# ============================================================================
# 3. RENDER GLYPH IN EACH FONT FAMILY STYLE
# ============================================================================

def build_glyph_for_font(ch, font_spec):
    if ch in (" ", "\u00A0"):
        return font_spec["space_adv"], []

    is_mono = font_spec.get("monospace", True)
    wf = glyph_width_factor(ch, monospace=is_mono)
    adv = int(round(font_spec["advance"] * wf))

    if font_spec["mode"] == "grid16":
        GW, GH = 16, 22
        surf = cairo.ImageSurface(cairo.FORMAT_A8, GW, GH)
        ctx = cairo.Context(surf)
        ctx.set_antialias(cairo.ANTIALIAS_NONE)
        ctx.set_line_cap(cairo.LINE_CAP_SQUARE)
        ctx.set_line_join(cairo.LINE_JOIN_MITER)
        ctx.translate(1.0, 18.0)
        ctx.scale(14.0, -14.0)
        draw_glyph(ctx, ch, 1.0, font_spec["style"])
        buf = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((GH, surf.get_stride()))[:, :GW]
        mask = np.flipud(buf > 96)
        contours = extract_contours_from_mask(
            mask,
            x_scale=38.0,
            y_scale=48.0,
            x_off=16.0,
            y_off=-4.0 * 48.0,
            chamfer=font_spec.get("chamfer", 6.0),
            simplify_eps=0.0,
            curve_smooth=False,
        )
        return adv, contours

    else:
        # Isotropic scale so stem thickness stays identical across narrow and wide letters
        RW, RH = 240, 240
        surf = cairo.ImageSurface(cairo.FORMAT_A8, RW, RH)
        ctx = cairo.Context(surf)
        ctx.set_line_cap(font_spec["style"].get("cap", cairo.LINE_CAP_BUTT))
        ctx.set_line_join(font_spec["style"].get("join", cairo.LINE_JOIN_MITER))
        unit_px = 144.0
        base_row = 188.0
        ctx.translate(16.0, base_row)
        ctx.scale(unit_px, -unit_px)
        draw_glyph(ctx, ch, wf, font_spec["style"])
        buf = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((RH, surf.get_stride()))[:, :RW]
        mask = np.flipud(buf > 120)

        # Isotropic mapping: 1.0 in y -> 700 font units, 1.0 in x -> base_usable_w font units
        lsb = font_spec.get("lsb", 34)
        base_usable_w = font_spec["advance"] - 2 * lsb
        x_scale = base_usable_w / unit_px
        y_scale = 700.0 / unit_px
        x_off = lsb - 16.0 * x_scale
        y_off = -(RH - base_row) * y_scale

        contours = extract_contours_from_mask(
            mask,
            x_scale=x_scale,
            y_scale=y_scale,
            x_off=x_off,
            y_off=y_off,
            chamfer=font_spec.get("chamfer", 0.0),
            simplify_eps=font_spec.get("simplify_eps", 4.5),
            curve_smooth=font_spec.get("curve_smooth", True),
        )
        return adv, contours


# ============================================================================
# 4. PURE-PYTHON BINARY TRUETYPE (.TTF) COMPILER
# ============================================================================

def pack_glyf_entry(contours):
    if not contours:
        return b"", (0, 0, 0, 0)

    end_pts = []
    flags = []
    xs = []
    ys = []
    pt_idx = -1
    for c in contours:
        for x, y, on_curve in c:
            pt_idx += 1
            flags.append(0x01 if on_curve else 0x00)
            xs.append(int(x))
            ys.append(int(y))
        end_pts.append(pt_idx)

    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)

    x_bytes = bytearray()
    y_bytes = bytearray()
    px, py = 0, 0
    for i in range(len(xs)):
        dx = xs[i] - px
        dy = ys[i] - py
        px, py = xs[i], ys[i]
        flag = flags[i]

        if dx == 0:
            flag |= 0x10
        elif -255 <= dx <= 255:
            flag |= 0x02 | (0x10 if dx > 0 else 0)
            x_bytes.append(abs(dx))
        else:
            x_bytes.extend(struct.pack(">h", dx))

        if dy == 0:
            flag |= 0x20
        elif -255 <= dy <= 255:
            flag |= 0x04 | (0x20 if dy > 0 else 0)
            y_bytes.append(abs(dy))
        else:
            y_bytes.extend(struct.pack(">h", dy))

        flags[i] = flag

    header = struct.pack(">hhhhh", len(contours), xmin, ymin, xmax, ymax)
    end_pts_bin = struct.pack(f">{len(end_pts)}H", *end_pts)
    instr_len = struct.pack(">H", 0)
    flags_bin = bytes(flags)
    body = header + end_pts_bin + instr_len + flags_bin + bytes(x_bytes) + bytes(y_bytes)
    if len(body) % 4 != 0:
        body += b"\x00" * (4 - (len(body) % 4))
    return body, (xmin, ymin, xmax, ymax)


def calc_checksum(data):
    padded = data + b"\x00" * ((4 - len(data) % 4) % 4)
    words = struct.unpack(f">{len(padded) // 4}I", padded)
    return sum(words) & 0xFFFFFFFF


def compile_ttf(font_spec, out_path):
    upm = 1000
    ascender = 820
    descender = -220
    line_gap = 120

    notdef_contours = [
        [(60, 0, True), (60, 700, True), (500, 700, True), (500, 0, True)],
        [(120, 60, True), (440, 60, True), (440, 640, True), (120, 640, True)],
    ]
    glyphs = [(".notdef", None, font_spec["advance"], notdef_contours)]

    for ch in CHARSET:
        adv, contours = build_glyph_for_font(ch, font_spec)
        glyphs.append((ch, ord(ch), adv, contours))

    num_glyphs = len(glyphs)
    glyf_chunks = []
    loca_offsets = [0]
    hmtx_entries = []
    bboxes = []
    max_pts = 0
    max_contours = 0

    for _, _, adv, contours in glyphs:
        g_bin, bbox = pack_glyf_entry(contours)
        glyf_chunks.append(g_bin)
        loca_offsets.append(loca_offsets[-1] + len(g_bin))
        lsb = bbox[0] if contours else 0
        hmtx_entries.append((adv, lsb))
        if contours:
            bboxes.append(bbox)
            max_contours = max(max_contours, len(contours))
            max_pts = max(max_pts, sum(len(c) for c in contours))

    glyf_table = b"".join(glyf_chunks)
    loca_table = struct.pack(f">{len(loca_offsets)}I", *loca_offsets)
    hmtx_table = b"".join(struct.pack(">Hh", max(0, adv), lsb) for adv, lsb in hmtx_entries)

    xmin = min((b[0] for b in bboxes), default=0)
    ymin = min((b[1] for b in bboxes), default=0)
    xmax = max((b[2] for b in bboxes), default=600)
    ymax = max((b[3] for b in bboxes), default=700)
    max_adv = max(adv for adv, _ in hmtx_entries)

    created_ts = int(time.time()) + 2082844800
    head_table = struct.pack(
        ">IIIIHHQQhhhhHHhhh",
        0x00010000,
        0x00010000,
        0,
        0x5F0F3CF5,
        0x000B,
        upm,
        created_ts,
        created_ts,
        xmin, ymin, xmax, ymax,
        0,
        8,
        2,
        1,
        0,
    )

    hhea_table = struct.pack(
        ">IhhhHhhhhhhhhhhhH",
        0x00010000,
        ascender,
        descender,
        line_gap,
        max_adv,
        xmin,
        xmin,
        xmax,
        1, 0, 0,
        0, 0, 0, 0,
        0,
        num_glyphs,
    )

    maxp_table = struct.pack(
        ">IHHHHHHHHHHHHHH",
        0x00010000,
        num_glyphs,
        max_pts,
        max_contours,
        0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0,
    )

    code_to_gid = {code: gid for gid, (_, code, _, _) in enumerate(glyphs) if code is not None}
    sorted_codes = sorted(code_to_gid.keys())
    segs = []
    for c in sorted_codes:
        gid = code_to_gid[c]
        delta = (gid - c) & 0xFFFF
        if segs and segs[-1][1] + 1 == c and segs[-1][2] == delta:
            segs[-1] = (segs[-1][0], c, delta)
        else:
            segs.append((c, c, delta))
    segs.append((0xFFFF, 0xFFFF, 1))

    seg_count = len(segs)
    search_range = 2 * (1 << int(math.log2(seg_count)))
    entry_selector = int(math.log2(search_range // 2))
    range_shift = 2 * seg_count - search_range

    end_codes = struct.pack(f">{seg_count}H", *(s[1] for s in segs))
    start_codes = struct.pack(f">{seg_count}H", *(s[0] for s in segs))
    id_deltas = struct.pack(f">{seg_count}H", *(s[2] for s in segs))
    id_range_offsets = struct.pack(f">{seg_count}H", *([0] * seg_count))
    sub_body = (
        struct.pack(">HHHH", seg_count * 2, search_range, entry_selector, range_shift)
        + end_codes
        + b"\x00\x00"
        + start_codes
        + id_deltas
        + id_range_offsets
    )
    subtable = struct.pack(">HHH", 4, len(sub_body) + 6, 0) + sub_body
    cmap_table = (
        struct.pack(">HH", 0, 2)
        + struct.pack(">HHI", 0, 3, 20)
        + struct.pack(">HHI", 3, 1, 20)
        + subtable
    )

    avg_width = int(sum(adv for adv, _ in hmtx_entries) / len(hmtx_entries))
    panose = bytes([2, 0, 5, 9 if font_spec.get("monospace", True) else 3, 0, 0, 0, 0, 0, 0])
    os2_table = struct.pack(
        ">HhHHHhhhhhhhhhhh10sIIII4sHHHhhhHHIIhhHHH",
        4,
        avg_width,
        font_spec.get("weight", 400),
        5,
        0,
        650, 600, 0, -140,
        650, 600, 0, 350,
        50, 300,
        0,
        panose,
        0x00000083, 0x00002000, 0, 0,
        b"SHAD",
        0x0040,
        min(sorted_codes),
        max(sorted_codes),
        ascender,
        descender,
        line_gap,
        ascender,
        abs(descender),
        1, 1,
        490,
        700,
        0, 0, 2,
    )

    family = font_spec["family"]
    subfamily = font_spec.get("subfamily", "Regular")
    full_name = f"{family} {subfamily}" if subfamily != "Regular" else family
    ps_name = font_spec["ps_name"]
    records_src = [
        (0, "Copyright 2026 SHAAD! — Attention Is All You Need."),
        (1, family),
        (2, subfamily),
        (3, f"1.000;SHAD;{ps_name}"),
        (4, full_name),
        (5, "Version 1.000"),
        (6, ps_name),
    ]
    name_recs = []
    str_pool = bytearray()
    for name_id, text_val in records_src:
        b_utf16 = text_val.encode("utf-16-be")
        offset = len(str_pool)
        str_pool.extend(b_utf16)
        name_recs.append(struct.pack(">HHHHHH", 3, 1, 0x0409, name_id, len(b_utf16), offset))
    name_header = struct.pack(">HHH", 0, len(name_recs), 6 + 12 * len(name_recs))
    name_table = name_header + b"".join(name_recs) + bytes(str_pool)

    post_table = struct.pack(
        ">IIhhIIIII",
        0x00030000,
        0,
        -100,
        50,
        1 if font_spec.get("monospace", True) else 0,
        0, 0, 0, 0,
    )

    tables = {
        b"OS/2": os2_table,
        b"cmap": cmap_table,
        b"glyf": glyf_table,
        b"head": head_table,
        b"hhea": hhea_table,
        b"hmtx": hmtx_table,
        b"loca": loca_table,
        b"maxp": maxp_table,
        b"name": name_table,
        b"post": post_table,
    }

    sorted_tags = sorted(tables.keys())
    num_tables = len(sorted_tags)
    sr = 16 * (1 << int(math.log2(num_tables)))
    es = int(math.log2(sr // 16))
    rs = 16 * num_tables - sr
    sfnt_header = struct.pack(">IHHHH", 0x00010000, num_tables, sr, es, rs)

    dir_entries = []
    body_chunks = []
    curr_offset = 12 + 16 * num_tables
    head_offset = 0

    for tag in sorted_tags:
        raw = tables[tag]
        csum = calc_checksum(raw)
        if tag == b"head":
            head_offset = curr_offset
        dir_entries.append(struct.pack(">4sIII", tag, csum, curr_offset, len(raw)))
        padded = raw + b"\x00" * ((4 - len(raw) % 4) % 4)
        body_chunks.append(padded)
        curr_offset += len(padded)

    font_bytes = bytearray(sfnt_header + b"".join(dir_entries) + b"".join(body_chunks))
    total_csum = calc_checksum(bytes(font_bytes))
    csum_adj = (0xB1B0AFBA - total_csum) & 0xFFFFFFFF
    struct.pack_into(">I", font_bytes, head_offset + 8, csum_adj)

    with open(out_path, "wb") as f:
        f.write(font_bytes)

    subprocess.run(["/usr/bin/woff2_compress", out_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out_path


# ============================================================================
# 5. THE 6 CUSTOM FONTS FOR "ATTENTION IS ALL YOU NEED"
# ============================================================================

FONT_SPECS = [
    {
        "filename": "AIAYN-Monitor16.ttf",
        "family": "AIAYN Monitor 16",
        "ps_name": "AIAYN-Monitor16",
        "role": "Boot Screen · Terminal Prompts · Softmax Logs · CCTV Feeds",
        "mode": "grid16",
        "monospace": True,
        "advance": 640,
        "space_adv": 640,
        "chamfer": 5.0,
        "weight": 500,
        "style": {
            "archetype": "pixel",
            "sw": 0.145,
            "thin": 0.145,
            "xh": 0.72,
            "desc": -0.22,
            "serif": 0.0,
            "mono_bars": True,
            "slashed_zero": True,
            "crossed_seven": True,
            "square_dots": True,
        },
    },
    {
        "filename": "AIAYN-Room4417.ttf",
        "family": "AIAYN Room 4417",
        "ps_name": "AIAYN-Room4417",
        "role": "3D Physical Props · MONITOR Badge · Door Plate 4417 · Classifier · Map",
        "mode": "vector",
        "monospace": True,
        "advance": 620,
        "space_adv": 620,
        "lsb": 42,
        "chamfer": 0.0,
        "simplify_eps": 5.5,
        "curve_smooth": False,
        "weight": 700,
        "style": {
            "archetype": "octagonal",
            "sw": 0.165,
            "thin": 0.155,
            "xh": 0.72,
            "desc": -0.24,
            "serif": 0.0,
            "stencil": True,
            "stencil_gap": 0.075,
            "mono_bars": True,
            "slashed_zero": False,
            "square_dots": True,
            "cap": cairo.LINE_CAP_SQUARE,
            "join": cairo.LINE_JOIN_BEVEL,
        },
    },
    {
        "filename": "AIAYN-HerClub.ttf",
        "family": "AIAYN Her Club",
        "ps_name": "AIAYN-HerClub",
        "role": "Track II 'Her' 1.6m Column · Jukebox Predictions · Neon Display Titles",
        "mode": "vector",
        "monospace": False,
        "advance": 600,
        "space_adv": 280,
        "lsb": 36,
        "chamfer": 0.0,
        "simplify_eps": 3.5,
        "curve_smooth": True,
        "weight": 700,
        "style": {
            "archetype": "deco",
            "sw": 0.19,
            "thin": 0.085,
            "xh": 0.75,
            "desc": -0.24,
            "serif": 0.0,
            "club_slice": True,
            "mono_bars": False,
            "slashed_zero": False,
            "square_dots": True,
            "cap": cairo.LINE_CAP_BUTT,
            "join": cairo.LINE_JOIN_MITER,
        },
    },
    {
        "filename": "AIAYN-Dovecote.ttf",
        "family": "AIAYN Dovecote",
        "ps_name": "AIAYN-Dovecote",
        "role": "Track III Dovecote Letter Pad · Worn Index Ferrule Typewriter",
        "mode": "vector",
        "monospace": True,
        "advance": 600,
        "space_adv": 600,
        "lsb": 40,
        "chamfer": 0.0,
        "simplify_eps": 3.5,
        "curve_smooth": True,
        "weight": 400,
        "style": {
            "archetype": "typewriter",
            "sw": 0.115,
            "thin": 0.105,
            "xh": 0.68,
            "desc": -0.26,
            "serif": 0.135,
            "naive": 0.18,
            "seed": 1204,
            "mono_bars": True,
            "slashed_zero": False,
            "square_dots": False,
            "cap": cairo.LINE_CAP_ROUND,
            "join": cairo.LINE_JOIN_ROUND,
        },
    },
    {
        "filename": "AIAYN-TwentySeven.ttf",
        "family": "AIAYN TwentySeven",
        "ps_name": "AIAYN-TwentySeven",
        "role": "Subtitles & Lyrics (4:3 + 9:16 Reels) · Track I Memorial Credit Roll",
        "mode": "vector",
        "monospace": False,
        "advance": 570,
        "space_adv": 250,
        "lsb": 34,
        "chamfer": 4.0,
        "simplify_eps": 3.2,
        "curve_smooth": True,
        "weight": 500,
        "style": {
            "archetype": "subtitle",
            "sw": 0.138,
            "thin": 0.122,
            "xh": 0.72,
            "desc": -0.25,
            "serif": 0.0,
            "mono_bars": False,
            "slashed_zero": False,
            "square_dots": True,
            "cap": cairo.LINE_CAP_BUTT,
            "join": cairo.LINE_JOIN_ROUND,
        },
    },
    {
        "filename": "AIAYN-Crayon4417.ttf",
        "family": "AIAYN Crayon 4417",
        "ps_name": "AIAYN-Crayon4417",
        "role": "Track I Classroom Drawings · GOOD JOB! Banner · Naive Hand Experiments",
        "mode": "vector",
        "monospace": False,
        "advance": 600,
        "space_adv": 280,
        "lsb": 38,
        "chamfer": 0.0,
        "simplify_eps": 5.0,
        "curve_smooth": False,
        "weight": 600,
        "style": {
            "archetype": "crayon",
            "sw": 0.15,
            "thin": 0.14,
            "xh": 0.68,
            "desc": -0.26,
            "serif": 0.0,
            "naive": 0.95,
            "seed": 34,
            "mono_bars": False,
            "slashed_zero": False,
            "square_dots": False,
            "cap": cairo.LINE_CAP_ROUND,
            "join": cairo.LINE_JOIN_ROUND,
        },
    },
]


def main():
    for spec in FONT_SPECS:
        ttf_path = os.path.join(DIST, spec["filename"])
        compile_ttf(spec, ttf_path)
        woff2_path = ttf_path.replace(".ttf", ".woff2")
        print(
            f"BUILT {spec['filename']:<24} "
            f"TTF: {os.path.getsize(ttf_path) // 1024:>2} KB | "
            f"WOFF2: {os.path.getsize(woff2_path) // 1024:>2} KB | "
            f"{spec['role']}"
        )


if __name__ == "__main__":
    main()
