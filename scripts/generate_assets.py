#!/usr/bin/env python3
"""Generate self-contained animated 3D isometric SVG assets for RioSudrajat's GitHub Profile.

Produces paired Dark and Light mode SVGs (consumed via <picture> media queries in README.md):
- assets/hero-dark.svg & assets/hero-light.svg
- assets/card-{anzabook,clarafin,nocid,nemesis}-{dark,light}.svg
- assets/stack-dark.svg & assets/stack-light.svg
- assets/btn-{linkedin,email,flagship}-{dark,light}.svg

All SVGs are 100% self-contained (zero scripts, zero external fonts/images), accessible
(role="img", <title>, <desc>), and respect prefers-reduced-motion.
"""

from __future__ import annotations

import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

COS30 = math.cos(math.radians(30))  # 0.8660254
SIN30 = 0.5

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES = {
    "dark": {
        "canvas": "#0d1117",
        "card_bg": "#101622",
        "card_bg_end": "#0d131f",
        "chip_bg": "#151d2e",
        "chip_border": "#23304a",
        "border": "#1e293b",
        "border_hi": "#38bdf8",
        "grid_line": "#1e293b",
        "grid_hi": "#0ea5e9",
        "text_primary": "#f8fafc",
        "text_secondary": "#94a3b8",
        "text_muted": "#64748b",
        "cyan": "#22d3ee",
        "sky": "#38bdf8",
        "blue": "#3b82f6",
        "indigo": "#818cf8",
        "emerald": "#34d399",
        "teal": "#2dd4bf",
        "title_grad_1": "#f8fafc",
        "title_grad_2": "#38bdf8",
        "title_grad_3": "#818cf8",
        "pill_bg": "#132238",
        "pill_border": "#1e3a5f",
        "pill_text": "#7dd3fc",
        "badge_live_bg": "#062b22",
        "badge_live_border": "#0f513c",
        "badge_live_text": "#34d399",
        "badge_tech_bg": "#121f36",
        "badge_tech_border": "#1f3558",
        "badge_tech_text": "#7dd3fc",
        "shadow_color": "#020617",
        # 3D Isometric Cube Palettes (top, left, right, edge)
        "slab_infra": ("#334155", "#1e293b", "#0f172a", "#64748b"),
        "slab_ai": ("#3b82f6", "#1d4ed8", "#1e3a8a", "#93c5fd"),
        "slab_web": ("#22d3ee", "#0284c7", "#0369a1", "#a5f3fc"),
        "cube_core": ("#67e8f9", "#38bdf8", "#4f46e5", "#ecfeff"),
        "accent_indigo": ("#818cf8", "#4f46e5", "#3730a3", "#c7d2fe"),
        "accent_emerald": ("#34d399", "#059669", "#065f46", "#a7f3d0"),
        "divider": "#1e293b",
        "aura_opacity": "0.22",
    },
    "light": {
        "canvas": "#ffffff",
        "card_bg": "#ffffff",
        "card_bg_end": "#f8fafc",
        "chip_bg": "#f1f5f9",
        "chip_border": "#cbd5e1",
        "border": "#e2e8f0",
        "border_hi": "#0284c7",
        "grid_line": "#e2e8f0",
        "grid_hi": "#0284c7",
        "text_primary": "#0f172a",
        "text_secondary": "#475569",
        "text_muted": "#64748b",
        "cyan": "#0891b2",
        "sky": "#0284c7",
        "blue": "#2563eb",
        "indigo": "#4f46e5",
        "emerald": "#059669",
        "teal": "#0d9488",
        "title_grad_1": "#0f172a",
        "title_grad_2": "#0284c7",
        "title_grad_3": "#4f46e5",
        "pill_bg": "#e0f2fe",
        "pill_border": "#bae6fd",
        "pill_text": "#0369a1",
        "badge_live_bg": "#d1fae5",
        "badge_live_border": "#a7f3d0",
        "badge_live_text": "#047857",
        "badge_tech_bg": "#eff6ff",
        "badge_tech_border": "#bfdbfe",
        "badge_tech_text": "#1d4ed8",
        "shadow_color": "#94a3b8",
        # 3D Isometric Cube Palettes (top, left, right, edge)
        "slab_infra": ("#94a3b8", "#64748b", "#475569", "#cbd5e1"),
        "slab_ai": ("#60a5fa", "#2563eb", "#1d4ed8", "#dbeafe"),
        "slab_web": ("#22d3ee", "#0284c7", "#0369a1", "#cffafe"),
        "cube_core": ("#38bdf8", "#0284c7", "#4f46e5", "#e0f2fe"),
        "accent_indigo": ("#818cf8", "#4f46e5", "#3730a3", "#e0e7ff"),
        "accent_emerald": ("#34d399", "#059669", "#047857", "#d1fae5"),
        "divider": "#e2e8f0",
        "aura_opacity": "0.14",
    },
}


def iso(x: float, y: float, z: float, ox: float, oy: float, scale: float) -> tuple[float, float]:
    """Project 3D point (x, y, z) into 2D 30-degree isometric screen coordinates."""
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
    stroke_width: float = 0.85,
) -> str:
    """Render an isometric 3D box with shaded top/left/right faces and specular ridge highlights."""
    top_c, left_c, right_c, edge_c = palette

    # Top face corners (z + dz)
    t0 = iso(x, y, z + dz, ox, oy, scale)
    t1 = iso(x + dx, y, z + dz, ox, oy, scale)
    t2 = iso(x + dx, y + dy, z + dz, ox, oy, scale)
    t3 = iso(x, y + dy, z + dz, ox, oy, scale)

    # Bottom visible corners (z)
    b1 = iso(x + dx, y, z, ox, oy, scale)
    b2 = iso(x + dx, y + dy, z, ox, oy, scale)
    b3 = iso(x, y + dy, z, ox, oy, scale)

    op_attr = f' opacity="{opacity}"' if opacity < 1.0 else ""
    return (
        f'<g{op_attr}>'
        f'<polygon points="{pts_str([t0, t1, t2, t3])}" fill="{top_c}" stroke="{edge_c}" stroke-width="{stroke_width}" stroke-linejoin="round"/>'
        f'<polygon points="{pts_str([t3, t2, b2, b3])}" fill="{left_c}" stroke="{edge_c}" stroke-opacity="0.55" stroke-width="{stroke_width}" stroke-linejoin="round"/>'
        f'<polygon points="{pts_str([t1, t2, b2, b1])}" fill="{right_c}" stroke="{edge_c}" stroke-opacity="0.4" stroke-width="{stroke_width}" stroke-linejoin="round"/>'
        f'<polyline points="{pts_str([t3, t2, t1])}" fill="none" stroke="{edge_c}" stroke-opacity="0.85" stroke-width="{stroke_width * 1.15}" stroke-linecap="round"/>'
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
    stroke_width: float = 1.0,
    opacity: float = 0.85,
    dash: str = "",
) -> str:
    """Render a translucent 3D wireframe prism (back + front edges)."""
    p = {
        (ix, iy, iz): iso(x + ix * dx, y + iy * dy, z + iz * dz, ox, oy, scale)
        for ix in (0, 1)
        for iy in (0, 1)
        for iz in (0, 1)
    }
    edges = [
        ((0, 0, 0), (1, 0, 0)),
        ((0, 0, 0), (0, 1, 0)),
        ((0, 0, 0), (0, 0, 1)),
        ((1, 0, 0), (1, 1, 0)),
        ((0, 1, 0), (1, 1, 0)),
        ((1, 0, 0), (1, 0, 1)),
        ((0, 1, 0), (0, 1, 1)),
        ((1, 1, 0), (1, 1, 1)),
        ((0, 0, 1), (1, 0, 1)),
        ((0, 0, 1), (0, 1, 1)),
        ((1, 0, 1), (1, 1, 1)),
        ((0, 1, 1), (1, 1, 1)),
    ]
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    lines = []
    for a, b in edges:
        is_back = a == (0, 0, 0) or b == (0, 0, 0)
        line_op = round(opacity * (0.38 if is_back else 1.0), 2)
        pa, pb = p[a], p[b]
        lines.append(
            f'<line x1="{pa[0]}" y1="{pa[1]}" x2="{pb[0]}" y2="{pb[1]}" '
            f'stroke="{stroke}" stroke-opacity="{line_op}" stroke-width="{stroke_width}"{dash_attr}/>'
        )
    return "<g>" + "".join(lines) + "</g>"


def iso_grid(
    nx: int,
    ny: int,
    z: float,
    ox: float,
    oy: float,
    scale: float,
    color: str,
    opacity: float = 0.55,
    x0: float = 0.0,
    y0: float = 0.0,
) -> str:
    lines = []
    for i in range(nx + 1):
        a = iso(x0 + i, y0, z, ox, oy, scale)
        b = iso(x0 + i, y0 + ny, z, ox, oy, scale)
        lines.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{color}" stroke-opacity="{opacity}" stroke-width="0.9"/>')
    for j in range(ny + 1):
        a = iso(x0, y0 + j, z, ox, oy, scale)
        b = iso(x0 + nx, y0 + j, z, ox, oy, scale)
        lines.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{color}" stroke-opacity="{opacity}" stroke-width="0.9"/>')
    return "<g>" + "".join(lines) + "</g>"


def generate_hero(mode: str) -> str:
    t = THEMES[mode]
    ox, oy, sc = 690.0, 214.0, 29.0

    # Floor shadow diamond under the 3D isometric stack
    sh = [
        iso(-0.15, -0.15, -0.05, ox, oy, sc),
        iso(3.35, -0.15, -0.05, ox, oy, sc),
        iso(3.35, 3.35, -0.05, ox, oy, sc),
        iso(-0.15, 3.35, -0.05, ox, oy, sc),
    ]

    # Floor isometric grid
    floor_grid = iso_grid(4, 4, -0.05, ox, oy, sc, t["grid_hi"] if mode == "dark" else t["grid_line"], opacity=0.22 if mode == "dark" else 0.75, x0=-0.4, y0=-0.4)

    # Vertical glowing isometric guide pillars connecting layers
    rail_coords = [(0.15, 0.15), (3.05, 0.15), (0.15, 3.05), (3.05, 3.05)]
    rails_svg = []
    for rx, ry in rail_coords:
        p_bot = iso(rx, ry, 0.45, ox, oy, sc)
        p_top = iso(rx, ry, 3.75, ox, oy, sc)
        rails_svg.append(
            f'<line x1="{p_bot[0]}" y1="{p_bot[1]}" x2="{p_top[0]}" y2="{p_top[1]}" '
            f'stroke="{t["sky"]}" stroke-opacity="0.28" stroke-width="1" stroke-dasharray="3 4"/>'
        )

    # Layer 1: Infrastructure / Database / Chain Base Slab
    slab1 = iso_box(0.0, 0.0, 0.0, 3.2, 3.2, 0.44, ox, oy, sc, t["slab_infra"], opacity=0.96)
    # Mini server/node blocks sitting on top of Layer 1
    infra_nodes = "".join([
        iso_box(0.35, 0.4, 0.44, 0.55, 0.55, 0.22, ox, oy, sc, t["accent_indigo"], opacity=0.92, stroke_width=0.6),
        iso_box(1.1, 0.4, 0.44, 0.55, 0.55, 0.30, ox, oy, sc, t["slab_ai"], opacity=0.92, stroke_width=0.6),
        iso_box(2.2, 2.1, 0.44, 0.65, 0.65, 0.20, ox, oy, sc, t["slab_web"], opacity=0.88, stroke_width=0.6),
    ])

    # Layer 2: AI / Multi-LLM Compute Slab (floating mid)
    slab2 = iso_box(0.15, 0.15, 1.32, 2.9, 2.9, 0.38, ox, oy, sc, t["slab_ai"], opacity=0.88)
    # Etched neural-network links on top face of Layer 2 (z = 1.71)
    nn_pts = [
        iso(0.65, 0.75, 1.71, ox, oy, sc),
        iso(1.6, 0.65, 1.71, ox, oy, sc),
        iso(2.45, 1.15, 1.71, ox, oy, sc),
        iso(1.05, 1.95, 1.71, ox, oy, sc),
        iso(2.15, 2.25, 1.71, ox, oy, sc),
    ]
    nn_edges = [(0, 1), (1, 2), (0, 3), (1, 3), (1, 4), (2, 4), (3, 4)]
    nn_svg = "".join(
        f'<line x1="{nn_pts[a][0]}" y1="{nn_pts[a][1]}" x2="{nn_pts[b][0]}" y2="{nn_pts[b][1]}" '
        f'stroke="#e0f2fe" stroke-opacity="0.72" stroke-width="1.15"/>'
        for a, b in nn_edges
    ) + "".join(
        f'<circle cx="{px}" cy="{py}" r="2.6" fill="#f0f9ff" stroke="{t["cyan"]}" stroke-width="1"/>'
        for px, py in nn_pts
    )

    # Layer 3: Full-Stack Product & UI Slab (floating top)
    slab3 = iso_box(0.32, 0.32, 2.58, 2.56, 2.56, 0.34, ox, oy, sc, t["slab_web"], opacity=0.86)
    # Isometric UI frame panels on top of Layer 3 (z = 2.93)
    ui_panel_a = [
        iso(0.58, 0.62, 2.93, ox, oy, sc),
        iso(1.48, 0.62, 2.93, ox, oy, sc),
        iso(1.48, 2.48, 2.93, ox, oy, sc),
        iso(0.58, 2.48, 2.93, ox, oy, sc),
    ]
    ui_panel_b = [
        iso(1.66, 0.62, 2.93, ox, oy, sc),
        iso(2.62, 0.62, 2.93, ox, oy, sc),
        iso(2.62, 1.48, 2.93, ox, oy, sc),
        iso(1.66, 1.48, 2.93, ox, oy, sc),
    ]
    ui_panel_c = [
        iso(1.66, 1.66, 2.93, ox, oy, sc),
        iso(2.62, 1.66, 2.93, ox, oy, sc),
        iso(2.62, 2.48, 2.93, ox, oy, sc),
        iso(1.66, 2.48, 2.93, ox, oy, sc),
    ]
    ui_etch = (
        f'<polygon points="{pts_str(ui_panel_a)}" fill="#ecfeff" fill-opacity="0.28" stroke="#ecfeff" stroke-opacity="0.82" stroke-width="0.9"/>'
        f'<polygon points="{pts_str(ui_panel_b)}" fill="#ecfeff" fill-opacity="0.22" stroke="#ecfeff" stroke-opacity="0.78" stroke-width="0.9"/>'
        f'<polygon points="{pts_str(ui_panel_c)}" fill="#ecfeff" fill-opacity="0.34" stroke="#ecfeff" stroke-opacity="0.85" stroke-width="0.9"/>'
    )

    # Crowning Floating 3D Core Prism + Outer Translucent Wireframe
    core_cube = iso_box(1.18, 1.18, 3.68, 0.84, 0.84, 0.84, ox, oy, sc, t["cube_core"], opacity=0.95, stroke_width=1.0)
    core_wire = iso_wire_box(0.95, 0.95, 3.45, 1.3, 1.3, 1.3, ox, oy, sc, t["cyan"], stroke_width=0.95, opacity=0.62, dash="3 2")

    # Small floating telemetry satellite cubes around the sculpture
    sat1 = iso_box(-0.58, 1.65, 2.25, 0.36, 0.36, 0.36, ox, oy, sc, t["accent_emerald"], opacity=0.92, stroke_width=0.7)
    sat2 = iso_box(3.38, 0.65, 3.05, 0.34, 0.34, 0.34, ox, oy, sc, t["accent_indigo"], opacity=0.92, stroke_width=0.7)
    sat3 = iso_box(-0.42, 2.95, 0.92, 0.30, 0.30, 0.30, ox, oy, sc, t["slab_web"], opacity=0.9, stroke_width=0.7)

    # Clean isometric callout labels along the right side
    c_top = iso(2.88, 0.35, 2.75, ox, oy, sc)
    c_mid = iso(3.05, 0.25, 1.50, ox, oy, sc)
    c_bot = iso(3.20, 0.20, 0.22, ox, oy, sc)

    callouts = f"""
    <g font-family="{FONT_MONO}" font-size="9.5" font-weight="600" letter-spacing="0.06em">
      <line x1="{c_top[0]}" y1="{c_top[1]}" x2="788" y2="{c_top[1]}" stroke="{t['cyan']}" stroke-opacity="0.55" stroke-width="1"/>
      <circle cx="{c_top[0]}" cy="{c_top[1]}" r="2.2" fill="{t['cyan']}"/>
      <text x="795" y="{round(c_top[1] + 3.5, 1)}" fill="{t['cyan']}">PRODUCT UI</text>

      <line x1="{c_mid[0]}" y1="{c_mid[1]}" x2="788" y2="{c_mid[1]}" stroke="{t['blue']}" stroke-opacity="0.55" stroke-width="1"/>
      <circle cx="{c_mid[0]}" cy="{c_mid[1]}" r="2.2" fill="{t['blue']}"/>
      <text x="795" y="{round(c_mid[1] + 3.5, 1)}" fill="{t['sky']}">AI / LLM</text>

      <line x1="{c_bot[0]}" y1="{c_bot[1]}" x2="788" y2="{c_bot[1]}" stroke="{t['indigo']}" stroke-opacity="0.55" stroke-width="1"/>
      <circle cx="{c_bot[0]}" cy="{c_bot[1]}" r="2.2" fill="{t['indigo']}"/>
      <text x="795" y="{round(c_bot[1] + 3.5, 1)}" fill="{t['indigo']}">SYSTEMS</text>
    </g>
    """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 320" width="900" height="320" role="img" aria-labelledby="hero-title hero-desc">
  <title id="hero-title">Rio Sudrajat — Full-Stack &amp; AI Product Engineer</title>
  <desc id="hero-desc">Animated 3D isometric hero banner for Rio Sudrajat, a Full-Stack and AI Product Engineer based in Indonesia, building production web applications, multi-LLM co-pilots, and Solana DePIN protocols.</desc>
  <defs>
    <linearGradient id="bg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card_bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg_end']}"/>
    </linearGradient>
    <linearGradient id="rim-{mode}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0.85"/>
      <stop offset="50%" stop-color="{t['blue']}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{t['indigo']}" stop-opacity="0.25"/>
    </linearGradient>
    <radialGradient id="aura-{mode}" cx="78%" cy="48%" r="42%">
      <stop offset="0%" stop-color="{t['sky']}" stop-opacity="{t['aura_opacity']}"/>
      <stop offset="55%" stop-color="{t['indigo']}" stop-opacity="{round(float(t['aura_opacity']) * 0.45, 3)}"/>
      <stop offset="100%" stop-color="{t['canvas']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="nameGrad-{mode}" x1="-40%" y1="0%" x2="140%" y2="0%">
      <stop offset="0%" stop-color="{t['title_grad_1']}"/>
      <stop offset="42%" stop-color="{t['title_grad_1']}"/>
      <stop offset="52%" stop-color="{t['title_grad_2']}"/>
      <stop offset="62%" stop-color="{t['title_grad_3']}"/>
      <stop offset="100%" stop-color="{t['title_grad_1']}"/>
      <animateTransform attributeName="gradientTransform" type="translate" from="-0.6 0" to="0.6 0" dur="6.5s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="barGrad-{mode}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['cyan']}"/>
      <stop offset="60%" stop-color="{t['blue']}"/>
      <stop offset="100%" stop-color="{t['indigo']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="frameClip-{mode}">
      <rect x="1" y="1" width="898" height="318" rx="18"/>
    </clipPath>
  </defs>
  <style>
    @keyframes floatTop {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-6px); }}
    }}
    @keyframes floatMid {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-4px); }}
    }}
    @keyframes floatCore {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-9px); }}
    }}
    @keyframes floatSatA {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-7px); }}
    }}
    @keyframes floatSatB {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(6px); }}
    }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .tier-mid {{ animation: floatMid 5.6s ease-in-out infinite; }}
    .tier-top {{ animation: floatTop 4.8s ease-in-out infinite; }}
    .tier-core {{ animation: floatCore 4.2s ease-in-out infinite; }}
    .sat-a {{ animation: floatSatA 5.0s ease-in-out infinite; }}
    .sat-b {{ animation: floatSatB 6.2s ease-in-out infinite; }}
    .pulse-dot {{ animation: pulseDot 2.4s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .tier-mid, .tier-top, .tier-core, .sat-a, .sat-b, .pulse-dot {{ animation: none !important; }}
    }}
  </style>

  <!-- Base Frame -->
  <rect x="1" y="1" width="898" height="318" rx="18" fill="url(#bg-{mode})" stroke="{t['border']}" stroke-width="1.5"/>

  <g clip-path="url(#frameClip-{mode})">
    <!-- Ambient 3D Aura & Top Rim Light -->
    <rect x="0" y="0" width="900" height="320" fill="url(#aura-{mode})"/>
    <rect x="1" y="1" width="898" height="2.5" fill="url(#rim-{mode})"/>

    <!-- Subtle Left-Edge Tech Dots -->
    <g fill="{t['grid_line']}" opacity="{0.65 if mode == 'dark' else 0.9}">
      <circle cx="24" cy="24" r="1.5"/><circle cx="36" cy="24" r="1.5"/><circle cx="48" cy="24" r="1.5"/>
    </g>

    <!-- RIGHT COLUMN: True 3D Isometric Engineering Stack -->
    <g>
      {floor_grid}
      <polygon points="{pts_str(sh)}" fill="{t['shadow_color']}" fill-opacity="{0.42 if mode == 'dark' else 0.16}"/>
      {"".join(rails_svg)}
      <g>{slab1}{infra_nodes}</g>
      <g class="tier-mid">{slab2}{nn_svg}</g>
      <g class="tier-top">{slab3}{ui_etch}</g>
      <g class="tier-core">{core_wire}{core_cube}</g>
      <g class="sat-a">{sat1}{sat3}</g>
      <g class="sat-b">{sat2}</g>
      {callouts}
    </g>

    <!-- LEFT COLUMN: Identity, Value Prop & Proof Telemetry -->
    <g>
      <!-- Location & Role Eyebrow Pill (Neutral, No Open-To-Work Badge) -->
      <rect x="40" y="42" width="316" height="28" rx="14" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
      <circle class="pulse-dot" cx="56" cy="56" r="4" fill="{t['cyan']}"/>
      <text x="68" y="60" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="0.06em" fill="{t['pill_text']}">INDONESIA  ·  FULL-STACK &amp; AI ENGINEER</text>

      <!-- Hero Name -->
      <text x="40" y="122" font-family="{FONT_SANS}" font-size="45" font-weight="800" letter-spacing="-0.02em" fill="url(#nameGrad-{mode})">RIO SUDRAJAT</text>
      <rect x="40" y="135" width="180" height="3" rx="1.5" fill="url(#barGrad-{mode})"/>

      <!-- Crisp 2-Line Engineering Narrative -->
      <text x="40" y="168" font-family="{FONT_SANS}" font-size="15.5" font-weight="500" fill="{t['text_secondary']}">Building production web products &amp; AI systems — from 5-layer</text>
      <text x="40" y="191" font-family="{FONT_SANS}" font-size="15.5" font-weight="500" fill="{t['text_secondary']}">forensic DRM and multi-LLM co-pilots to Solana DePIN protocols.</text>

      <!-- 3 Proof Telemetry Chips -->
      <g>
        <!-- Chip 1 -->
        <rect x="40" y="222" width="144" height="58" rx="11" fill="{t['chip_bg']}" stroke="{t['chip_border']}" stroke-width="1"/>
        <text x="54" y="246" font-family="{FONT_SANS}" font-size="17" font-weight="700" fill="{t['text_primary']}">480+</text>
        <text x="54" y="266" font-family="{FONT_MONO}" font-size="10" fill="{t['text_muted']}">12-MO CONTRIBUTIONS</text>

        <!-- Chip 2 -->
        <rect x="195" y="222" width="160" height="58" rx="11" fill="{t['chip_bg']}" stroke="{t['chip_border']}" stroke-width="1"/>
        <text x="209" y="246" font-family="{FONT_SANS}" font-size="15.2" font-weight="700" fill="{t['sky']}">34 PRs · 32 Issues</text>
        <text x="209" y="266" font-family="{FONT_MONO}" font-size="10" fill="{t['text_muted']}">TRACKED DELIVERY</text>

        <!-- Chip 3 -->
        <rect x="366" y="222" width="154" height="58" rx="11" fill="{t['chip_bg']}" stroke="{t['chip_border']}" stroke-width="1"/>
        <text x="380" y="246" font-family="{FONT_SANS}" font-size="15.2" font-weight="700" fill="{t['indigo']}">TS · Go · Python</text>
        <text x="380" y="266" font-family="{FONT_MONO}" font-size="10" fill="{t['text_muted']}">PRODUCTION STACK</text>
      </g>
    </g>
  </g>
</svg>
"""


def card_emblem(kind: str, t: dict) -> str:
    """Return a unique mini 3D isometric sculpture anchored in the card's top-right corner."""
    ox, oy, sc = 378.0, 56.0, 12.5
    if kind == "anzabook":
        # Layered floating digital book slabs + hovering cyan forensic DRM prism
        return (
            iso_box(0.0, 0.0, 0.0, 2.2, 1.7, 0.24, ox, oy, sc, t["slab_infra"], opacity=0.95, stroke_width=0.65)
            + iso_box(0.1, 0.1, 0.45, 2.0, 1.5, 0.24, ox, oy, sc, t["slab_ai"], opacity=0.92, stroke_width=0.65)
            + f'<g class="emblem-float">'
            + iso_box(0.2, 0.2, 0.92, 1.8, 1.3, 0.24, ox, oy, sc, t["slab_web"], opacity=0.92, stroke_width=0.65)
            + iso_box(0.75, 0.55, 1.48, 0.72, 0.72, 0.72, ox, oy, sc, t["cube_core"], opacity=0.96, stroke_width=0.7)
            + "</g>"
        )
    if kind == "clarafin":
        # Fintech ledger bars + hovering AI multi-LLM core prism
        return (
            iso_box(0.0, 0.0, 0.0, 2.3, 2.0, 0.22, ox, oy, sc, t["slab_infra"], opacity=0.95, stroke_width=0.65)
            + iso_box(0.25, 0.25, 0.22, 0.52, 0.52, 0.75, ox, oy, sc, t["slab_web"], opacity=0.92, stroke_width=0.65)
            + iso_box(0.92, 0.25, 0.22, 0.52, 0.52, 1.15, ox, oy, sc, t["slab_ai"], opacity=0.94, stroke_width=0.65)
            + iso_box(1.58, 0.25, 0.22, 0.52, 0.52, 1.55, ox, oy, sc, t["accent_emerald"], opacity=0.95, stroke_width=0.65)
            + f'<g class="emblem-float">'
            + iso_box(0.7, 1.1, 1.25, 0.72, 0.72, 0.72, ox, oy, sc, t["accent_indigo"], opacity=0.95, stroke_width=0.7)
            + "</g>"
        )
    if kind == "nocid":
        # 3D Digital Twin nested wireframe cube + glowing inner solid core
        return (
            iso_box(0.0, 0.0, 0.0, 2.2, 2.2, 0.2, ox, oy, sc, t["slab_infra"], opacity=0.92, stroke_width=0.65)
            + iso_wire_box(0.25, 0.25, 0.42, 1.7, 1.7, 1.65, ox, oy, sc, t["cyan"], stroke_width=1.0, opacity=0.85, dash="3 2")
            + f'<g class="emblem-float">'
            + iso_box(0.68, 0.68, 0.85, 0.86, 0.86, 0.86, ox, oy, sc, t["accent_indigo"], opacity=0.96, stroke_width=0.75)
            + "</g>"
        )
    # nemesis: Four-Proof ascending DePIN telemetry pillars
    return (
        iso_box(0.0, 0.0, 0.0, 2.3, 2.3, 0.2, ox, oy, sc, t["slab_infra"], opacity=0.95, stroke_width=0.65)
        + iso_box(0.22, 0.22, 0.2, 0.72, 0.72, 0.68, ox, oy, sc, t["slab_infra"], opacity=0.95, stroke_width=0.65)
        + iso_box(1.25, 0.22, 0.2, 0.72, 0.72, 1.08, ox, oy, sc, t["slab_ai"], opacity=0.94, stroke_width=0.65)
        + iso_box(0.22, 1.25, 0.2, 0.72, 0.72, 1.32, ox, oy, sc, t["slab_web"], opacity=0.94, stroke_width=0.65)
        + f'<g class="emblem-float">'
        + iso_box(1.25, 1.25, 0.45, 0.72, 0.72, 1.62, ox, oy, sc, t["cube_core"], opacity=0.96, stroke_width=0.72)
        + "</g>"
    )


PROJECTS = [
    {
        "slug": "anzabook",
        "num": "01",
        "title": "AnzaBook",
        "badge": "LIVE · STACK 2026 GDGoC ITB",
        "is_live": True,
        "line1": "Digital publishing & literacy platform with 5-layer forensic DRM",
        "line2": "(Unicode steganography), atomic RSVP & 167 reading spots.",
        "tags": ["TypeScript", "Next.js", "PostgreSQL", "MapLibre"],
        "footer": "anzabook.my.id",
        "accent_key": "cyan",
    },
    {
        "slug": "clarafin",
        "num": "02",
        "title": "Clarafin & Clarafin AI",
        "badge": "FINTECH ECOSYSTEM · MULTI-LLM",
        "is_live": False,
        "line1": "Personal finance suite (Go, Flutter, Xendit QRIS escrow) paired",
        "line2": "with a multi-LLM co-pilot (Gemini / Groq / Grok) & fallback.",
        "tags": ["Go", "Flutter", "Python", "LangChain"],
        "footer": "RioSudrajat/Clarafin",
        "accent_key": "blue",
    },
    {
        "slug": "nocid",
        "num": "03",
        "title": "NOC-ID",
        "badge": "3D DIGITAL TWIN · SOLANA",
        "is_live": False,
        "line1": "Verifiable vehicle identity network & 3D digital twin powered",
        "line2": "by Metaplex cNFTs, signed workshop proofs & PostgreSQL.",
        "tags": ["TypeScript", "Rust", "Python", "Solana"],
        "footer": "RioSudrajat/NOC-ID",
        "accent_key": "indigo",
    },
    {
        "slug": "nemesis",
        "num": "04",
        "title": "Nemesis Protocol",
        "badge": "LIVE · SOLANA DEPIN · ★ 2",
        "is_live": True,
        "line1": "Solana DePIN financing protocol turning Indonesian EV fleets",
        "line2": "into telemetry-verified on-chain assets via Four-Proof checks.",
        "tags": ["TypeScript", "Solana", "DePIN", "Web3"],
        "footer": "nemesis-protocol.vercel.app",
        "accent_key": "sky",
    },
]


def generate_project_card(proj: dict, mode: str) -> str:
    t = THEMES[mode]
    accent = t[proj["accent_key"]]
    is_live = proj["is_live"]
    badge_bg = t["badge_live_bg"] if is_live else t["badge_tech_bg"]
    badge_border = t["badge_live_border"] if is_live else t["badge_tech_border"]
    badge_text = t["badge_live_text"] if is_live else t["badge_tech_text"]
    dot_color = t["emerald"] if is_live else accent

    # Estimate badge width cleanly
    badge_w = max(130, len(proj["badge"]) * 6.5 + 32)

    # Render tech pills row
    pills_svg = []
    px = 24
    for tag in proj["tags"]:
        tw = max(56, len(tag) * 6.9 + 20)
        pills_svg.append(
            f'<rect x="{px}" y="140" width="{round(tw, 1)}" height="23" rx="6" fill="{t["chip_bg"]}" stroke="{t["chip_border"]}" stroke-width="0.9"/>'
            f'<text x="{round(px + tw / 2, 1)}" y="155" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="{t["text_secondary"]}">{escape(tag)}</text>'
        )
        px += tw + 7

    # Subtle isometric corner blueprint texture
    corner_grid = iso_grid(3, 3, 0, 385, 18, 13.0, t["grid_hi"] if mode == "dark" else t["grid_line"], opacity=0.14 if mode == "dark" else 0.65)
    uid = f"{proj['slug']}-{mode}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 216" width="440" height="216" role="img" aria-labelledby="t-{uid} d-{uid}">
  <title id="t-{uid}">{escape(proj['title'])} — Featured Project</title>
  <desc id="d-{uid}">{escape(proj['line1'] + ' ' + proj['line2'])}</desc>
  <defs>
    <linearGradient id="cbg-{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card_bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg_end']}"/>
    </linearGradient>
    <linearGradient id="crim-{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.9"/>
      <stop offset="70%" stop-color="{t['indigo']}" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="{t['border']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="cclip-{uid}">
      <rect x="1" y="1" width="438" height="214" rx="14"/>
    </clipPath>
  </defs>
  <style>
    @keyframes emblemFloat {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-4px); }}
    }}
    @keyframes livePulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .emblem-float {{ animation: emblemFloat 4.6s ease-in-out infinite; }}
    .live-dot {{ animation: livePulse 2.2s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .emblem-float, .live-dot {{ animation: none !important; }}
    }}
  </style>

  <rect x="1" y="1" width="438" height="214" rx="14" fill="url(#cbg-{uid})" stroke="{t['border']}" stroke-width="1.4"/>
  <g clip-path="url(#cclip-{uid})">
    <rect x="1" y="1" width="438" height="2.2" fill="url(#crim-{uid})"/>
    {corner_grid}

    <!-- Unique 3D Isometric Emblem (Top Right) -->
    {card_emblem(proj['slug'], t)}

    <!-- Status Badge -->
    <rect x="24" y="20" width="{round(badge_w, 1)}" height="22" rx="11" fill="{badge_bg}" stroke="{badge_border}" stroke-width="0.9"/>
    <circle class="{'live-dot' if is_live else ''}" cx="36" cy="31" r="3.4" fill="{dot_color}"/>
    <text x="46" y="34.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" letter-spacing="0.04em" fill="{badge_text}">{escape(proj['badge'])}</text>

    <!-- Project Title -->
    <text x="24" y="75" font-family="{FONT_SANS}" font-size="21.5" font-weight="800" letter-spacing="-0.015em" fill="{t['text_primary']}">{escape(proj['title'])}</text>

    <!-- 2-Line Proof Summary -->
    <text x="24" y="101" font-family="{FONT_SANS}" font-size="12.3" font-weight="400" fill="{t['text_secondary']}">{escape(proj['line1'])}</text>
    <text x="24" y="120" font-family="{FONT_SANS}" font-size="12.3" font-weight="400" fill="{t['text_secondary']}">{escape(proj['line2'])}</text>

    <!-- Tech Stack Pills -->
    {"".join(pills_svg)}

    <!-- Divider & Footer CTA -->
    <line x1="24" y1="176" x2="416" y2="176" stroke="{t['divider']}" stroke-width="1"/>
    <text x="24" y="198" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{t['text_muted']}">{proj['num']}</text>
    <text x="48" y="198" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{accent}">{escape(proj['footer'])}</text>
    <text x="416" y="198" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{accent}">EXPLORE ↗</text>
  </g>
</svg>
"""


STACK_COLUMNS = [
    {
        "title": "FULL-STACK & MOBILE",
        "palette_key": "slab_web",
        "accent_key": "cyan",
        "items": [
            "TypeScript",
            "Next.js / React",
            "Node.js / Hapi",
            "Flutter / Dart",
            "Kotlin",
            "Tailwind CSS",
        ],
    },
    {
        "title": "AI / ML & AGENTS",
        "palette_key": "slab_ai",
        "accent_key": "blue",
        "items": [
            "Python",
            "LangChain",
            "Gemini · Groq · Grok",
            "PyTorch / TensorFlow",
            "Scikit-learn / Pandas",
            "Streamlit",
        ],
    },
    {
        "title": "SYSTEMS & WEB3",
        "palette_key": "accent_indigo",
        "accent_key": "indigo",
        "items": [
            "Go",
            "Rust",
            "Solana / Metaplex",
            "Solidity / Hardhat",
            "Java / C++",
            "Laravel / PHP",
        ],
    },
    {
        "title": "DATA & INFRA",
        "palette_key": "accent_emerald",
        "accent_key": "emerald",
        "items": [
            "PostgreSQL",
            "Drizzle ORM",
            "Docker",
            "Vercel",
            "GitHub Actions",
            "MapLibre / IPFS",
        ],
    },
]


def generate_stack(mode: str) -> str:
    t = THEMES[mode]
    cols_svg = []
    col_w = 204
    gap = 12
    start_x = 24

    for idx, col in enumerate(STACK_COLUMNS):
        cx = start_x + idx * (col_w + gap)
        accent = t[col["accent_key"]]
        # Mini 3D isometric cube emblem per domain
        mini_cube = iso_box(0, 0, 0, 1.0, 1.0, 1.0, cx + 19, 41, 8.2, t[col["palette_key"]], opacity=0.96, stroke_width=0.6)
        items_svg = []
        for j, item in enumerate(col["items"]):
            iy = 72 + j * 24
            items_svg.append(
                f'<rect x="{cx + 10}" y="{iy - 13}" width="{col_w - 20}" height="20" rx="5" fill="{t["chip_bg"]}" stroke="{t["chip_border"]}" stroke-width="0.75"/>'
                f'<circle cx="{cx + 21}" cy="{iy - 3}" r="2.4" fill="{accent}"/>'
                f'<text x="{cx + 31}" y="{iy + 0.5}" font-family="{FONT_MONO}" font-size="10.4" font-weight="500" fill="{t["text_primary"]}">{escape(item)}</text>'
            )

        cols_svg.append(
            f'<g>'
            f'<rect x="{cx}" y="18" width="{col_w}" height="196" rx="12" fill="{t["card_bg_end"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
            f'{mini_cube}'
            f'<text x="{cx + 35}" y="42" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.05em" fill="{accent}">{escape(col["title"])}</text>'
            f'<line x1="{cx + 10}" y1="53" x2="{cx + col_w - 10}" y2="53" stroke="{t["divider"]}" stroke-width="0.9"/>'
            f'{"".join(items_svg)}'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 232" width="900" height="232" role="img" aria-labelledby="stack-title-{mode} stack-desc-{mode}">
  <title id="stack-title-{mode}">Rio Sudrajat — Curated Engineering Stack</title>
  <desc id="stack-desc-{mode}">Four-domain engineering stack covering Full-Stack and Mobile, AI/ML and Agents, Systems and Web3, and Data and Infrastructure.</desc>
  <defs>
    <linearGradient id="sbg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card_bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg_end']}"/>
    </linearGradient>
    <linearGradient id="srim-{mode}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="{t['blue']}" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="{t['indigo']}" stop-opacity="0.4"/>
    </linearGradient>
    <clipPath id="sclip-{mode}">
      <rect x="1" y="1" width="898" height="230" rx="16"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="898" height="230" rx="16" fill="url(#sbg-{mode})" stroke="{t['border']}" stroke-width="1.4"/>
  <g clip-path="url(#sclip-{mode})">
    <rect x="1" y="1" width="898" height="2" fill="url(#srim-{mode})"/>
    {"".join(cols_svg)}
  </g>
</svg>
"""


BUTTONS = [
    {"slug": "linkedin", "label": "LINKEDIN", "sub": "Rio Sudrajat", "w": 200, "accent": "blue", "palette": "slab_ai"},
    {"slug": "email", "label": "EMAIL", "sub": "riosudrajat77@gmail.com", "w": 256, "accent": "cyan", "palette": "slab_web"},
    {"slug": "flagship", "label": "LIVE FLAGSHIP", "sub": "anzabook.my.id ↗", "w": 218, "accent": "emerald", "palette": "accent_emerald"},
]


def generate_button(btn: dict, mode: str) -> str:
    t = THEMES[mode]
    w = btn["w"]
    h = 44
    accent = t[btn["accent"]]
    uid = f"btn-{btn['slug']}-{mode}"
    cube = iso_box(0, 0, 0, 1.0, 1.0, 1.0, 22, 26, 7.2, t[btn["palette"]], opacity=0.96, stroke_width=0.55)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(btn['label'] + ': ' + btn['sub'])}">
  <title>{escape(btn['label'])} — {escape(btn['sub'])}</title>
  <defs>
    <clipPath id="clip-{uid}">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{t['card_bg']}" stroke="{t['chip_border']}" stroke-width="1.2"/>
  <g clip-path="url(#clip-{uid})">
    <rect x="1" y="1" width="{w - 2}" height="2.2" fill="{accent}" opacity="0.82"/>
    {cube}
    <text x="38" y="18" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" letter-spacing="0.08em" fill="{accent}">{escape(btn['label'])}</text>
    <text x="38" y="33" font-family="{FONT_SANS}" font-size="12.4" font-weight="600" fill="{t['text_primary']}">{escape(btn['sub'])}</text>
  </g>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    generated = []

    for mode in ("dark", "light"):
        hero_path = ASSETS_DIR / f"hero-{mode}.svg"
        hero_path.write_text(generate_hero(mode), encoding="utf-8")
        generated.append(hero_path)

        stack_path = ASSETS_DIR / f"stack-{mode}.svg"
        stack_path.write_text(generate_stack(mode), encoding="utf-8")
        generated.append(stack_path)

        for proj in PROJECTS:
            card_path = ASSETS_DIR / f"card-{proj['slug']}-{mode}.svg"
            card_path.write_text(generate_project_card(proj, mode), encoding="utf-8")
            generated.append(card_path)

        for btn in BUTTONS:
            btn_path = ASSETS_DIR / f"btn-{btn['slug']}-{mode}.svg"
            btn_path.write_text(generate_button(btn, mode), encoding="utf-8")
            generated.append(btn_path)

    for p in generated:
        print(f"Generated {p.relative_to(ROOT)} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
