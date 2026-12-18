#!/usr/bin/env python3
"""Generate clean, editorial glassmorphic + 3D isometric SVG cards for RioSudrajat's GitHub Profile.

Design system:
- Color identity inspired by Asah led by Dicoding:
    Warm Ivory (#FFF4DA), Asah Royal Cobalt (#0052D5), Midnight Navy Ink (#1C1C2E)
- Surface craft: Frosted glassmorphism (soft ambient light refraction + crisp specular rims)
- Editorial layout discipline inspired by AviVashishta29:
    Instrument Serif + Geist + Geist Mono, baked-in 12px grid gutters, ZERO pill/badge slop
- 3D Visuals: True 30-degree mathematical isometric 3D architectural sculptures

Run with `STATIC=1 python3 scripts/generate_assets.py` to freeze entrance animations for preview.
"""

from __future__ import annotations

import base64
import datetime
import json
import math
import os
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
FONTS_DIR = ROOT / "fonts"
DATA_FILE = ROOT / "data" / "contributions.json"

COS30 = math.cos(math.radians(30))
SIN30 = 0.5

W = 880  # GitHub profile README content column at 100%
GAP = 12
BOTTOM = 12

SERIF = "'Instrument Serif', Georgia, serif"
SANS = "Geist, system-ui, -apple-system, 'Segoe UI', sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

FONT_FILES = {
    "serif": ("Instrument Serif", "normal", 400, "serif-400.woff"),
    "serif-i": ("Instrument Serif", "italic", 400, "serif-italic.woff"),
    "sans": ("Geist", "normal", 400, "geist-400.woff"),
    "sans-b": ("Geist", "normal", 600, "geist-600.woff"),
    "mono": ("Geist Mono", "normal", 400, "geistmono-400.woff"),
}

_FONT_CACHE: dict[str, str] = {}


def font_css(keys: list[str]) -> str:
    rules = []
    for key in keys:
        if key not in _FONT_CACHE:
            fam, style, weight, fn = FONT_FILES[key]
            b64 = base64.b64encode((FONTS_DIR / fn).read_bytes()).decode("ascii")
            _FONT_CACHE[key] = (
                f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
                f"src:url(data:font/woff;base64,{b64}) format('woff')}}"
            )
        rules.append(_FONT_CACHE[key])
    return "".join(rules)


# ---- Asah Color System (Light = Warm Ivory Glass, Dark = Midnight Obsidian Glass) ----
THEMES = {
    "light": {
        # Ambient base canvas (Asah Warm Ivory #FFF4DA)
        "base_a": "#fff8e8",
        "base_b": "#fff3d6",
        # Frosted glass panel fill
        "glass_fill": "#ffffff",
        "glass_op": "0.66",
        "glass_fill_2": "#fffdf7",
        "glass_op_2": "0.52",
        # Specular glass borders
        "rim_hi": "#ffffff",
        "rim_hi_op": "0.95",
        "rim_mid": "#0052d5",
        "rim_mid_op": "0.14",
        "rim_lo": "#1c1c2e",
        "rim_lo_op": "0.10",
        "inner_glow": "#ffffff",
        "inner_glow_op": "0.85",
        # Ambient blurred orbs behind frosted glass
        "orb_blue": "#0052d5",
        "orb_blue_op": "0.14",
        "orb_warm": "#f4c469",
        "orb_warm_op": "0.26",
        "orb_soft": "#6da2ff",
        "orb_soft_op": "0.14",
        # Typography (Asah Midnight Ink #1C1C2E & Royal Cobalt #0052D5)
        "ink": "#1c1c2e",
        "ink_soft": "#464860",
        "muted": "#72758e",
        "accent": "#0052d5",
        "accent_soft": "#2c72f0",
        "rule": "#1c1c2e",
        "rule_op": "0.10",
        "grid_color": "#0052d5",
        "grid_op": "0.12",
        "shadow_color": "#1c1c2e",
        "shadow_op": "0.10",
        # Section titles directly on GitHub Light (#ffffff)
        "page_fg": "#1c1c2e",
        "page_accent": "#0052d5",
        # 3D Isometric Architectural Palettes (top, left, right, edge)
        "slab_base": ("#3a3e5c", "#252840", "#17192b", "#64698c"),
        "slab_cobalt": ("#3b7dff", "#0052d5", "#0039a6", "#bfdbfe"),
        "slab_ivory": ("#fffcf3", "#efe5cd", "#d8ccb0", "#ffffff"),
        "core_crystal": ("#6da2ff", "#0052d5", "#1c1c2e", "#eff6ff"),
        "wire_color": "#0052d5",
        # Heatmap 6-level Asah Royal Cobalt ramp (empty -> peak)
        "heatmap_ramp": ["#ebe2cc", "#c7dafd", "#8ab4fb", "#3b7dff", "#0052d5", "#003594"],
        # Three Editorial Pillar Tiles (Asah Signature Triad)
        "tile_1_bg": "#0052d5",
        "tile_1_orb": "#6da2ff",
        "tile_1_fg": "#fffcf5",
        "tile_1_rim": "#ffffff",
        "tile_2_bg": "#1c1c2e",
        "tile_2_orb": "#0052d5",
        "tile_2_fg": "#fff7e2",
        "tile_2_rim": "#fff4da",
        "tile_3_bg": "#fff4da",
        "tile_3_orb": "#0052d5",
        "tile_3_fg": "#1c1c2e",
        "tile_3_rim": "#ffffff",
    },
    "dark": {
        # Ambient Midnight Asah Glass canvas (blends cleanly with GitHub Dark #0d1117)
        "base_a": "#111422",
        "base_b": "#0d101c",
        # Frosted dark glass panel fill
        "glass_fill": "#ffffff",
        "glass_op": "0.055",
        "glass_fill_2": "#fff4da",
        "glass_op_2": "0.035",
        # Specular glass borders (subtle warm ivory catch + cobalt tint)
        "rim_hi": "#fff4da",
        "rim_hi_op": "0.24",
        "rim_mid": "#3b82f6",
        "rim_mid_op": "0.20",
        "rim_lo": "#ffffff",
        "rim_lo_op": "0.07",
        "inner_glow": "#fff4da",
        "inner_glow_op": "0.16",
        # Ambient blurred orbs behind dark frosted glass
        "orb_blue": "#0052d5",
        "orb_blue_op": "0.34",
        "orb_warm": "#fff4da",
        "orb_warm_op": "0.10",
        "orb_soft": "#3b82f6",
        "orb_soft_op": "0.18",
        # Typography (Warm Asah Ivory ink + luminous Cobalt accent)
        "ink": "#faf5e8",
        "ink_soft": "#bec2d6",
        "muted": "#8287a3",
        "accent": "#5b9aff",
        "accent_soft": "#8bb8ff",
        "rule": "#fff4da",
        "rule_op": "0.11",
        "grid_color": "#5b9aff",
        "grid_op": "0.14",
        "shadow_color": "#04060d",
        "shadow_op": "0.52",
        # Section titles directly on GitHub Dark (#0d1117)
        "page_fg": "#faf5e8",
        "page_accent": "#5b9aff",
        # 3D Isometric Architectural Palettes (top, left, right, edge)
        "slab_base": ("#2f3450", "#1e2238", "#121526", "#585f87"),
        "slab_cobalt": ("#4b8bff", "#0052d5", "#003599", "#bfdbfe"),
        "slab_ivory": ("#fff6e0", "#d8ccb0", "#a89d85", "#fffcf5"),
        "core_crystal": ("#7ab2ff", "#0052d5", "#1c2340", "#eff6ff"),
        "wire_color": "#5b9aff",
        # Heatmap 6-level Midnight Asah Royal Cobalt ramp (empty -> peak)
        "heatmap_ramp": ["#1e2338", "#0f2860", "#0b41a6", "#0052d5", "#4b8bff", "#8bb8ff"],
        # Three Editorial Pillar Tiles (Asah Midnight Triad)
        "tile_1_bg": "#0047bd",
        "tile_1_orb": "#6da2ff",
        "tile_1_fg": "#fffcf5",
        "tile_1_rim": "#93c5fd",
        "tile_2_bg": "#181b2e",
        "tile_2_orb": "#0052d5",
        "tile_2_fg": "#faf5e8",
        "tile_2_rim": "#fff4da",
        "tile_3_bg": "#232129",
        "tile_3_orb": "#fff4da",
        "tile_3_fg": "#fff4da",
        "tile_3_rim": "#fff4da",
    },
}

BASE_CSS = """
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes pop{0%{opacity:0;transform:scale(.35)}70%{opacity:1;transform:scale(1.12)}100%{opacity:1;transform:none}}
@keyframes floatTop{0%,100%{transform:translateY(0px)}50%{transform:translateY(-6px)}}
@keyframes floatMid{0%,100%{transform:translateY(0px)}50%{transform:translateY(-4px)}}
@keyframes floatCore{0%,100%{transform:translateY(0px)}50%{transform:translateY(-9px)}}
@keyframes floatMini{0%,100%{transform:translateY(0px)}50%{transform:translateY(-4px)}}
@keyframes nudge{0%,100%{transform:none}50%{transform:translateX(3px)}}
@keyframes nudgeup{0%,100%{transform:none}50%{transform:translate(2.5px,-2.5px)}}
@keyframes sheen{0%{transform:translateX(-280px) skewX(-20deg)}24%,100%{transform:translateX(460px) skewX(-20deg)}}
.r{opacity:0;animation:rise .75s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box}
.f{opacity:0;animation:fade .85s ease-out both}
.p{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .38s ease-out both}
.t-mid{animation:floatMid 5.8s ease-in-out infinite}
.t-top{animation:floatTop 4.9s ease-in-out infinite}
.t-core{animation:floatCore 4.3s ease-in-out infinite}
.t-mini{animation:floatMini 4.8s ease-in-out infinite}
.n{transform-box:fill-box;animation:nudge 2.1s ease-in-out infinite}
.nu{transform-box:fill-box;animation:nudgeup 2.1s ease-in-out infinite}
.sh{animation:sheen 6.5s ease-in-out infinite}
@media (prefers-reduced-motion: reduce){
  .r,.f,.p,.t-mid,.t-top,.t-core,.t-mini,.n,.nu,.sh{animation:none!important;opacity:1!important;transform:none!important}
  .sh{display:none}
}
"""


def d(sec: float) -> str:
    return f'style="animation-delay:{sec:.2f}s"'


def iso(x: float, y: float, z: float, ox: float, oy: float, scale: float) -> tuple[float, float]:
    px = ox + (x - y) * COS30 * scale
    py = oy + (x + y) * SIN30 * scale - z * scale
    return (round(px, 2), round(py, 2))


def pts_str(points: list[tuple[float, float]]) -> str:
    return " ".join(f"{x},{y}" for x, y in points)


def iso_box(
    x: float,
    y: float,
    z: float,
    dx: float,
    dy: float,
    dz: float,
    ox: float,
    oy: float,
    scale: float,
    palette: tuple[str, str, str, str],
    opacity: float = 1.0,
    stroke_width: float = 0.8,
) -> str:
    top_c, left_c, right_c, edge_c = palette
    t0 = iso(x, y, z + dz, ox, oy, scale)
    t1 = iso(x + dx, y, z + dz, ox, oy, scale)
    t2 = iso(x + dx, y + dy, z + dz, ox, oy, scale)
    t3 = iso(x, y + dy, z + dz, ox, oy, scale)
    b1 = iso(x + dx, y, z, ox, oy, scale)
    b2 = iso(x + dx, y + dy, z, ox, oy, scale)
    b3 = iso(x, y + dy, z, ox, oy, scale)
    op = f' opacity="{opacity}"' if opacity < 1.0 else ""
    return (
        f'<g{op}>'
        f'<polygon points="{pts_str([t0, t1, t2, t3])}" fill="{top_c}" stroke="{edge_c}" stroke-width="{stroke_width}" stroke-linejoin="round"/>'
        f'<polygon points="{pts_str([t3, t2, b2, b3])}" fill="{left_c}" stroke="{edge_c}" stroke-opacity="0.52" stroke-width="{stroke_width}" stroke-linejoin="round"/>'
        f'<polygon points="{pts_str([t1, t2, b2, b1])}" fill="{right_c}" stroke="{edge_c}" stroke-opacity="0.38" stroke-width="{stroke_width}" stroke-linejoin="round"/>'
        f'<polyline points="{pts_str([t3, t2, t1])}" fill="none" stroke="{edge_c}" stroke-opacity="0.88" stroke-width="{stroke_width * 1.15}" stroke-linecap="round"/>'
        f'<line x1="{t2[0]}" y1="{t2[1]}" x2="{b2[0]}" y2="{b2[1]}" stroke="{edge_c}" stroke-opacity="0.55" stroke-width="{stroke_width}"/>'
        f'</g>'
    )


def iso_wire_box(
    x: float,
    y: float,
    z: float,
    dx: float,
    dy: float,
    dz: float,
    ox: float,
    oy: float,
    scale: float,
    stroke: str,
    stroke_width: float = 0.95,
    opacity: float = 0.72,
    dash: str = "3 2",
) -> str:
    p = {
        (ix, iy, iz): iso(x + ix * dx, y + iy * dy, z + iz * dz, ox, oy, scale)
        for ix in (0, 1)
        for iy in (0, 1)
        for iz in (0, 1)
    }
    edges = [
        ((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0)), ((0, 0, 0), (0, 0, 1)),
        ((1, 0, 0), (1, 1, 0)), ((0, 1, 0), (1, 1, 0)), ((1, 0, 0), (1, 0, 1)),
        ((0, 1, 0), (0, 1, 1)), ((1, 1, 0), (1, 1, 1)), ((0, 0, 1), (1, 0, 1)),
        ((0, 0, 1), (0, 1, 1)), ((1, 0, 1), (1, 1, 1)), ((0, 1, 1), (1, 1, 1)),
    ]
    out = []
    for a, b in edges:
        is_back = a == (0, 0, 0) or b == (0, 0, 0)
        lo = round(opacity * (0.35 if is_back else 1.0), 2)
        pa, pb = p[a], p[b]
        out.append(
            f'<line x1="{pa[0]}" y1="{pa[1]}" x2="{pb[0]}" y2="{pb[1]}" '
            f'stroke="{stroke}" stroke-opacity="{lo}" stroke-width="{stroke_width}" stroke-dasharray="{dash}"/>'
        )
    return "<g>" + "".join(out) + "</g>"


def iso_grid(
    nx: int,
    ny: int,
    z: float,
    ox: float,
    oy: float,
    scale: float,
    color: str,
    opacity: float,
    x0: float = 0.0,
    y0: float = 0.0,
) -> str:
    lines = []
    for i in range(nx + 1):
        a = iso(x0 + i, y0, z, ox, oy, scale)
        b = iso(x0 + i, y0 + ny, z, ox, oy, scale)
        lines.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{color}" stroke-opacity="{opacity}" stroke-width="0.85"/>')
    for j in range(ny + 1):
        a = iso(x0, y0 + j, z, ox, oy, scale)
        b = iso(x0 + nx, y0 + j, z, ox, oy, scale)
        lines.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{color}" stroke-opacity="{opacity}" stroke-width="0.85"/>')
    return "<g>" + "".join(lines) + "</g>"


def wrap_svg(
    w: float,
    h: float,
    body: str,
    fonts: list[str],
    label: str,
    left: float = 0,
    right: float = 0,
    bottom: float = BOTTOM,
) -> str:
    """Wrap card of size w x h inside a transparent padded canvas so GitHub rows tile cleanly."""
    if left:
        body = f'<g transform="translate({left:.3f} 0)">{body}</g>'
    tw, th = w + left + right, h + bottom
    css = font_css(fonts) + BASE_CSS
    if os.environ.get("STATIC"):
        css += ".r,.f,.p{animation:none!important;opacity:1!important;transform:none!important}.sh{display:none}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw:.3f}" height="{th}" '
        f'viewBox="0 0 {tw:.3f} {th}" role="img" aria-label="{escape(label)}">'
        f'<title>{escape(label)}</title><style>{css}</style>{body}</svg>'
    )


def glass_surface_defs(uid: str, w: float, h: float, rx: int, t: dict) -> str:
    """Shared frosted glassmorphism defs: ambient base gradient, soft blur filter, specular border."""
    return f"""
    <linearGradient id="base-{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['base_a']}"/>
      <stop offset="100%" stop-color="{t['base_b']}"/>
    </linearGradient>
    <linearGradient id="glass-{uid}" x1="0" y1="0" x2="0.8" y2="1">
      <stop offset="0%" stop-color="{t['glass_fill']}" stop-opacity="{t['glass_op']}"/>
      <stop offset="100%" stop-color="{t['glass_fill_2']}" stop-opacity="{t['glass_op_2']}"/>
    </linearGradient>
    <linearGradient id="rim-{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['rim_hi']}" stop-opacity="{t['rim_hi_op']}"/>
      <stop offset="48%" stop-color="{t['rim_mid']}" stop-opacity="{t['rim_mid_op']}"/>
      <stop offset="100%" stop-color="{t['rim_lo']}" stop-opacity="{t['rim_lo_op']}"/>
    </linearGradient>
    <linearGradient id="topspec-{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['inner_glow']}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{t['inner_glow']}" stop-opacity="{t['inner_glow_op']}"/>
      <stop offset="78%" stop-color="{t['inner_glow']}" stop-opacity="{t['inner_glow_op']}"/>
      <stop offset="100%" stop-color="{t['inner_glow']}" stop-opacity="0"/>
    </linearGradient>
    <filter id="blur-{uid}" x="-35%" y="-35%" width="170%" height="170%">
      <feGaussianBlur stdDeviation="44"/>
    </filter>
    <clipPath id="clip-{uid}">
      <rect x="0.75" y="0.75" width="{w - 1.5:.2f}" height="{h - 1.5:.2f}" rx="{rx}"/>
    </clipPath>
    """


def glass_card_shell(uid: str, w: float, h: float, rx: int, t: dict, orbs_svg: str, inner_svg: str) -> str:
    return f"""
    <g clip-path="url(#clip-{uid})">
      <rect width="{w:.2f}" height="{h:.2f}" fill="url(#base-{uid})"/>
      <g filter="url(#blur-{uid})">{orbs_svg}</g>
      <rect width="{w:.2f}" height="{h:.2f}" fill="url(#glass-{uid})"/>
      <line x1="{rx}" y1="1.5" x2="{w - rx:.2f}" y2="1.5" stroke="url(#topspec-{uid})" stroke-width="1"/>
      {inner_svg}
    </g>
    <rect x="0.75" y="0.75" width="{w - 1.5:.2f}" height="{h - 1.5:.2f}" rx="{rx}" fill="none" stroke="url(#rim-{uid})" stroke-width="1.25"/>
    """


# ---- 1. HERO CARD (880 x 376) ----
def generate_hero(mode: str) -> str:
    t = THEMES[mode]
    h = 376
    uid = f"hero-{mode}"

    # True 30-degree Isometric 3D Architectural Stack on Right Side
    ox, oy, sc = 674.0, 250.0, 32.0
    sh = [
        iso(-0.12, -0.12, -0.05, ox, oy, sc),
        iso(3.32, -0.12, -0.05, ox, oy, sc),
        iso(3.32, 3.32, -0.05, ox, oy, sc),
        iso(-0.12, 3.32, -0.05, ox, oy, sc),
    ]
    floor_grid = iso_grid(4, 4, -0.05, ox, oy, sc, t["grid_color"], opacity=float(t["grid_op"]), x0=-0.4, y0=-0.4)

    rails = "".join(
        f'<line x1="{iso(rx, ry, 0.44, ox, oy, sc)[0]}" y1="{iso(rx, ry, 0.44, ox, oy, sc)[1]}" '
        f'x2="{iso(rx, ry, 3.7, ox, oy, sc)[0]}" y2="{iso(rx, ry, 3.7, ox, oy, sc)[1]}" '
        f'stroke="{t["accent"]}" stroke-opacity="0.24" stroke-width="0.9" stroke-dasharray="2.5 4"/>'
        for rx, ry in [(0.18, 0.18), (3.02, 0.18), (0.18, 3.02), (3.02, 3.02)]
    )

    # Layer 1: Midnight Slate Systems Slab
    slab1 = iso_box(0.0, 0.0, 0.0, 3.2, 3.2, 0.42, ox, oy, sc, t["slab_base"], opacity=0.96)
    base_nodes = (
        iso_box(0.4, 0.45, 0.42, 0.54, 0.54, 0.22, ox, oy, sc, t["slab_cobalt"], opacity=0.92, stroke_width=0.6)
        + iso_box(1.15, 0.45, 0.42, 0.54, 0.54, 0.30, ox, oy, sc, t["slab_ivory"], opacity=0.90, stroke_width=0.6)
        + iso_box(2.15, 2.05, 0.42, 0.62, 0.62, 0.20, ox, oy, sc, t["slab_cobalt"], opacity=0.88, stroke_width=0.6)
    )

    # Layer 2: Asah Royal Cobalt Translucent Glass AI Slab
    slab2 = iso_box(0.16, 0.16, 1.32, 2.88, 2.88, 0.36, ox, oy, sc, t["slab_cobalt"], opacity=0.84)
    nn_pts = [
        iso(0.68, 0.78, 1.69, ox, oy, sc),
        iso(1.60, 0.68, 1.69, ox, oy, sc),
        iso(2.42, 1.18, 1.69, ox, oy, sc),
        iso(1.06, 1.96, 1.69, ox, oy, sc),
        iso(2.14, 2.22, 1.69, ox, oy, sc),
    ]
    nn_svg = "".join(
        f'<line x1="{nn_pts[a][0]}" y1="{nn_pts[a][1]}" x2="{nn_pts[b][0]}" y2="{nn_pts[b][1]}" '
        f'stroke="#fffcf5" stroke-opacity="0.72" stroke-width="1.05"/>'
        for a, b in [(0, 1), (1, 2), (0, 3), (1, 3), (1, 4), (2, 4), (3, 4)]
    ) + "".join(
        f'<circle cx="{px}" cy="{py}" r="2.3" fill="#fffcf5"/>'
        for px, py in nn_pts
    )

    # Layer 3: Frosted Warm Ivory Glass Product Slab
    slab3 = iso_box(0.32, 0.32, 2.54, 2.56, 2.56, 0.32, ox, oy, sc, t["slab_ivory"], opacity=0.88)
    ui_stroke = "#0052d5"
    ui_a = [iso(0.58, 0.62, 2.87, ox, oy, sc), iso(1.46, 0.62, 2.87, ox, oy, sc), iso(1.46, 2.46, 2.87, ox, oy, sc), iso(0.58, 2.46, 2.87, ox, oy, sc)]
    ui_b = [iso(1.66, 0.62, 2.87, ox, oy, sc), iso(2.58, 0.62, 2.87, ox, oy, sc), iso(2.58, 1.48, 2.87, ox, oy, sc), iso(1.66, 1.48, 2.87, ox, oy, sc)]
    ui_c = [iso(1.66, 1.66, 2.87, ox, oy, sc), iso(2.58, 1.66, 2.87, ox, oy, sc), iso(2.58, 2.46, 2.87, ox, oy, sc), iso(1.66, 2.46, 2.87, ox, oy, sc)]
    ui_etch = (
        f'<polygon points="{pts_str(ui_a)}" fill="{ui_stroke}" fill-opacity="0.10" stroke="{ui_stroke}" stroke-opacity="0.55" stroke-width="0.9"/>'
        f'<polygon points="{pts_str(ui_b)}" fill="{ui_stroke}" fill-opacity="0.07" stroke="{ui_stroke}" stroke-opacity="0.45" stroke-width="0.9"/>'
        f'<polygon points="{pts_str(ui_c)}" fill="{ui_stroke}" fill-opacity="0.14" stroke="{ui_stroke}" stroke-opacity="0.60" stroke-width="0.9"/>'
    )

    # Crowning Floating Cobalt Crystal Prism + Outer Glass Wireframe
    core_wire = iso_wire_box(0.96, 0.96, 3.42, 1.28, 1.28, 1.28, ox, oy, sc, t["wire_color"], stroke_width=0.9, opacity=0.52)
    core_cube = iso_box(1.20, 1.20, 3.66, 0.80, 0.80, 0.80, ox, oy, sc, t["core_crystal"], opacity=0.94, stroke_width=0.95)

    # Ambient light orbs (frosted glass backdrop)
    orbs = (
        f'<circle cx="695" cy="170" r="155" fill="{t["orb_blue"]}" fill-opacity="{t["orb_blue_op"]}"/>'
        f'<circle cx="170" cy="70" r="160" fill="{t["orb_warm"]}" fill-opacity="{t["orb_warm_op"]}"/>'
        f'<circle cx="520" cy="310" r="120" fill="{t["orb_soft"]}" fill-opacity="{t["orb_soft_op"]}"/>'
    )

    inner = f"""
    <!-- Right Column: 3D Isometric Glass Stack (Clean, Zero Clutter) -->
    <g>
      {floor_grid}
      <polygon points="{pts_str(sh)}" fill="{t['shadow_color']}" fill-opacity="{t['shadow_op']}"/>
      {rails}
      <g>{slab1}{base_nodes}</g>
      <g class="t-mid">{slab2}{nn_svg}</g>
      <g class="t-top">{slab3}{ui_etch}</g>
      <g class="t-core">{core_wire}{core_cube}</g>
    </g>

    <!-- Left Column: Editorial Typography (AviVashishta29 Cleanliness, ZERO Pills) -->
    <g class="f" {d(0.0)}>
      <rect x="48" y="46" width="8" height="8" rx="2" fill="{t['accent']}"/>
      <text x="66" y="54" font-family="{MONO}" font-size="11.5" letter-spacing="1.1" fill="{t['muted']}">INDONESIA  ·  FULL-STACK &amp; AI ENGINEER</text>
    </g>

    <text class="r" {d(0.12)} x="45" y="162" font-family="{SERIF}" font-size="98" letter-spacing="-2.2" fill="{t['ink']}">Rio</text>
    <text class="r" {d(0.24)} x="45" y="246" font-family="{SERIF}" font-style="italic" font-size="98" letter-spacing="-2.2" fill="url(#shine-{uid})">Sudrajat</text>

    <g class="r" {d(0.42)} font-family="{SANS}" font-size="16.5" fill="{t['ink_soft']}">
      <text x="48" y="290">Building production web products &amp; AI systems — from</text>
      <text x="48" y="314">forensic DRM and LLM co-pilots to Solana DePIN.</text>
    </g>

    <g class="f" {d(0.58)}>
      <text x="48" y="350" font-family="{MONO}" font-size="12.5" fill="{t['ink']}">anzabook.my.id</text>
      <text class="nu" x="164" y="350" font-family="{MONO}" font-size="12.5" fill="{t['accent']}">&#8599;</text>
    </g>
    """

    defs = (
        glass_surface_defs(uid, W, h, 16, t)
        + f"""
        <linearGradient id="shine-{uid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="540" y2="0">
          <stop offset="0" stop-color="{t['ink']}"/>
          <stop offset=".42" stop-color="{t['ink']}"/>
          <stop offset=".50" stop-color="{t['accent']}"/>
          <stop offset=".58" stop-color="{t['ink']}"/>
          <stop offset="1" stop-color="{t['ink']}"/>
          <animateTransform attributeName="gradientTransform" type="translate" values="-540 0;540 0;540 0"
            keyTimes="0;.46;1" dur="7.5s" begin="1.4s" repeatCount="indefinite"/>
        </linearGradient>
        """
    )

    body = f"<defs>{defs}</defs>" + glass_card_shell(uid, W, h, 16, t, orbs, inner)
    return wrap_svg(
        W,
        h,
        body,
        ["serif", "serif-i", "sans", "mono"],
        "Rio Sudrajat — Full-Stack and AI Engineer based in Indonesia, building production web products, multi-LLM co-pilots, and Solana DePIN protocols.",
    )


# ---- 2. THREE SIGNATURE EDITORIAL GLASS TILES (33.333% each, baked 12px gaps) ----
TILE_W = W / 3 - 8  # 285.333 -> +12px total horizontal padding across 3 tiles = exact 880px
TILE_H = 196

TILES = [
    {
        "slug": "shipped",
        "label": "SHIPPED",
        "num": "480+",
        "word": "commits",
        "line1": "Production TypeScript, Go & Python",
        "line2": "delivered across the last 12 months.",
        "variant": 1,
        "pos": 0,
        "delay": 0.45,
    },
    {
        "slug": "flagship",
        "label": "FLAGSHIP",
        "num": "167",
        "word": "spots",
        "line1": "AnzaBook — 5-layer forensic DRM",
        "line2": "& Indonesian literacy map (STACK 26).",
        "variant": 2,
        "pos": 1,
        "delay": 0.58,
    },
    {
        "slug": "systems",
        "label": "AI & WEB3",
        "num": "4",
        "word": "systems",
        "line1": "Multi-LLM co-pilots, Solana 3D",
        "line2": "digital twins & EV DePIN protocols.",
        "variant": 3,
        "pos": 2,
        "delay": 0.70,
    },
]


def generate_tile(tile: dict, mode: str) -> str:
    t = THEMES[mode]
    v = tile["variant"]
    bg = t[f"tile_{v}_bg"]
    orb = t[f"tile_{v}_orb"]
    fg = t[f"tile_{v}_fg"]
    rim = t[f"tile_{v}_rim"]
    uid = f"tile-{tile['slug']}-{mode}"

    # Subtle glassmorphism inside colored Asah editorial tile
    rim_op = "0.28" if (mode == "dark" or v != 3) else "0.90"
    border_stroke_op = "0.14" if v != 3 else ("0.18" if mode == "dark" else "0.10")
    orb_op = "0.35" if v == 1 else ("0.28" if v == 2 else ("0.12" if mode == "dark" else "0.13"))

    body = f"""
    <defs>
      <clipPath id="tc-{uid}"><rect x="0.75" y="0.75" width="{TILE_W - 1.5:.2f}" height="{TILE_H - 1.5:.2f}" rx="14"/></clipPath>
      <filter id="tb-{uid}" x="-35%" y="-35%" width="170%" height="170%"><feGaussianBlur stdDeviation="34"/></filter>
      <linearGradient id="tg-{uid}" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#ffffff" stop-opacity="{0.14 if v != 3 else (0.06 if mode == 'dark' else 0.55)}"/>
        <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
      </linearGradient>
      <linearGradient id="tr-{uid}" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="{rim}" stop-opacity="{rim_op}"/>
        <stop offset="100%" stop-color="{fg}" stop-opacity="{border_stroke_op}"/>
      </linearGradient>
      <linearGradient id="sh-{uid}" x1="0" x2="1">
        <stop offset="0" stop-color="#fff" stop-opacity="0"/>
        <stop offset=".5" stop-color="#fff" stop-opacity="{0.22 if v != 3 else 0.35}"/>
        <stop offset="1" stop-color="#fff" stop-opacity="0"/>
      </linearGradient>
    </defs>
    <g clip-path="url(#tc-{uid})">
      <rect width="{TILE_W:.2f}" height="{TILE_H}" fill="{bg}"/>
      <g filter="url(#tb-{uid})">
        <circle cx="{TILE_W - 24:.1f}" cy="24" r="90" fill="{orb}" fill-opacity="{orb_op}"/>
      </g>
      <rect width="{TILE_W:.2f}" height="{TILE_H}" fill="url(#tg-{uid})"/>
      <rect class="sh" style="animation-delay:{tile['delay'] + 1.8:.2f}s" x="0" y="-20" width="82" height="{TILE_H + 40}" fill="url(#sh-{uid})" transform="translate(-280 0)"/>
      <text class="f" {d(tile['delay'])} x="24" y="38" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{fg}" opacity="0.78">{escape(tile['label'])}</text>
      <text class="n" x="{TILE_W - 26:.1f}" y="38" text-anchor="end" font-family="{MONO}" font-size="14" fill="{fg}" opacity="0.82">&#8594;</text>
      <text class="r" {d(tile['delay'] + 0.12)} x="22" y="104" font-family="{SERIF}" font-size="42" fill="{fg}">{escape(tile['num'])} <tspan font-style="italic">{escape(tile['word'])}</tspan></text>
      <g class="r" {d(tile['delay'] + 0.24)} font-family="{SANS}" font-size="13.5" fill="{fg}" opacity="0.86">
        <text x="24" y="144">{escape(tile['line1'])}</text>
        <text x="24" y="164">{escape(tile['line2'])}</text>
      </g>
    </g>
    <rect x="0.75" y="0.75" width="{TILE_W - 1.5:.2f}" height="{TILE_H - 1.5:.2f}" rx="14" fill="none" stroke="url(#tr-{uid})" stroke-width="1.2"/>
    """
    pos = tile["pos"]
    return wrap_svg(
        TILE_W,
        TILE_H,
        body,
        ["serif", "serif-i", "sans", "mono"],
        f"{tile['label']}: {tile['num']} {tile['word']}. {tile['line1']} {tile['line2']}",
        left=4 * pos,
        right=8 - 4 * pos,
    )


# ---- 3. MINIMALIST EDITORIAL SECTION HEADERS ----
def generate_section_title(slug: str, plain: str, italic: str, mode: str) -> str:
    t = THEMES[mode]
    body = (
        f'<text class="r" {d(0.15)} x="2" y="42" font-family="{SERIF}" font-size="34" fill="{t["page_fg"]}">'
        f'{escape(plain)} <tspan font-style="italic" fill="{t["page_accent"]}">{escape(italic)}</tspan></text>'
    )
    return wrap_svg(W, 56, body, ["serif", "serif-i"], f"{plain} {italic}", bottom=4)


# ---- 4. FOUR CLEAN GLASSMORPHIC PROJECT CARDS WITH 3D ISOMETRIC EMBLEMS (2x2, 50% each) ----
CARD_W = (W - GAP) / 2  # 434px each -> left=0,right=6 and left=6,right=0 -> exact 12px gutter!
CARD_H = 190


def project_emblem_3d(slug: str, t: dict) -> str:
    """Rio's approved 3D isometric emblems, re-skinned in Asah Cobalt + Warm Ivory + Midnight Glass."""
    ox, oy, sc = 384.0, 44.0, 10.6
    if slug == "anzabook":
        return (
            iso_box(0.0, 0.0, 0.0, 2.1, 1.65, 0.24, ox, oy, sc, t["slab_base"], opacity=0.94, stroke_width=0.65)
            + iso_box(0.1, 0.1, 0.44, 1.9, 1.45, 0.24, ox, oy, sc, t["slab_cobalt"], opacity=0.88, stroke_width=0.65)
            + '<g class="t-mini">'
            + iso_box(0.2, 0.2, 0.90, 1.7, 1.25, 0.24, ox, oy, sc, t["slab_ivory"], opacity=0.92, stroke_width=0.65)
            + iso_box(0.70, 0.50, 1.42, 0.68, 0.68, 0.68, ox, oy, sc, t["core_crystal"], opacity=0.95, stroke_width=0.7)
            + "</g>"
        )
    if slug == "clarafin":
        return (
            iso_box(0.0, 0.0, 0.0, 2.2, 1.9, 0.22, ox, oy, sc, t["slab_base"], opacity=0.94, stroke_width=0.65)
            + iso_box(0.22, 0.22, 0.22, 0.50, 0.50, 0.72, ox, oy, sc, t["slab_ivory"], opacity=0.92, stroke_width=0.65)
            + iso_box(0.86, 0.22, 0.22, 0.50, 0.50, 1.12, ox, oy, sc, t["slab_cobalt"], opacity=0.92, stroke_width=0.65)
            + iso_box(1.50, 0.22, 0.22, 0.50, 0.50, 1.50, ox, oy, sc, t["core_crystal"], opacity=0.94, stroke_width=0.65)
            + '<g class="t-mini">'
            + iso_box(0.66, 1.05, 1.20, 0.68, 0.68, 0.68, ox, oy, sc, t["slab_cobalt"], opacity=0.94, stroke_width=0.7)
            + "</g>"
        )
    if slug == "nocid":
        return (
            iso_box(0.0, 0.0, 0.0, 2.1, 2.1, 0.20, ox, oy, sc, t["slab_base"], opacity=0.92, stroke_width=0.65)
            + iso_wire_box(0.22, 0.22, 0.40, 1.65, 1.65, 1.58, ox, oy, sc, t["wire_color"], stroke_width=0.95, opacity=0.72)
            + '<g class="t-mini">'
            + iso_box(0.64, 0.64, 0.80, 0.82, 0.82, 0.82, ox, oy, sc, t["slab_cobalt"], opacity=0.94, stroke_width=0.72)
            + "</g>"
        )
    return (
        iso_box(0.0, 0.0, 0.0, 2.2, 2.2, 0.20, ox, oy, sc, t["slab_base"], opacity=0.94, stroke_width=0.65)
        + iso_box(0.20, 0.20, 0.20, 0.70, 0.70, 0.62, ox, oy, sc, t["slab_base"], opacity=0.94, stroke_width=0.65)
        + iso_box(1.20, 0.20, 0.20, 0.70, 0.70, 1.02, ox, oy, sc, t["slab_ivory"], opacity=0.94, stroke_width=0.65)
        + iso_box(0.20, 1.20, 0.20, 0.70, 0.70, 1.28, ox, oy, sc, t["slab_cobalt"], opacity=0.92, stroke_width=0.65)
        + '<g class="t-mini">'
        + iso_box(1.20, 1.20, 0.42, 0.70, 0.70, 1.56, ox, oy, sc, t["core_crystal"], opacity=0.95, stroke_width=0.72)
        + "</g>"
    )


PROJECTS = [
    {
        "slug": "anzabook",
        "col": 0,
        "title": "AnzaBook",
        "line1": "Digital publishing platform with 5-layer forensic",
        "line2": "DRM, atomic RSVP & 167 Indonesian reading spots.",
        "meta": "TypeScript  ·  Next.js  ·  PostgreSQL  ·  anzabook.my.id",
        "live": True,
        "delay": 0.25,
    },
    {
        "slug": "clarafin",
        "col": 1,
        "title": "Clarafin & Clarafin AI",
        "line1": "Personal finance suite (Go, Flutter, QRIS escrow)",
        "line2": "with a multi-LLM co-pilot (Gemini, Groq, Grok).",
        "meta": "Go  ·  Flutter  ·  Python  ·  LangChain",
        "live": False,
        "delay": 0.35,
    },
    {
        "slug": "nocid",
        "col": 0,
        "title": "NOC-ID",
        "line1": "Verifiable vehicle identity & 3D digital twin on",
        "line2": "Solana with Metaplex cNFTs & workshop proofs.",
        "meta": "TypeScript  ·  Rust  ·  Python  ·  Solana",
        "live": False,
        "delay": 0.45,
    },
    {
        "slug": "nemesis",
        "col": 1,
        "title": "Nemesis Protocol",
        "line1": "Solana DePIN protocol turning EV fleets into",
        "line2": "telemetry-verified on-chain financing products.",
        "meta": "TypeScript  ·  Solana DePIN  ·  ★ 2  ·  live",
        "live": True,
        "delay": 0.55,
    },
]


def generate_project_card(proj: dict, mode: str) -> str:
    t = THEMES[mode]
    uid = f"proj-{proj['slug']}-{mode}"
    col = proj["col"]

    # Subtle glassmorphism orbs (soft Asah cobalt near emblem, warm ivory on left)
    orbs = (
        f'<circle cx="385" cy="48" r="95" fill="{t["orb_blue"]}" fill-opacity="{t["orb_blue_op"]}"/>'
        f'<circle cx="70" cy="175" r="85" fill="{t["orb_warm"]}" fill-opacity="{t["orb_warm_op"]}"/>'
    )

    inner = f"""
    <!-- Clean 3D Isometric Emblem (Top Right) -->
    {project_emblem_3d(proj['slug'], t)}

    <!-- Clean Editorial Content (AviVashishta29 Style: ZERO Pills, ZERO Badges) -->
    <g class="r" {d(proj['delay'])}>
      <rect x="26" y="32" width="8" height="8" rx="2" fill="{t['accent']}"/>
      <text x="43" y="41" font-family="{SANS}" font-weight="600" font-size="18.5" letter-spacing="-0.01em" fill="{t['ink']}">{escape(proj['title'])}</text>

      <text x="26" y="90" font-family="{SANS}" font-size="13.5" fill="{t['ink_soft']}">{escape(proj['line1'])}</text>
      <text x="26" y="111" font-family="{SANS}" font-size="13.5" fill="{t['ink_soft']}">{escape(proj['line2'])}</text>

      <line x1="26" y1="144" x2="{CARD_W - 26:.1f}" y2="144" stroke="{t['rule']}" stroke-opacity="{t['rule_op']}" stroke-width="1"/>
      <text x="26" y="167" font-family="{MONO}" font-size="11.2" fill="{t['muted']}">{escape(proj['meta'])}</text>
      <text class="nu" x="{CARD_W - 26:.1f}" y="167" text-anchor="end" font-family="{MONO}" font-size="13" fill="{t['accent']}">&#8599;</text>
    </g>
    """

    body = f"<defs>{glass_surface_defs(uid, CARD_W, CARD_H, 14, t)}</defs>" + glass_card_shell(uid, CARD_W, CARD_H, 14, t, orbs, inner)
    return wrap_svg(
        CARD_W,
        CARD_H,
        body,
        ["sans", "sans-b", "mono"],
        f"{proj['title']}: {proj['line1']} {proj['line2']}",
        left=0 if col == 0 else GAP / 2,
        right=GAP / 2 if col == 0 else 0,
    )


# ---- 5. CLEAN GLASSMORPHIC CORE STACK CARD (ZERO PILL SOUP!) ----
STACK_COLS = [
    ("FULL-STACK", "slab_cobalt", ["TypeScript · JavaScript", "Next.js · React · Tailwind", "Node.js · Hapi", "Flutter · Dart · Kotlin"]),
    ("AI & ML", "core_crystal", ["Python · LangChain", "Gemini · Groq · Grok", "PyTorch · TensorFlow", "Scikit-learn · Streamlit"]),
    ("SYSTEMS & WEB3", "slab_base", ["Go · Rust", "Solana · Metaplex cNFT", "Solidity · Hardhat", "Java · C++ · Laravel"]),
    ("INFRASTRUCTURE", "slab_cobalt", ["PostgreSQL · Drizzle", "Docker · Linux", "Vercel · GitHub Actions", "MapLibre · IPFS"]),
]


def generate_stack(mode: str) -> str:
    t = THEMES[mode]
    h = 198
    uid = f"stack-{mode}"
    col_w = (W - 64) / 4  # 204px per column with 32px outer margins

    orbs = (
        f'<circle cx="150" cy="30" r="120" fill="{t["orb_warm"]}" fill-opacity="{t["orb_warm_op"]}"/>'
        f'<circle cx="740" cy="170" r="135" fill="{t["orb_blue"]}" fill-opacity="{t["orb_blue_op"]}"/>'
    )

    cols_svg = []
    for idx, (heading, pal_key, items) in enumerate(STACK_COLS):
        cx = 32 + idx * col_w
        if idx > 0:
            cols_svg.append(
                f'<line x1="{cx - 10:.1f}" y1="28" x2="{cx - 10:.1f}" y2="{h - 28}" '
                f'stroke="{t["rule"]}" stroke-opacity="{t["rule_op"]}" stroke-width="1"/>'
            )
        mini_cube = iso_box(0, 0, 0, 1.0, 1.0, 1.0, cx + 10, 42, 7.2, t[pal_key], opacity=0.95, stroke_width=0.55)
        rows = "".join(
            f'<text x="{cx + 2:.1f}" y="{84 + j * 25}" font-family="{SANS}" font-size="13.5" fill="{t["ink_soft"]}">{escape(item)}</text>'
            for j, item in enumerate(items)
        )
        cols_svg.append(
            f'<g class="r" {d(0.2 + idx * 0.08)}>'
            f'{mini_cube}'
            f'<text x="{cx + 25:.1f}" y="43" font-family="{MONO}" font-size="11" letter-spacing="1.0" fill="{t["ink"]}">{escape(heading)}</text>'
            f'{rows}'
            f'</g>'
        )

    body = f"<defs>{glass_surface_defs(uid, W, h, 14, t)}</defs>" + glass_card_shell(uid, W, h, 14, t, orbs, "".join(cols_svg))
    return wrap_svg(
        W,
        h,
        body,
        ["sans", "mono"],
        "Core Engineering Stack: Full-Stack (TypeScript, Next.js, Node.js, Flutter, Kotlin), AI & ML (Python, LangChain, Gemini/Groq/Grok, PyTorch, TensorFlow), Systems & Web3 (Go, Rust, Solana, Solidity, Java, C++), Infrastructure (PostgreSQL, Drizzle, Docker, Vercel, GitHub Actions).",
        bottom=8,
    )


def load_contributions() -> dict | None:
    if not DATA_FILE.exists():
        return None
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def heatmap_bucket(day: dict) -> int:
    c = int(day.get("count", 0))
    if c <= 0:
        return 0
    if c <= 2:
        return 1
    if c <= 5:
        return 2
    if c <= 10:
        return 3
    if c <= 18:
        return 4
    return 5


# ---- 6. EVERY DAY, IN BLUE — GLASSMORPHIC CONTRIBUTION HEATMAP (880 x 244) ----
def generate_heatmap(data: dict, mode: str) -> str:
    t = THEMES[mode]
    ramp = t["heatmap_ramp"]
    uid = f"heatmap-{mode}"
    days = data["days"]
    first = datetime.date.fromisoformat(days[0]["date"])
    lead = (first.weekday() + 1) % 7  # Sunday = 0

    cell, step, gy = 12, 15, 92
    ncols = (len(days) + lead + 6) // 7
    grid_w = ncols * step - (step - cell)
    gx = round((W - grid_w) / 2)
    right = gx + grid_w

    cells, months, seen = [], [], set()
    for i, day in enumerate(days):
        k = i + lead
        col, row = divmod(k, 7)
        dt = datetime.date.fromisoformat(day["date"])
        if dt.day <= 7 and (dt.year, dt.month) not in seen and row == 0:
            seen.add((dt.year, dt.month))
            months.append((col, dt.strftime("%b")))
        c = day["count"]
        delay = 0.25 + col * 0.02 + row * 0.015
        cells.append(
            f'<rect class="p" style="animation-delay:{delay:.2f}s" x="{gx + col * step}" y="{gy + row * step}" '
            f'width="{cell}" height="{cell}" rx="3" fill="{ramp[heatmap_bucket(day)]}">'
            f'<title>{day["date"]}: {c} contribution{"s" if c != 1 else ""}</title></rect>'
        )

    labels = "".join(
        f'<text x="{gx + col * step}" y="{gy + 7 * step + 18}" font-family="{MONO}" font-size="11" fill="{t["muted"]}">{m}</text>'
        for col, m in months
        if col < ncols - 11
    )

    legend_x = right - len(ramp) * 14 - 36
    legend = "".join(
        f'<rect x="{legend_x + i * 14}" y="{gy + 7 * step + 8}" width="11" height="11" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(ramp)
    )

    h = gy + 7 * step + 44
    orbs = (
        f'<circle cx="150" cy="40" r="130" fill="{t["orb_warm"]}" fill-opacity="{t["orb_warm_op"]}"/>'
        f'<circle cx="760" cy="180" r="145" fill="{t["orb_blue"]}" fill-opacity="{t["orb_blue_op"]}"/>'
    )

    inner = f"""
    <text class="r" {d(0.1)} x="{gx}" y="58" font-family="{SERIF}" font-size="34" fill="{t['ink']}">Every day, <tspan font-style="italic" fill="{t['accent']}">in blue</tspan></text>
    <text class="f" {d(0.15)} x="{right}" y="56" text-anchor="end" font-family="{MONO}" font-size="11.5" letter-spacing="1.1" fill="{t['muted']}">REFRESHED DAILY</text>
    {"".join(cells)}
    <g class="f" {d(0.8)}>
      {labels}
      <text x="{legend_x - 8}" y="{gy + 7 * step + 18}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{t['muted']}">less</text>
      {legend}
      <text x="{legend_x + len(ramp) * 14 + 4}" y="{gy + 7 * step + 18}" font-family="{MONO}" font-size="11" fill="{t['muted']}">more</text>
    </g>
    """

    body = f"<defs>{glass_surface_defs(uid, W, h, 14, t)}</defs>" + glass_card_shell(uid, W, h, 14, t, orbs, inner)
    return wrap_svg(
        W,
        h,
        body,
        ["serif", "serif-i", "mono"],
        f'Every day, in blue — {data["total_contributions"]:,} contributions in the last 12 months, refreshed daily',
    )


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    contrib_data = load_contributions()

    # Keep the SHIPPED tile synchronized with live contribution totals when available
    live_tiles = [dict(tile) for tile in TILES]
    if contrib_data:
        live_tiles[0]["num"] = f'{contrib_data["total_contributions"]:,}'

    # Remove deprecated button SVGs from v1 if present
    for old in ASSETS_DIR.glob("btn-*.svg"):
        old.unlink()

    written: list[Path] = []
    for mode in ("dark", "light"):
        outputs = {
            f"hero-{mode}.svg": generate_hero(mode),
            f"stack-{mode}.svg": generate_stack(mode),
            f"title-work-{mode}.svg": generate_section_title("work", "Selected", "work", mode),
            f"title-activity-{mode}.svg": generate_section_title("activity", "3D", "activity", mode),
            f"title-stack-{mode}.svg": generate_section_title("stack", "Core", "stack", mode),
        }
        if contrib_data:
            outputs[f"heatmap-{mode}.svg"] = generate_heatmap(contrib_data, mode)
        for tile in live_tiles:
            outputs[f"tile-{tile['slug']}-{mode}.svg"] = generate_tile(tile, mode)
        for proj in PROJECTS:
            outputs[f"card-{proj['slug']}-{mode}.svg"] = generate_project_card(proj, mode)

        for name, content in outputs.items():
            p = ASSETS_DIR / name
            p.write_text(content, encoding="utf-8")
            written.append(p)

    for p in written:
        print(f"Generated {p.relative_to(ROOT)} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
