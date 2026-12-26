"""Bespoke vector SVG motifs for all 52 weeks and 2 festive days.

Every drawer renders inside a normalized 200x200 local coordinate space
(centered at 100, 100) using the active SeasonPalette.
"""

from __future__ import annotations

import math
from collections.abc import Callable

from perpetual_calendar.weeks_catalog import SeasonPalette

MotifDrawer = Callable[[SeasonPalette], str]


def _polar(
    cx: float, cy: float, radius: float, angle_deg: float
) -> tuple[float, float]:
    rad = math.radians(angle_deg)
    return cx + radius * math.cos(rad), cy + radius * math.sin(rad)


def _star_points(
    cx: float,
    cy: float,
    outer_r: float,
    inner_r: float,
    points: int,
    start_deg: float = -90.0,
) -> str:
    coords: list[str] = []
    step = 180.0 / points
    for i in range(points * 2):
        radius = outer_r if i % 2 == 0 else inner_r
        x, y = _polar(cx, cy, radius, start_deg + i * step)
        coords.append(f"{x:.1f},{y:.1f}")
    return " ".join(coords)


def _poly_points(
    cx: float,
    cy: float,
    radius: float,
    sides: int,
    start_deg: float = -90.0,
) -> str:
    coords: list[str] = []
    step = 360.0 / sides
    for i in range(sides):
        x, y = _polar(cx, cy, radius, start_deg + i * step)
        coords.append(f"{x:.1f},{y:.1f}")
    return " ".join(coords)


def _rays(
    cx: float,
    cy: float,
    r1: float,
    r2: float,
    count: int,
    color: str,
    width: float = 3.0,
    start_deg: float = -90.0,
    end_deg: float | None = None,
) -> str:
    parts: list[str] = []
    if end_deg is None:
        angles = [start_deg + i * (360.0 / count) for i in range(count)]
    else:
        span = end_deg - start_deg
        angles = [start_deg + i * (span / max(count - 1, 1)) for i in range(count)]
    for ang in angles:
        x1, y1 = _polar(cx, cy, r1, ang)
        x2, y2 = _polar(cx, cy, r2, ang)
        parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
        )
    return "\n".join(parts)


# =============================================================================
# SPRING MOTIFS (Weeks 1 - 13)
# =============================================================================


def _equinox_dawn(p: SeasonPalette) -> str:
    rays = _rays(100, 118, 44, 68, 9, p.gold, width=3.5, start_deg=-170, end_deg=-10)
    return f"""
    <circle cx="100" cy="118" r="56" fill="{p.soft_bg}" opacity="0.7"/>
    {rays}
    <path d="M 62 118 A 38 38 0 0 1 138 118 Z" fill="{p.gold}" stroke="{p.primary}" stroke-width="3"/>
    <path d="M 62 118 A 38 38 0 0 0 138 118 Z" fill="{p.primary}" opacity="0.88"/>
    <line x1="28" y1="118" x2="172" y2="118" stroke="{p.primary}" stroke-width="4" stroke-linecap="round"/>
    <path d="M 48 138 Q 100 128 152 138" fill="none" stroke="{p.secondary}" stroke-width="2.6" stroke-linecap="round"/>
    <path d="M 66 154 Q 100 146 134 154" fill="none" stroke="{p.secondary}" stroke-width="2.2" stroke-linecap="round" opacity="0.75"/>
    <circle cx="100" cy="118" r="5" fill="{p.paper}" stroke="{p.primary}" stroke-width="2"/>
    """


def _first_sprout(p: SeasonPalette) -> str:
    return f"""
    <path d="M 38 152 Q 100 134 162 152 L 154 166 Q 100 156 46 166 Z" fill="{p.primary}" opacity="0.9"/>
    <path d="M 100 148 C 100 112 98 92 100 66" fill="none" stroke="{p.primary}" stroke-width="5" stroke-linecap="round"/>
    <path d="M 100 102 C 74 96 52 76 56 54 C 78 52 96 72 100 96 Z" fill="{p.secondary}" stroke="{p.primary}" stroke-width="3"/>
    <path d="M 100 92 C 126 84 148 64 144 42 C 122 42 104 62 100 86 Z" fill="{p.secondary}" stroke="{p.primary}" stroke-width="3"/>
    <path d="M 66 64 Q 84 78 98 94" fill="none" stroke="{p.paper}" stroke-width="2" stroke-linecap="round" opacity="0.8"/>
    <path d="M 134 52 Q 116 68 102 84" fill="none" stroke="{p.paper}" stroke-width="2" stroke-linecap="round" opacity="0.8"/>
    <circle cx="100" cy="40" r="6" fill="{p.gold}"/>
    <circle cx="82" cy="158" r="2.5" fill="{p.gold}" opacity="0.8"/>
    <circle cx="118" cy="156" r="2.5" fill="{p.gold}" opacity="0.8"/>
    """


def _spring_rain(p: SeasonPalette) -> str:
    drops = [
        (68, 128),
        (92, 138),
        (116, 128),
        (138, 138),
        (80, 158),
        (106, 162),
        (128, 156),
    ]
    drop_svg = "\n".join(
        f'<path d="M {x} {y - 10} C {x + 6} {y} {x + 6} {y + 8} {x} {y + 10} '
        f'C {x - 6} {y + 8} {x - 6} {y} {x} {y - 10} Z" '
        f'fill="{p.secondary if i % 2 == 0 else p.accent}" stroke="{p.primary}" stroke-width="1.8"/>'
        for i, (x, y) in enumerate(drops)
    )
    return f"""
    <path d="M 52 104 C 38 104 34 86 48 78 C 52 56 78 46 96 58 C 110 42 142 48 146 72
             C 164 74 168 104 146 104 Z"
          fill="{p.paper}" stroke="{p.primary}" stroke-width="3.5" stroke-linejoin="round"/>
    <path d="M 60 94 C 68 80 86 78 98 86 C 112 76 132 80 138 94"
          fill="none" stroke="{p.gold}" stroke-width="2.2" stroke-linecap="round"/>
    {drop_svg}
    """


def _waking_roots(p: SeasonPalette) -> str:
    return f"""
    <line x1="32" y1="84" x2="168" y2="84" stroke="{p.primary}" stroke-width="3.5" stroke-linecap="round"/>
    <path d="M 100 84 C 100 66 98 54 100 44" fill="none" stroke="{p.secondary}" stroke-width="4.5" stroke-linecap="round"/>
    <path d="M 100 62 C 84 56 76 44 82 36 C 92 38 98 48 100 60 Z" fill="{p.secondary}" stroke="{p.primary}" stroke-width="2.5"/>
    <path d="M 100 62 C 116 56 124 44 118 36 C 108 38 102 48 100 60 Z" fill="{p.secondary}" stroke="{p.primary}" stroke-width="2.5"/>
    <path d="M 100 84 C 100 108 100 132 100 166" fill="none" stroke="{p.primary}" stroke-width="4.5" stroke-linecap="round"/>
    <path d="M 100 94 C 82 108 66 116 50 136" fill="none" stroke="{p.primary}" stroke-width="3.5" stroke-linecap="round"/>
    <path d="M 100 94 C 118 108 134 116 150 136" fill="none" stroke="{p.primary}" stroke-width="3.5" stroke-linecap="round"/>
    <path d="M 80 110 C 76 128 70 144 62 158" fill="none" stroke="{p.secondary}" stroke-width="2.8" stroke-linecap="round"/>
    <path d="M 120 110 C 124 128 130 144 138 158" fill="none" stroke="{p.secondary}" stroke-width="2.8" stroke-linecap="round"/>
    <path d="M 100 120 C 90 134 84 148 80 164" fill="none" stroke="{p.gold}" stroke-width="2.5" stroke-linecap="round"/>
    <path d="M 100 120 C 110 134 116 148 120 164" fill="none" stroke="{p.gold}" stroke-width="2.5" stroke-linecap="round"/>
    <circle cx="100" cy="84" r="5" fill="{p.gold}" stroke="{p.primary}" stroke-width="2"/>
    """


def _first_blossom(p: SeasonPalette) -> str:
    petals: list[str] = []
    for i in range(5):
        ang = -90.0 + i * 72.0
        petals.append(
            f'<g transform="rotate({ang + 90:.1f} 100 100)">'
            f'<path d="M 100 96 C 78 72 78 36 100 32 C 122 36 122 72 100 96 Z" '
            f'fill="{p.accent}" fill-opacity="0.28" stroke="{p.primary}" stroke-width="3"/>'
            f'<path d="M 100 84 L 100 50" stroke="{p.accent}" stroke-width="2" stroke-linecap="round"/>'
            f"</g>"
        )
        sx, sy = _polar(100, 100, 20, ang + 36)
        petals.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="3" fill="{p.gold}"/>')
    return (
        "\n".join(petals)
        + f'\n<circle cx="100" cy="100" r="14" fill="{p.gold}" stroke="{p.primary}" stroke-width="3"/>'
        + f'\n<circle cx="100" cy="100" r="5" fill="{p.paper}"/>'
    )


def _honeybee(p: SeasonPalette) -> str:
    hex_bg = _poly_points(100, 100, 62, 6, start_deg=0)
    hex_in = _poly_points(100, 100, 48, 6, start_deg=0)
    return f"""
    <polygon points="{hex_bg}" fill="{p.soft_bg}" stroke="{p.gold}" stroke-width="2.5"/>
    <polygon points="{hex_in}" fill="none" stroke="{p.gold}" stroke-width="1.5" stroke-dasharray="4 4"/>
    <ellipse cx="74" cy="86" rx="22" ry="12" transform="rotate(-28 74 86)" fill="{p.paper}" stroke="{p.primary}" stroke-width="2.6"/>
    <ellipse cx="126" cy="86" rx="22" ry="12" transform="rotate(28 126 86)" fill="{p.paper}" stroke="{p.primary}" stroke-width="2.6"/>
    <ellipse cx="100" cy="108" rx="18" ry="26" fill="{p.gold}" stroke="{p.primary}" stroke-width="3"/>
    <line x1="84" y1="100" x2="116" y2="100" stroke="{p.primary}" stroke-width="4.5"/>
    <line x1="83" y1="112" x2="117" y2="112" stroke="{p.primary}" stroke-width="4.5"/>
    <line x1="88" y1="124" x2="112" y2="124" stroke="{p.primary}" stroke-width="4"/>
    <circle cx="100" cy="76" r="11" fill="{p.primary}"/>
    <path d="M 94 67 Q 84 52 76 54" fill="none" stroke="{p.primary}" stroke-width="2.5" stroke-linecap="round"/>
    <path d="M 106 67 Q 116 52 124 54" fill="none" stroke="{p.primary}" stroke-width="2.5" stroke-linecap="round"/>
    <circle cx="76" cy="54" r="2.8" fill="{p.gold}"/>
    <circle cx="124" cy="54" r="2.8" fill="{p.gold}"/>
    """


def _morning_dew(p: SeasonPalette) -> str:
    return f"""
    <path d="M 34 134 C 66 106 122 104 166 132 C 132 162 72 166 34 134 Z"
          fill="{p.secondary}" stroke="{p.primary}" stroke-width="3.2" stroke-linejoin="round"/>
    <path d="M 42 134 Q 100 124 158 132" fill="none" stroke="{p.paper}" stroke-width="2.2" stroke-linecap="round" opacity="0.8"/>
    <path d="M 100 40 C 124 72 132 94 132 108 C 132 126 118 138 100 138 C 82 138 68 126 68 108 C 68 94 76 72 100 40 Z"
          fill="{p.paper}" stroke="{p.primary}" stroke-width="3.4"/>
    <path d="M 100 54 C 114 78 120 94 120 106 C 120 118 112 126 100 126"
          fill="none" stroke="{p.gold}" stroke-width="2.4" stroke-linecap="round"/>
    <ellipse cx="88" cy="100" rx="5" ry="11" transform="rotate(-18 88 100)" fill="{p.secondary}" opacity="0.35"/>
    <circle cx="100" cy="40" r="3" fill="{p.gold}"/>
    """


def _nesting_swallow(p: SeasonPalette) -> str:
    return f"""
    <path d="M 38 144 Q 100 122 162 144" fill="none" stroke="{p.gold}" stroke-width="2.4" stroke-linecap="round"/>
    <path d="M 52 158 Q 100 140 148 158" fill="none" stroke="{p.secondary}" stroke-width="2.2" stroke-linecap="round" opacity="0.7"/>
    <path d="M 100 94 C 82 72 54 58 34 64 C 54 78 66 94 76 106 L 56 132 L 86 114 L 100 122 L 114 114 L 144 132 L 124 106
             C 134 94 146 78 166 64 C 146 58 118 72 100 94 Z"
          fill="{p.primary}" stroke="{p.primary}" stroke-width="2.4" stroke-linejoin="round"/>
    <circle cx="100" cy="84" r="10" fill="{p.primary}"/>
    <polygon points="100,66 95,76 105,76" fill="{p.gold}"/>
    <path d="M 88 100 Q 100 110 112 100" fill="none" stroke="{p.paper}" stroke-width="2.5" stroke-linecap="round"/>
    <circle cx="100" cy="46" r="4" fill="{p.gold}"/>
    """


def _pollen_wind(p: SeasonPalette) -> str:
    seeds: list[str] = []
    for sx, sy, rot in [(72, 66, -24), (118, 56, 15), (144, 86, 32), (86, 126, -12)]:
        seeds.append(
            f'<g transform="translate({sx},{sy}) rotate({rot})">'
            f'<line x1="0" y1="0" x2="0" y2="20" stroke="{p.primary}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<circle cx="0" cy="22" r="3.2" fill="{p.primary}"/>'
            f'<path d="M -11 -7 Q 0 2 11 -7" fill="none" stroke="{p.gold}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<line x1="0" y1="0" x2="-8" y2="-10" stroke="{p.secondary}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<line x1="0" y1="0" x2="0" y2="-12" stroke="{p.secondary}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<line x1="0" y1="0" x2="8" y2="-10" stroke="{p.secondary}" stroke-width="1.8" stroke-linecap="round"/>'
            f"</g>"
        )
    return f"""
    <path d="M 32 102 C 62 76 104 78 134 94 C 154 104 166 92 158 76 C 150 62 132 68 134 80"
          fill="none" stroke="{p.secondary}" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M 36 126 C 72 108 112 112 146 130 C 164 138 168 156 150 158 C 138 158 134 146 142 140"
          fill="none" stroke="{p.primary}" stroke-width="3" stroke-linecap="round"/>
    <path d="M 46 148 Q 84 140 116 152" fill="none" stroke="{p.gold}" stroke-width="2.4" stroke-linecap="round"/>
    {"".join(seeds)}
    """


def _clover_field(p: SeasonPalette) -> str:
    leaves: list[str] = []
    for ang in (45, 135, 225, 315):
        leaves.append(
            f'<g transform="rotate({ang} 100 94)">'
            f'<path d="M 100 94 C 82 78 76 54 90 48 C 97 45 100 54 100 58 C 100 54 103 45 110 48 C 124 54 118 78 100 94 Z" '
            f'fill="{p.secondary}" stroke="{p.primary}" stroke-width="3" stroke-linejoin="round"/>'
            f'<line x1="100" y1="90" x2="100" y2="62" stroke="{p.paper}" stroke-width="1.8" opacity="0.75"/>'
            f"</g>"
        )
    return (
        f'<path d="M 100 98 C 100 128 96 148 84 164" fill="none" stroke="{p.primary}" stroke-width="4.2" stroke-linecap="round"/>'
        + "\n".join(leaves)
        + f'\n<circle cx="100" cy="94" r="8" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.5"/>'
    )


def _monarch_wing(p: SeasonPalette) -> str:
    return f"""
    <path d="M 96 96 C 70 60 36 52 38 80 C 40 100 62 108 94 106 Z"
          fill="{p.accent}" fill-opacity="0.85" stroke="{p.primary}" stroke-width="3.2" stroke-linejoin="round"/>
    <path d="M 104 96 C 130 60 164 52 162 80 C 160 100 138 108 106 106 Z"
          fill="{p.accent}" fill-opacity="0.85" stroke="{p.primary}" stroke-width="3.2" stroke-linejoin="round"/>
    <path d="M 94 108 C 66 112 46 130 56 148 C 68 160 88 142 96 122 Z"
          fill="{p.gold}" fill-opacity="0.85" stroke="{p.primary}" stroke-width="3.2" stroke-linejoin="round"/>
    <path d="M 106 108 C 134 112 154 130 144 148 C 132 160 112 142 104 122 Z"
          fill="{p.gold}" fill-opacity="0.85" stroke="{p.primary}" stroke-width="3.2" stroke-linejoin="round"/>
    <circle cx="64" cy="82" r="6" fill="{p.paper}"/>
    <circle cx="136" cy="82" r="6" fill="{p.paper}"/>
    <circle cx="72" cy="134" r="4.5" fill="{p.paper}"/>
    <circle cx="128" cy="134" r="4.5" fill="{p.paper}"/>
    <rect x="95" y="72" width="10" height="62" rx="5" fill="{p.primary}"/>
    <path d="M 97 72 Q 86 52 78 52" fill="none" stroke="{p.primary}" stroke-width="2.4" stroke-linecap="round"/>
    <path d="M 103 72 Q 114 52 122 52" fill="none" stroke="{p.primary}" stroke-width="2.4" stroke-linecap="round"/>
    """


def _green_canopy(p: SeasonPalette) -> str:
    return f"""
    <path d="M 94 166 L 96 114 L 104 114 L 106 166 Z" fill="{p.primary}"/>
    <path d="M 68 166 Q 100 158 132 166" fill="none" stroke="{p.primary}" stroke-width="3.5" stroke-linecap="round"/>
    <circle cx="72" cy="96" r="28" fill="{p.secondary}" stroke="{p.primary}" stroke-width="3"/>
    <circle cx="128" cy="96" r="28" fill="{p.secondary}" stroke="{p.primary}" stroke-width="3"/>
    <circle cx="100" cy="68" r="32" fill="{p.secondary}" stroke="{p.primary}" stroke-width="3"/>
    <circle cx="100" cy="96" r="26" fill="{p.secondary}"/>
    <path d="M 100 124 L 100 76 M 100 104 L 78 88 M 100 100 L 122 86"
          stroke="{p.paper}" stroke-width="2.6" stroke-linecap="round" opacity="0.85"/>
    <circle cx="80" cy="64" r="4" fill="{p.gold}"/>
    <circle cx="122" cy="70" r="4" fill="{p.gold}"/>
    <circle cx="62" cy="100" r="3.5" fill="{p.accent}"/>
    <circle cx="136" cy="102" r="3.5" fill="{p.accent}"/>
    """


def _spring_balance(p: SeasonPalette) -> str:
    return f"""
    <circle cx="100" cy="100" r="64" fill="none" stroke="{p.gold}" stroke-width="2.5" stroke-dasharray="5 4"/>
    <line x1="100" y1="44" x2="100" y2="154" stroke="{p.primary}" stroke-width="4" stroke-linecap="round"/>
    <path d="M 74 156 Q 100 144 126 156 Z" fill="{p.primary}"/>
    <line x1="50" y1="74" x2="150" y2="74" stroke="{p.gold}" stroke-width="4" stroke-linecap="round"/>
    <line x1="56" y1="74" x2="44" y2="112" stroke="{p.primary}" stroke-width="2.2"/>
    <line x1="56" y1="74" x2="68" y2="112" stroke="{p.primary}" stroke-width="2.2"/>
    <path d="M 40 112 A 16 12 0 0 0 72 112 Z" fill="{p.secondary}" stroke="{p.primary}" stroke-width="2.6"/>
    <line x1="144" y1="74" x2="132" y2="112" stroke="{p.primary}" stroke-width="2.2"/>
    <line x1="144" y1="74" x2="156" y2="112" stroke="{p.primary}" stroke-width="2.2"/>
    <path d="M 128 112 A 16 12 0 0 0 160 112 Z" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.6"/>
    <circle cx="100" cy="74" r="8" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.8"/>
    <polygon points="{_star_points(100, 44, 11, 5, 4)}" fill="{p.gold}" stroke="{p.primary}" stroke-width="1.8"/>
    """


# =============================================================================
# SUMMER MOTIFS (Weeks 14 - 26)
# =============================================================================


def _high_solstice(p: SeasonPalette) -> str:
    long_rays = _rays(100, 86, 36, 62, 8, p.gold, width=3.6, start_deg=-90)
    short_rays = _rays(100, 86, 36, 50, 8, p.primary, width=2.4, start_deg=-67.5)
    return f"""
    {long_rays}
    {short_rays}
    <circle cx="100" cy="86" r="28" fill="{p.gold}" stroke="{p.primary}" stroke-width="3.2"/>
    <circle cx="100" cy="86" r="14" fill="{p.paper}" opacity="0.85"/>
    <line x1="36" y1="158" x2="164" y2="158" stroke="{p.primary}" stroke-width="4" stroke-linecap="round"/>
    <line x1="100" y1="126" x2="100" y2="158" stroke="{p.primary}" stroke-width="5" stroke-linecap="round"/>
    <ellipse cx="100" cy="158" rx="16" ry="5" fill="{p.accent}" opacity="0.6"/>
    """


def _sunflower(p: SeasonPalette) -> str:
    petals: list[str] = []
    for i in range(12):
        ang = i * 30.0
        petals.append(
            f'<g transform="rotate({ang:.1f} 100 94)">'
            f'<path d="M 100 66 C 92 48 92 34 100 28 C 108 34 108 48 100 66 Z" '
            f'fill="{p.gold if i % 2 == 0 else p.secondary}" stroke="{p.primary}" stroke-width="2.2"/>'
            f"</g>"
        )
    seeds: list[str] = []
    for i in range(8):
        sx, sy = _polar(100, 94, 12, i * 45.0)
        seeds.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="2.2" fill="{p.gold}"/>')
    return (
        f'<line x1="100" y1="126" x2="100" y2="168" stroke="{p.primary}" stroke-width="4.5" stroke-linecap="round"/>'
        f'<path d="M 100 152 C 80 146 72 134 78 128 C 88 130 96 140 100 148 Z" fill="{p.accent}" stroke="{p.primary}" stroke-width="2.4"/>'
        + "\n".join(petals)
        + f'\n<circle cx="100" cy="94" r="24" fill="{p.primary}" stroke="{p.gold}" stroke-width="2.5"/>'
        + "\n".join(seeds)
        + f'\n<circle cx="100" cy="94" r="4" fill="{p.paper}"/>'
    )


def _ocean_wave(p: SeasonPalette) -> str:
    return f"""
    <circle cx="136" cy="56" r="14" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.4"/>
    <path d="M 28 138 C 46 84 96 58 136 82 C 154 94 148 118 128 118 C 114 118 108 104 118 96
             C 104 92 86 108 94 128 C 102 142 136 144 172 136 L 172 158 L 28 158 Z"
          fill="{p.accent}" stroke="{p.primary}" stroke-width="3.2" stroke-linejoin="round"/>
    <path d="M 42 134 C 58 98 92 80 120 90" fill="none" stroke="{p.paper}" stroke-width="3" stroke-linecap="round"/>
    <path d="M 38 148 Q 70 140 100 148 T 162 148" fill="none" stroke="{p.paper}" stroke-width="2.4" stroke-linecap="round"/>
    <circle cx="148" cy="74" r="3" fill="{p.accent}"/>
    <circle cx="160" cy="84" r="2.5" fill="{p.accent}"/>
    """


def _dragonfly(p: SeasonPalette) -> str:
    return f"""
    <ellipse cx="64" cy="82" rx="32" ry="10" transform="rotate(-14 64 82)" fill="{p.paper}" stroke="{p.accent}" stroke-width="2.8"/>
    <ellipse cx="136" cy="82" rx="32" ry="10" transform="rotate(14 136 82)" fill="{p.paper}" stroke="{p.accent}" stroke-width="2.8"/>
    <ellipse cx="68" cy="104" rx="28" ry="9" transform="rotate(14 68 104)" fill="{p.soft_bg}" stroke="{p.primary}" stroke-width="2.6"/>
    <ellipse cx="132" cy="104" rx="28" ry="9" transform="rotate(-14 132 104)" fill="{p.soft_bg}" stroke="{p.primary}" stroke-width="2.6"/>
    <line x1="100" y1="62" x2="100" y2="162" stroke="{p.primary}" stroke-width="6" stroke-linecap="round"/>
    <circle cx="100" cy="60" r="10" fill="{p.accent}" stroke="{p.primary}" stroke-width="2.8"/>
    <circle cx="94" cy="56" r="3.5" fill="{p.gold}"/>
    <circle cx="106" cy="56" r="3.5" fill="{p.gold}"/>
    <line x1="96" y1="118" x2="104" y2="118" stroke="{p.gold}" stroke-width="2.2"/>
    <line x1="96" y1="132" x2="104" y2="132" stroke="{p.gold}" stroke-width="2.2"/>
    <line x1="97" y1="146" x2="103" y2="146" stroke="{p.gold}" stroke-width="2.2"/>
    <path d="M 46 164 Q 100 156 154 164" fill="none" stroke="{p.accent}" stroke-width="2.2" stroke-linecap="round"/>
    """


def _ripe_peach(p: SeasonPalette) -> str:
    return f"""
    <path d="M 100 66 C 100 50 106 42 114 38" fill="none" stroke="{p.primary}" stroke-width="4" stroke-linecap="round"/>
    <path d="M 104 56 C 124 44 146 46 152 60 C 136 72 114 70 104 56 Z"
          fill="{p.accent}" stroke="{p.primary}" stroke-width="2.8"/>
    <path d="M 100 72 C 74 62 48 82 52 114 C 56 144 82 158 100 164
             C 118 158 144 144 148 114 C 152 82 126 62 100 72 Z"
          fill="{p.secondary}" stroke="{p.primary}" stroke-width="3.4"/>
    <path d="M 100 74 C 110 96 110 130 100 160" fill="none" stroke="{p.primary}" stroke-width="2.6" stroke-linecap="round"/>
    <path d="M 74 92 C 66 104 68 122 76 132" fill="none" stroke="{p.paper}" stroke-width="3.2" stroke-linecap="round" opacity="0.75"/>
    <circle cx="122" cy="100" r="10" fill="{p.gold}" opacity="0.5"/>
    """


def _cicada_song(p: SeasonPalette) -> str:
    return f"""
    <path d="M 52 66 A 64 64 0 0 1 148 66" fill="none" stroke="{p.gold}" stroke-width="2.8" stroke-linecap="round"/>
    <path d="M 66 78 A 46 46 0 0 1 134 78" fill="none" stroke="{p.secondary}" stroke-width="2.6" stroke-linecap="round"/>
    <path d="M 48 142 A 64 64 0 0 0 152 142" fill="none" stroke="{p.gold}" stroke-width="2.5" stroke-linecap="round" opacity="0.8"/>
    <ellipse cx="100" cy="108" rx="20" ry="34" fill="{p.primary}" stroke="{p.primary}" stroke-width="2.5"/>
    <path d="M 96 86 C 68 96 60 132 76 154 C 90 142 96 118 98 98 Z"
          fill="{p.gold}" fill-opacity="0.78" stroke="{p.primary}" stroke-width="2.6"/>
    <path d="M 104 86 C 132 96 140 132 124 154 C 110 142 104 118 102 98 Z"
          fill="{p.gold}" fill-opacity="0.78" stroke="{p.primary}" stroke-width="2.6"/>
    <circle cx="88" cy="78" r="5" fill="{p.accent}" stroke="{p.primary}" stroke-width="2"/>
    <circle cx="112" cy="78" r="5" fill="{p.accent}" stroke="{p.primary}" stroke-width="2"/>
    <line x1="100" y1="74" x2="100" y2="146" stroke="{p.paper}" stroke-width="2" opacity="0.7"/>
    """


def _thundercloud(p: SeasonPalette) -> str:
    return f"""
    <path d="M 46 106 C 32 106 30 86 46 78 C 52 54 78 44 98 56 C 116 38 148 48 150 74
             C 168 78 168 106 148 106 Z"
          fill="{p.accent}" fill-opacity="0.25" stroke="{p.primary}" stroke-width="3.5" stroke-linejoin="round"/>
    <polygon points="106,96 76,132 98,132 88,168 128,122 104,122"
             fill="{p.gold}" stroke="{p.primary}" stroke-width="3" stroke-linejoin="round"/>
    <line x1="56" y1="122" x2="48" y2="142" stroke="{p.accent}" stroke-width="2.6" stroke-linecap="round"/>
    <line x1="146" y1="122" x2="138" y2="142" stroke="{p.accent}" stroke-width="2.6" stroke-linecap="round"/>
    """


def _firefly_dusk(p: SeasonPalette) -> str:
    sparks = [(64, 62, 7), (132, 54, 8), (104, 88, 9), (56, 102, 5), (144, 96, 6)]
    spark_svg = "\n".join(
        f'<circle cx="{x}" cy="{y}" r="{r + 5}" fill="{p.gold}" opacity="0.28"/>'
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{p.gold}" stroke="{p.primary}" stroke-width="1.8"/>'
        for x, y, r in sparks
    )
    return f"""
    <circle cx="100" cy="96" r="62" fill="{p.primary}" opacity="0.14"/>
    {spark_svg}
    <path d="M 48 164 C 52 134 62 116 74 106" fill="none" stroke="{p.primary}" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M 86 164 C 90 132 98 118 110 106" fill="none" stroke="{p.primary}" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M 126 164 C 122 136 132 118 144 108" fill="none" stroke="{p.primary}" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M 106 164 C 102 142 94 126 84 116" fill="none" stroke="{p.secondary}" stroke-width="2.8" stroke-linecap="round"/>
    <line x1="36" y1="164" x2="164" y2="164" stroke="{p.primary}" stroke-width="3.5" stroke-linecap="round"/>
    """


def _coral_tide(p: SeasonPalette) -> str:
    return f"""
    <path d="M 100 102 C 100 84 118 76 132 88 C 148 102 144 132 120 144
             C 92 158 56 140 50 106 C 44 68 78 40 116 46 C 146 52 162 78 158 106"
          fill="none" stroke="{p.primary}" stroke-width="4" stroke-linecap="round"/>
    <path d="M 100 102 C 104 92 116 92 120 102 C 124 114 112 126 98 126
             C 80 126 70 110 74 92 C 78 70 102 60 124 68"
          fill="none" stroke="{p.accent}" stroke-width="3.2" stroke-linecap="round"/>
    <circle cx="100" cy="102" r="7" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.2"/>
    <path d="M 40 160 Q 70 150 100 160 T 160 160" fill="none" stroke="{p.accent}" stroke-width="2.8" stroke-linecap="round"/>
    """


def _wheat_sheaf(p: SeasonPalette) -> str:
    grains: list[str] = []
    for dx, tilt in [(-20, -14), (0, 0), (20, 14)]:
        grains.append(
            f'<g transform="translate({100 + dx}, 102) rotate({tilt})">'
            f'<line x1="0" y1="-54" x2="0" y2="62" stroke="{p.primary}" stroke-width="3.2" stroke-linecap="round"/>'
            + "".join(
                f'<ellipse cx="-8" cy="{y}" rx="6" ry="11" transform="rotate(-32 -8 {y})" fill="{p.gold}" stroke="{p.primary}" stroke-width="2"/>'
                f'<ellipse cx="8" cy="{y}" rx="6" ry="11" transform="rotate(32 8 {y})" fill="{p.gold}" stroke="{p.primary}" stroke-width="2"/>'
                for y in (-38, -20, -2)
            )
            + "</g>"
        )
    return (
        "\n".join(grains)
        + f'\n<rect x="76" y="122" width="48" height="12" rx="5" fill="{p.primary}"/>'
        + f'\n<line x1="78" y1="128" x2="122" y2="128" stroke="{p.gold}" stroke-width="2.4"/>'
    )


def _southern_cross(p: SeasonPalette) -> str:
    stars = [
        (100, 44, 15, 6),  # Gacrux (top)
        (100, 152, 18, 7),  # Acrux (bottom, brightest)
        (56, 94, 15, 6),  # Mimosa (left)
        (140, 88, 13, 5),  # Imai (right)
        (124, 118, 9, 4),  # Ginan (fifth star)
    ]
    star_svg = "\n".join(
        f'<polygon points="{_star_points(x, y, ro, ri, 4)}" fill="{p.gold}" stroke="{p.primary}" stroke-width="2"/>'
        for x, y, ro, ri in stars
    )
    return f"""
    <circle cx="100" cy="98" r="64" fill="{p.primary}" opacity="0.12"/>
    <line x1="100" y1="44" x2="100" y2="152" stroke="{p.accent}" stroke-width="2" stroke-dasharray="5 5"/>
    <line x1="56" y1="94" x2="140" y2="88" stroke="{p.accent}" stroke-width="2" stroke-dasharray="5 5"/>
    {star_svg}
    """


def _north_star(p: SeasonPalette) -> str:
    """Polaris crowning the Little Dipper constellation for the Northern Hemisphere."""
    dipper_pts = [
        (100, 48),  # Polaris
        (84, 78),
        (72, 102),
        (88, 124),
        (122, 118),
        (132, 144),
        (98, 148),
    ]
    path_d = "M 100 48 L 84 78 L 72 102 L 88 124 L 122 118 L 132 144 L 98 148 L 88 124"
    minor_stars = "\n".join(
        f'<circle cx="{x}" cy="{y}" r="4.5" fill="{p.gold}" stroke="{p.primary}" stroke-width="1.8"/>'
        for x, y in dipper_pts[1:]
    )
    return f"""
    <circle cx="100" cy="98" r="64" fill="{p.primary}" opacity="0.12"/>
    <circle cx="100" cy="48" r="24" fill="{p.gold}" opacity="0.22"/>
    <path d="{path_d}" fill="none" stroke="{p.accent}" stroke-width="2" stroke-dasharray="4 4"/>
    {minor_stars}
    <polygon points="{_star_points(100, 48, 20, 7, 8)}" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.2"/>
    <circle cx="100" cy="48" r="4" fill="{p.paper}"/>
    """


def _desert_mirage(p: SeasonPalette) -> str:
    return f"""
    <circle cx="100" cy="68" r="24" fill="{p.gold}" stroke="{p.primary}" stroke-width="3"/>
    <path d="M 32 114 Q 68 90 104 112 T 168 110 L 168 158 L 32 158 Z"
          fill="{p.secondary}" fill-opacity="0.35" stroke="{p.primary}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M 32 132 Q 76 112 118 134 T 168 130 L 168 158 L 32 158 Z"
          fill="{p.secondary}" fill-opacity="0.72" stroke="{p.primary}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M 54 96 Q 76 88 100 96 T 146 96" fill="none" stroke="{p.gold}" stroke-width="2.4" stroke-linecap="round"/>
    <path d="M 64 146 Q 100 138 136 146" fill="none" stroke="{p.paper}" stroke-width="2.2" stroke-linecap="round"/>
    """


def _summer_balance(p: SeasonPalette) -> str:
    ticks = _rays(100, 102, 50, 60, 12, p.gold, width=2.8, start_deg=-180, end_deg=0)
    return f"""
    <circle cx="100" cy="102" r="62" fill="none" stroke="{p.gold}" stroke-width="2.8"/>
    <path d="M 46 102 A 54 54 0 0 1 154 102" fill="{p.soft_bg}" stroke="{p.primary}" stroke-width="3"/>
    {ticks}
    <polygon points="100,48 84,102 116,102" fill="{p.primary}" stroke="{p.gold}" stroke-width="2.4"/>
    <line x1="38" y1="102" x2="162" y2="102" stroke="{p.primary}" stroke-width="3.6" stroke-linecap="round"/>
    <path d="M 56 124 Q 100 144 144 124" fill="none" stroke="{p.accent}" stroke-width="3" stroke-linecap="round"/>
    <circle cx="100" cy="102" r="8" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.6"/>
    <circle cx="100" cy="144" r="5" fill="{p.gold}"/>
    """


# =============================================================================
# AUTUMN MOTIFS (Weeks 27 - 39)
# =============================================================================


def _equinox_line(p: SeasonPalette) -> str:
    return f"""
    <circle cx="100" cy="100" r="58" fill="none" stroke="{p.gold}" stroke-width="2.2" stroke-dasharray="5 5"/>
    <line x1="28" y1="106" x2="172" y2="106" stroke="{p.primary}" stroke-width="4.5" stroke-linecap="round"/>
    <polygon points="100,40 94,106 106,106" fill="{p.primary}"/>
    <circle cx="52" cy="106" r="7" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.5"/>
    <circle cx="148" cy="106" r="7" fill="{p.accent}" stroke="{p.primary}" stroke-width="2.5"/>
    <path d="M 52 106 Q 100 146 148 106" fill="none" stroke="{p.secondary}" stroke-width="2.6" stroke-linecap="round"/>
    <circle cx="100" cy="40" r="6" fill="{p.gold}" stroke="{p.primary}" stroke-width="2"/>
    <line x1="100" y1="106" x2="100" y2="156" stroke="{p.primary}" stroke-width="2.4" stroke-dasharray="4 4"/>
    """


def _grape_vine(p: SeasonPalette) -> str:
    berries = [
        (78, 86),
        (100, 86),
        (122, 86),
        (88, 106),
        (112, 106),
        (78, 124),
        (100, 124),
        (122, 124),
        (90, 142),
        (110, 142),
        (100, 158),
    ]
    berry_svg = "\n".join(
        f'<circle cx="{x}" cy="{y}" r="11" fill="{p.accent}" stroke="{p.primary}" stroke-width="2.6"/>'
        f'<circle cx="{x - 3}" cy="{y - 3}" r="2.5" fill="{p.paper}" opacity="0.6"/>'
        for x, y in berries
    )
    return f"""
    <path d="M 100 74 C 100 54 110 46 124 44" fill="none" stroke="{p.primary}" stroke-width="4" stroke-linecap="round"/>
    <path d="M 124 44 C 140 42 146 56 136 64 C 128 70 120 62 126 56" fill="none" stroke="{p.gold}" stroke-width="2.6" stroke-linecap="round"/>
    <path d="M 98 62 C 76 46 54 54 58 72 C 74 78 90 74 98 62 Z" fill="{p.secondary}" stroke="{p.primary}" stroke-width="2.6"/>
    {berry_svg}
    """


def _falling_leaf(p: SeasonPalette) -> str:
    return f"""
    <path d="M 38 146 Q 76 156 116 142 T 164 148" fill="none" stroke="{p.gold}" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="6 5"/>
    <g transform="rotate(-18 100 98)">
      <path d="M 100 36 L 114 66 L 146 58 L 130 88 L 156 106 L 122 116 L 128 136 L 100 124
               L 72 136 L 78 116 L 44 106 L 70 88 L 54 58 L 86 66 Z"
            fill="{p.secondary}" stroke="{p.primary}" stroke-width="3.2" stroke-linejoin="round"/>
      <line x1="100" y1="50" x2="100" y2="156" stroke="{p.primary}" stroke-width="3.4" stroke-linecap="round"/>
      <line x1="100" y1="86" x2="72" y2="74" stroke="{p.paper}" stroke-width="2" opacity="0.8"/>
      <line x1="100" y1="86" x2="128" y2="74" stroke="{p.paper}" stroke-width="2" opacity="0.8"/>
      <line x1="100" y1="106" x2="70" y2="106" stroke="{p.paper}" stroke-width="2" opacity="0.8"/>
      <line x1="100" y1="106" x2="130" y2="106" stroke="{p.paper}" stroke-width="2" opacity="0.8"/>
    </g>
    """


def _acorn_oak(p: SeasonPalette) -> str:
    return f"""
    <path d="M 100 56 C 100 42 106 36 116 36" fill="none" stroke="{p.primary}" stroke-width="4.5" stroke-linecap="round"/>
    <path d="M 60 88 C 60 128 78 154 100 162 C 122 154 140 128 140 88 Z"
          fill="{p.gold}" stroke="{p.primary}" stroke-width="3.4"/>
    <path d="M 52 88 C 52 56 148 56 148 88 Z" fill="{p.primary}" stroke="{p.primary}" stroke-width="3"/>
    <line x1="66" y1="74" x2="134" y2="74" stroke="{p.gold}" stroke-width="2" opacity="0.7"/>
    <line x1="80" y1="64" x2="74" y2="86" stroke="{p.gold}" stroke-width="1.8" opacity="0.7"/>
    <line x1="100" y1="62" x2="100" y2="86" stroke="{p.gold}" stroke-width="1.8" opacity="0.7"/>
    <line x1="120" y1="64" x2="126" y2="86" stroke="{p.gold}" stroke-width="1.8" opacity="0.7"/>
    <path d="M 78 102 C 74 118 80 134 88 142" fill="none" stroke="{p.paper}" stroke-width="3" stroke-linecap="round" opacity="0.75"/>
    """


def _harvest_moon(p: SeasonPalette) -> str:
    return f"""
    <circle cx="100" cy="88" r="46" fill="{p.gold}" stroke="{p.primary}" stroke-width="3.4"/>
    <circle cx="84" cy="76" r="10" fill="{p.secondary}" opacity="0.22"/>
    <circle cx="116" cy="94" r="13" fill="{p.secondary}" opacity="0.18"/>
    <circle cx="94" cy="108" r="7" fill="{p.secondary}" opacity="0.22"/>
    <path d="M 34 118 Q 76 108 118 118 T 168 116" fill="none" stroke="{p.paper}" stroke-width="7" stroke-linecap="round"/>
    <path d="M 34 118 Q 76 108 118 118 T 168 116" fill="none" stroke="{p.primary}" stroke-width="2.6" stroke-linecap="round"/>
    <path d="M 36 148 Q 100 132 164 148" fill="none" stroke="{p.primary}" stroke-width="3.5" stroke-linecap="round"/>
    <path d="M 52 160 Q 100 148 148 160" fill="none" stroke="{p.accent}" stroke-width="2.4" stroke-linecap="round"/>
    """


def _migrating_flock(p: SeasonPalette) -> str:
    birds = [
        (100, 62, 1.0),
        (76, 84, 0.85),
        (124, 84, 0.85),
        (54, 108, 0.72),
        (146, 108, 0.72),
        (100, 104, 0.65),
    ]
    bird_svg = "\n".join(
        f'<g transform="translate({x},{y}) scale({s})">'
        f'<path d="M -20 6 Q -10 -10 0 2 Q 10 -10 20 6" fill="none" stroke="{p.primary}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
        f"</g>"
        for x, y, s in birds
    )
    return f"""
    <path d="M 44 142 A 56 56 0 0 1 156 142" fill="{p.gold}" fill-opacity="0.28" stroke="{p.gold}" stroke-width="2.5"/>
    <line x1="34" y1="142" x2="166" y2="142" stroke="{p.primary}" stroke-width="3.2" stroke-linecap="round"/>
    {bird_svg}
    """


def _forest_mushroom(p: SeasonPalette) -> str:
    return f"""
    <path d="M 36 154 Q 100 144 164 154" fill="none" stroke="{p.primary}" stroke-width="4" stroke-linecap="round"/>
    <path d="M 74 152 L 78 106 L 96 106 L 100 152 Z" fill="{p.paper}" stroke="{p.primary}" stroke-width="3"/>
    <path d="M 42 108 C 44 62 130 62 132 108 Z" fill="{p.secondary}" stroke="{p.primary}" stroke-width="3.4"/>
    <circle cx="72" cy="86" r="6" fill="{p.paper}"/>
    <circle cx="96" cy="78" r="5" fill="{p.paper}"/>
    <circle cx="110" cy="94" r="4.5" fill="{p.paper}"/>
    <path d="M 124 152 L 128 124 L 140 124 L 144 152 Z" fill="{p.paper}" stroke="{p.primary}" stroke-width="2.8"/>
    <path d="M 108 126 C 110 98 158 98 160 126 Z" fill="{p.accent}" stroke="{p.primary}" stroke-width="3"/>
    <circle cx="134" cy="112" r="4" fill="{p.gold}"/>
    """


def _golden_vessel(p: SeasonPalette) -> str:
    return f"""
    <path d="M 78 52 C 56 56 54 90 74 96" fill="none" stroke="{p.primary}" stroke-width="3.6" stroke-linecap="round"/>
    <path d="M 122 52 C 144 56 146 90 126 96" fill="none" stroke="{p.primary}" stroke-width="3.6" stroke-linecap="round"/>
    <path d="M 80 44 L 120 44 L 114 66 C 134 80 136 122 114 146 L 118 160 L 82 160 L 86 146
             C 64 122 66 80 86 66 Z"
          fill="{p.gold}" stroke="{p.primary}" stroke-width="3.4" stroke-linejoin="round"/>
    <line x1="72" y1="100" x2="128" y2="100" stroke="{p.primary}" stroke-width="3"/>
    <path d="M 72 112 Q 86 102 100 112 T 128 112" fill="none" stroke="{p.accent}" stroke-width="2.8"/>
    <rect x="74" y="38" width="52" height="8" rx="4" fill="{p.primary}"/>
    """


def _orb_weaver(p: SeasonPalette) -> str:
    spokes = _rays(100, 100, 0, 66, 8, p.primary, width=2.2, start_deg=0)
    rings = "\n".join(
        f'<polygon points="{_poly_points(100, 100, r, 8, start_deg=0)}" '
        f'fill="none" stroke="{p.secondary if i % 2 == 0 else p.gold}" stroke-width="2"/>'
        for i, r in enumerate((18, 34, 50, 64))
    )
    dewdrops = "\n".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{p.gold}" stroke="{p.primary}" stroke-width="1.4"/>'
        for x, y in [
            _polar(100, 100, 34, 45),
            _polar(100, 100, 50, 135),
            _polar(100, 100, 50, 315),
        ]
    )
    return f"""
    {spokes}
    {rings}
    {dewdrops}
    <circle cx="100" cy="100" r="6" fill="{p.accent}" stroke="{p.primary}" stroke-width="2"/>
    """


def _valley_mist(p: SeasonPalette) -> str:
    return f"""
    <polygon points="36,128 84,64 124,128" fill="{p.accent}" fill-opacity="0.32" stroke="{p.primary}" stroke-width="3" stroke-linejoin="round"/>
    <polygon points="84,128 128,74 166,128" fill="{p.primary}" fill-opacity="0.24" stroke="{p.primary}" stroke-width="3" stroke-linejoin="round"/>
    <circle cx="138" cy="54" r="11" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.2"/>
    <path d="M 32 126 Q 66 116 100 126 T 168 126" fill="none" stroke="{p.paper}" stroke-width="9" stroke-linecap="round"/>
    <path d="M 32 126 Q 66 116 100 126 T 168 126" fill="none" stroke="{p.primary}" stroke-width="3" stroke-linecap="round"/>
    <path d="M 40 144 Q 72 134 104 144 T 160 144" fill="none" stroke="{p.secondary}" stroke-width="3" stroke-linecap="round"/>
    <path d="M 54 160 Q 100 152 146 160" fill="none" stroke="{p.gold}" stroke-width="2.6" stroke-linecap="round"/>
    """


def _lantern_glow(p: SeasonPalette) -> str:
    return f"""
    <circle cx="100" cy="106" r="56" fill="{p.gold}" opacity="0.22"/>
    <circle cx="100" cy="106" r="38" fill="{p.gold}" opacity="0.26"/>
    <path d="M 86 46 A 14 14 0 0 1 114 46" fill="none" stroke="{p.primary}" stroke-width="3.5"/>
    <line x1="100" y1="32" x2="100" y2="54" stroke="{p.primary}" stroke-width="3.2" stroke-linecap="round"/>
    <rect x="76" y="54" width="48" height="10" rx="4" fill="{p.primary}"/>
    <rect x="76" y="144" width="48" height="10" rx="4" fill="{p.primary}"/>
    <path d="M 80 64 C 60 88 60 120 80 144 L 120 144 C 140 120 140 88 120 64 Z"
          fill="{p.gold}" stroke="{p.primary}" stroke-width="3.4"/>
    <path d="M 100 84 C 110 96 110 116 100 124 C 90 116 90 96 100 84 Z" fill="{p.paper}" stroke="{p.secondary}" stroke-width="2"/>
    <line x1="100" y1="154" x2="100" y2="168" stroke="{p.accent}" stroke-width="4" stroke-linecap="round"/>
    """


def _bare_branches(p: SeasonPalette) -> str:
    return f"""
    <circle cx="128" cy="64" r="18" fill="{p.gold}" opacity="0.5"/>
    <path d="M 100 164 L 100 94" stroke="{p.primary}" stroke-width="6" stroke-linecap="round"/>
    <path d="M 100 116 C 84 102 68 92 50 76" fill="none" stroke="{p.primary}" stroke-width="4" stroke-linecap="round"/>
    <path d="M 100 108 C 118 92 134 80 150 64" fill="none" stroke="{p.primary}" stroke-width="4" stroke-linecap="round"/>
    <path d="M 74 96 C 68 78 66 64 68 50" fill="none" stroke="{p.primary}" stroke-width="3" stroke-linecap="round"/>
    <path d="M 124 88 C 132 70 138 58 142 46" fill="none" stroke="{p.primary}" stroke-width="3" stroke-linecap="round"/>
    <path d="M 100 94 C 96 72 90 56 84 44" fill="none" stroke="{p.primary}" stroke-width="3" stroke-linecap="round"/>
    <path d="M 100 94 C 106 74 112 60 116 48" fill="none" stroke="{p.primary}" stroke-width="3" stroke-linecap="round"/>
    <path d="M 60 164 Q 100 156 140 164" fill="none" stroke="{p.primary}" stroke-width="3.5" stroke-linecap="round"/>
    <circle cx="68" cy="50" r="3" fill="{p.secondary}"/>
    <circle cx="116" cy="48" r="3" fill="{p.secondary}"/>
    """


def _autumn_balance(p: SeasonPalette) -> str:
    return f"""
    <circle cx="100" cy="100" r="62" fill="none" stroke="{p.gold}" stroke-width="2.6"/>
    <path d="M 52 100 A 48 48 0 0 1 148 100" fill="none" stroke="{p.accent}" stroke-width="3.2"/>
    <path d="M 148 100 A 48 48 0 0 1 52 100" fill="none" stroke="{p.secondary}" stroke-width="3.2"/>
    <line x1="44" y1="100" x2="156" y2="100" stroke="{p.primary}" stroke-width="3.4" stroke-linecap="round"/>
    <path d="M 56 104 A 22 18 0 0 0 96 104 Z" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.6"/>
    <path d="M 104 104 A 22 18 0 0 0 144 104 Z" fill="{p.accent}" stroke="{p.primary}" stroke-width="2.6"/>
    <polygon points="{_star_points(100, 68, 14, 6, 8)}" fill="{p.gold}" stroke="{p.primary}" stroke-width="2"/>
    <circle cx="100" cy="100" r="6" fill="{p.paper}" stroke="{p.primary}" stroke-width="2.6"/>
    """


# =============================================================================
# WINTER MOTIFS (Weeks 40 - 52)
# =============================================================================


def _winter_solstice(p: SeasonPalette) -> str:
    return f"""
    <circle cx="100" cy="100" r="56" fill="{p.primary}" stroke="{p.gold}" stroke-width="3"/>
    <circle cx="118" cy="88" r="42" fill="{p.paper}"/>
    <polygon points="{_star_points(116, 94, 20, 8, 8)}" fill="{p.gold}" stroke="{p.primary}" stroke-width="2"/>
    <circle cx="72" cy="70" r="3" fill="{p.gold}"/>
    <circle cx="64" cy="108" r="2.5" fill="{p.gold}"/>
    <circle cx="86" cy="134" r="3" fill="{p.gold}"/>
    """


def _frost_crystal(p: SeasonPalette) -> str:
    arms: list[str] = []
    for i in range(6):
        ang = i * 60.0
        arms.append(
            f'<g transform="rotate({ang:.1f} 100 100)">'
            f'<line x1="100" y1="100" x2="100" y2="38" stroke="{p.primary}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<polyline points="86,62 100,50 114,62" fill="none" stroke="{p.secondary}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<polyline points="88,78 100,68 112,78" fill="none" stroke="{p.gold}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="100" cy="38" r="3.5" fill="{p.gold}"/>'
            f"</g>"
        )
    return (
        "\n".join(arms)
        + f'\n<polygon points="{_poly_points(100, 100, 14, 6)}" fill="{p.paper}" stroke="{p.primary}" stroke-width="2.8"/>'
    )


def _hearth_flame(p: SeasonPalette) -> str:
    return f"""
    <path d="M 46 158 L 46 102 A 54 54 0 0 1 154 102 L 154 158 Z"
          fill="{p.primary}" fill-opacity="0.14" stroke="{p.primary}" stroke-width="3.5" stroke-linejoin="round"/>
    <path d="M 100 58 C 122 84 134 104 128 128 C 124 146 112 154 100 154
             C 88 154 76 146 72 128 C 66 104 78 84 100 58 Z"
          fill="{p.gold}" stroke="{p.primary}" stroke-width="3.2"/>
    <path d="M 100 92 C 112 108 116 124 110 138 C 106 146 94 146 90 138 C 84 124 88 108 100 92 Z"
          fill="{p.paper}" stroke="{p.secondary}" stroke-width="2.2"/>
    <line x1="36" y1="158" x2="164" y2="158" stroke="{p.primary}" stroke-width="4.5" stroke-linecap="round"/>
    """


def _evergreen_pine(p: SeasonPalette) -> str:
    return f"""
    <rect x="93" y="138" width="14" height="26" rx="2" fill="{p.primary}"/>
    <polygon points="100,36 68,84 132,84" fill="{p.secondary}" stroke="{p.primary}" stroke-width="3" stroke-linejoin="round"/>
    <polygon points="100,62 56,114 144,114" fill="{p.secondary}" stroke="{p.primary}" stroke-width="3" stroke-linejoin="round"/>
    <polygon points="100,90 46,144 154,144" fill="{p.primary}" stroke="{p.primary}" stroke-width="3" stroke-linejoin="round"/>
    <polygon points="{_star_points(100, 34, 10, 4.5, 4)}" fill="{p.gold}" stroke="{p.primary}" stroke-width="1.6"/>
    <line x1="60" y1="164" x2="140" y2="164" stroke="{p.gold}" stroke-width="2.8" stroke-linecap="round"/>
    """


def _snowy_peak(p: SeasonPalette) -> str:
    return f"""
    <polygon points="{_star_points(100, 46, 10, 4.5, 4)}" fill="{p.gold}" stroke="{p.primary}" stroke-width="1.5"/>
    <polygon points="34,154 100,62 166,154" fill="{p.primary}" stroke="{p.primary}" stroke-width="3.2" stroke-linejoin="round"/>
    <polygon points="100,62 76,96 90,92 100,104 112,92 124,96" fill="{p.paper}" stroke="{p.primary}" stroke-width="2.4" stroke-linejoin="round"/>
    <polygon points="28,154 62,108 92,154" fill="{p.secondary}" stroke="{p.primary}" stroke-width="2.8" stroke-linejoin="round"/>
    <polygon points="108,154 138,108 172,154" fill="{p.secondary}" stroke="{p.primary}" stroke-width="2.8" stroke-linejoin="round"/>
    <line x1="26" y1="154" x2="174" y2="154" stroke="{p.gold}" stroke-width="3" stroke-linecap="round"/>
    """


def _owl_watch(p: SeasonPalette) -> str:
    return f"""
    <path d="M 64 56 L 78 68 C 92 64 108 64 122 68 L 136 56 L 134 86 C 142 114 134 148 100 160
             C 66 148 58 114 66 86 Z"
          fill="{p.secondary}" stroke="{p.primary}" stroke-width="3.4" stroke-linejoin="round"/>
    <circle cx="84" cy="92" r="14" fill="{p.paper}" stroke="{p.primary}" stroke-width="2.8"/>
    <circle cx="116" cy="92" r="14" fill="{p.paper}" stroke="{p.primary}" stroke-width="2.8"/>
    <circle cx="84" cy="92" r="6" fill="{p.primary}"/>
    <circle cx="116" cy="92" r="6" fill="{p.primary}"/>
    <circle cx="82" cy="90" r="2" fill="{p.gold}"/>
    <circle cx="114" cy="90" r="2" fill="{p.gold}"/>
    <polygon points="100,98 94,110 106,110" fill="{p.gold}" stroke="{p.primary}" stroke-width="2"/>
    <path d="M 80 124 Q 100 134 120 124" fill="none" stroke="{p.paper}" stroke-width="2.4" stroke-linecap="round"/>
    <path d="M 86 138 Q 100 146 114 138" fill="none" stroke="{p.paper}" stroke-width="2.2" stroke-linecap="round"/>
    """


def _frozen_lake(p: SeasonPalette) -> str:
    return f"""
    <polygon points="{_poly_points(100, 100, 58, 6)}" fill="{p.soft_bg}" stroke="{p.primary}" stroke-width="3.4"/>
    <polygon points="{_poly_points(100, 100, 34, 6)}" fill="{p.secondary}" fill-opacity="0.28" stroke="{p.secondary}" stroke-width="2.4"/>
    <line x1="100" y1="42" x2="100" y2="158" stroke="{p.primary}" stroke-width="2" opacity="0.65"/>
    <line x1="50" y1="71" x2="150" y2="129" stroke="{p.primary}" stroke-width="2" opacity="0.65"/>
    <line x1="150" y1="71" x2="50" y2="129" stroke="{p.primary}" stroke-width="2" opacity="0.65"/>
    <polygon points="100,76 116,100 100,124 84,100" fill="{p.gold}" fill-opacity="0.7" stroke="{p.primary}" stroke-width="2.4"/>
    """


def _southern_aurora(p: SeasonPalette) -> str:
    ribbons: list[str] = []
    for x, h1, h2, col in [
        (56, 54, 128, p.secondary),
        (76, 46, 134, p.gold),
        (98, 58, 126, p.accent),
        (120, 44, 132, p.secondary),
        (142, 54, 124, p.gold),
    ]:
        ribbons.append(
            f'<path d="M {x} {h1} C {x - 10} {(h1 + h2) / 2:.0f} {x + 10} {(h1 + h2) / 2 + 16:.0f} {x} {h2}" '
            f'fill="none" stroke="{col}" stroke-width="7" stroke-linecap="round" opacity="0.78"/>'
        )
    return f"""
    <circle cx="100" cy="96" r="62" fill="{p.primary}" opacity="0.14"/>
    {"".join(ribbons)}
    <path d="M 34 148 Q 70 130 100 144 T 166 144 L 166 160 L 34 160 Z"
          fill="{p.primary}" stroke="{p.primary}" stroke-width="2.5"/>
    <circle cx="62" cy="48" r="2.5" fill="{p.gold}"/>
    <circle cx="136" cy="44" r="3" fill="{p.gold}"/>
    """


def _deep_slumber(p: SeasonPalette) -> str:
    return f"""
    <path d="M 34 86 Q 100 72 166 86" fill="none" stroke="{p.primary}" stroke-width="3.5" stroke-linecap="round"/>
    <circle cx="100" cy="124" r="40" fill="{p.primary}" fill-opacity="0.14" stroke="{p.primary}" stroke-width="3"/>
    <path d="M 100 124 C 100 112 114 110 118 122 C 122 136 106 148 92 144
             C 76 138 72 116 86 102 C 100 90 124 94 132 112"
          fill="none" stroke="{p.primary}" stroke-width="3.6" stroke-linecap="round"/>
    <circle cx="100" cy="124" r="7" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.2"/>
    <circle cx="70" cy="58" r="3" fill="{p.gold}"/>
    <circle cx="100" cy="50" r="3.5" fill="{p.gold}"/>
    <circle cx="130" cy="58" r="3" fill="{p.gold}"/>
    """


def _ice_icicles(p: SeasonPalette) -> str:
    spears = [
        (48, 66, 118, 12),
        (74, 66, 146, 16),
        (102, 66, 164, 18),
        (128, 66, 138, 14),
        (152, 66, 112, 12),
    ]
    spear_svg = "\n".join(
        f'<polygon points="{x - w / 2:.1f},{y1} {x + w / 2:.1f},{y1} {x},{y2}" '
        f'fill="{p.paper if i % 2 == 0 else p.soft_bg}" stroke="{p.primary}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<line x1="{x}" y1="{y1 + 6}" x2="{x}" y2="{y2 - 14}" stroke="{p.gold}" stroke-width="1.8" opacity="0.75"/>'
        for i, (x, y1, y2, w) in enumerate(spears)
    )
    return f"""
    <path d="M 34 66 Q 100 54 166 66" fill="none" stroke="{p.primary}" stroke-width="6" stroke-linecap="round"/>
    {spear_svg}
    """


def _comet_trail(p: SeasonPalette) -> str:
    return f"""
    <path d="M 42 152 Q 86 118 134 68" fill="none" stroke="{p.gold}" stroke-width="14" stroke-linecap="round" opacity="0.28"/>
    <path d="M 46 146 Q 92 114 134 68" fill="none" stroke="{p.secondary}" stroke-width="6" stroke-linecap="round" opacity="0.7"/>
    <path d="M 56 154 Q 100 124 138 72" fill="none" stroke="{p.primary}" stroke-width="3" stroke-linecap="round"/>
    <polygon points="{_star_points(136, 66, 22, 9, 8)}" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.6"/>
    <circle cx="136" cy="66" r="6" fill="{p.paper}"/>
    <circle cx="64" cy="66" r="3" fill="{p.gold}"/>
    <circle cx="84" cy="48" r="2.5" fill="{p.secondary}"/>
    <circle cx="144" cy="134" r="3" fill="{p.gold}"/>
    """


def _melting_brook(p: SeasonPalette) -> str:
    return f"""
    <polygon points="34,62 84,54 74,104 36,112" fill="{p.paper}" stroke="{p.primary}" stroke-width="2.8" stroke-linejoin="round"/>
    <polygon points="122,58 166,68 162,116 116,104" fill="{p.paper}" stroke="{p.primary}" stroke-width="2.8" stroke-linejoin="round"/>
    <path d="M 98 44 C 80 72 122 92 98 122 C 80 144 96 156 108 164"
          fill="none" stroke="{p.secondary}" stroke-width="14" stroke-linecap="round" opacity="0.35"/>
    <path d="M 98 44 C 80 72 122 92 98 122 C 80 144 96 156 108 164"
          fill="none" stroke="{p.primary}" stroke-width="4" stroke-linecap="round"/>
    <path d="M 104 48 C 88 74 128 94 104 124" fill="none" stroke="{p.gold}" stroke-width="2.4" stroke-linecap="round"/>
    <circle cx="62" cy="144" r="4" fill="{p.secondary}"/>
    <circle cx="142" cy="140" r="4" fill="{p.secondary}"/>
    """


def _winter_balance(p: SeasonPalette) -> str:
    return f"""
    <circle cx="100" cy="100" r="62" fill="none" stroke="{p.gold}" stroke-width="2.6"/>
    <rect x="66" y="44" width="68" height="8" rx="4" fill="{p.primary}"/>
    <rect x="66" y="148" width="68" height="8" rx="4" fill="{p.primary}"/>
    <path d="M 74 52 C 74 80 96 92 96 100 C 96 108 74 120 74 148 L 126 148
             C 126 120 104 108 104 100 C 104 92 126 80 126 52 Z"
          fill="{p.paper}" stroke="{p.primary}" stroke-width="3.2" stroke-linejoin="round"/>
    <polygon points="84,66 116,66 100,90" fill="{p.gold}" opacity="0.85"/>
    <polygon points="82,144 118,144 100,122" fill="{p.secondary}" opacity="0.85"/>
    <circle cx="100" cy="100" r="4" fill="{p.gold}"/>
    <line x1="100" y1="104" x2="100" y2="120" stroke="{p.gold}" stroke-width="2.2" stroke-dasharray="3 3"/>
    """


# =============================================================================
# FESTIVE DAY MOTIFS (Outside the 52-week cycle)
# =============================================================================


def _festive_year(p: SeasonPalette) -> str:
    """Day of Time: celestial ouroboros ring cradling sun, crescent moon & hourglass star."""
    outer_ticks = _rays(100, 100, 62, 72, 16, p.gold, width=2.2)
    return f"""
    {outer_ticks}
    <circle cx="100" cy="100" r="56" fill="none" stroke="{p.gold}" stroke-width="4"/>
    <circle cx="100" cy="100" r="44" fill="none" stroke="{p.paper}" stroke-width="1.8" stroke-dasharray="4 4"/>
    <path d="M 100 56 A 44 44 0 0 0 100 144 A 30 30 0 0 1 100 56 Z" fill="{p.paper}" opacity="0.9"/>
    <circle cx="114" cy="100" r="22" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.5"/>
    <polygon points="{_star_points(100, 100, 34, 12, 4)}" fill="{p.paper}" fill-opacity="0.92" stroke="{p.gold}" stroke-width="2.4"/>
    <circle cx="100" cy="100" r="7" fill="{p.primary}" stroke="{p.gold}" stroke-width="2.5"/>
    """


def _festive_leap(p: SeasonPalette) -> str:
    """Day of the Great Turning: rare double-equinox astrolabe & twin-star mandala."""
    rays = _rays(100, 100, 56, 74, 12, p.gold, width=2.6)
    return f"""
    {rays}
    <circle cx="100" cy="100" r="54" fill="none" stroke="{p.gold}" stroke-width="3.6"/>
    <ellipse cx="100" cy="100" rx="54" ry="22" transform="rotate(35 100 100)" fill="none" stroke="{p.paper}" stroke-width="2.4" opacity="0.85"/>
    <ellipse cx="100" cy="100" rx="54" ry="22" transform="rotate(-35 100 100)" fill="none" stroke="{p.paper}" stroke-width="2.4" opacity="0.85"/>
    <polygon points="{_star_points(100, 100, 40, 16, 8)}" fill="{p.gold}" stroke="{p.primary}" stroke-width="2.4"/>
    <polygon points="{_star_points(100, 100, 22, 9, 4, start_deg=45)}" fill="{p.paper}" stroke="{p.primary}" stroke-width="2"/>
    <circle cx="100" cy="100" r="7" fill="{p.primary}" stroke="{p.gold}" stroke-width="2.4"/>
    """


MOTIF_DRAWERS: dict[str, MotifDrawer] = {
    # Spring
    "equinox_dawn": _equinox_dawn,
    "first_sprout": _first_sprout,
    "spring_rain": _spring_rain,
    "waking_roots": _waking_roots,
    "first_blossom": _first_blossom,
    "honeybee": _honeybee,
    "morning_dew": _morning_dew,
    "nesting_swallow": _nesting_swallow,
    "pollen_wind": _pollen_wind,
    "clover_field": _clover_field,
    "monarch_wing": _monarch_wing,
    "green_canopy": _green_canopy,
    "spring_balance": _spring_balance,
    # Summer
    "high_solstice": _high_solstice,
    "sunflower": _sunflower,
    "ocean_wave": _ocean_wave,
    "dragonfly": _dragonfly,
    "ripe_peach": _ripe_peach,
    "cicada_song": _cicada_song,
    "thundercloud": _thundercloud,
    "firefly_dusk": _firefly_dusk,
    "coral_tide": _coral_tide,
    "wheat_sheaf": _wheat_sheaf,
    "southern_cross": _southern_cross,
    "north_star": _north_star,
    "desert_mirage": _desert_mirage,
    "summer_balance": _summer_balance,
    # Autumn
    "equinox_line": _equinox_line,
    "grape_vine": _grape_vine,
    "falling_leaf": _falling_leaf,
    "acorn_oak": _acorn_oak,
    "harvest_moon": _harvest_moon,
    "migrating_flock": _migrating_flock,
    "forest_mushroom": _forest_mushroom,
    "golden_vessel": _golden_vessel,
    "orb_weaver": _orb_weaver,
    "valley_mist": _valley_mist,
    "lantern_glow": _lantern_glow,
    "bare_branches": _bare_branches,
    "autumn_balance": _autumn_balance,
    # Winter
    "winter_solstice": _winter_solstice,
    "frost_crystal": _frost_crystal,
    "hearth_flame": _hearth_flame,
    "evergreen_pine": _evergreen_pine,
    "snowy_peak": _snowy_peak,
    "owl_watch": _owl_watch,
    "frozen_lake": _frozen_lake,
    "southern_aurora": _southern_aurora,
    "deep_slumber": _deep_slumber,
    "ice_icicles": _ice_icicles,
    "comet_trail": _comet_trail,
    "melting_brook": _melting_brook,
    "winter_balance": _winter_balance,
    # Festive Days
    "festive_year": _festive_year,
    "festive_leap": _festive_leap,
}


def render_motif_fragment(motif_key: str, palette: SeasonPalette) -> str:
    """Return the raw SVG fragment for `motif_key` inside the 200x200 local box."""
    drawer = MOTIF_DRAWERS.get(motif_key)
    if drawer is None:
        raise KeyError(f"Unknown SVG motif_key: '{motif_key}'")
    return drawer(palette)
