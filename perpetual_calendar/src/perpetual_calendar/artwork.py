"""Vector SVG & PNG artwork generator for both Southern and Northern hemispheres."""

from __future__ import annotations

import logging
import math
import shutil
import subprocess
from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Literal

from perpetual_calendar.svg_motifs import render_motif_fragment
from perpetual_calendar.weeks_catalog import (
    DEFAULT_HEMISPHERE,
    HEMISPHERES,
    FestiveDaySpec,
    Hemisphere,
    SeasonPalette,
    SeasonSpec,
    WeekSpec,
    get_festive_day,
    get_season_by_id,
    get_seasons,
    get_weeks,
    get_weeks_for_season,
    validate_hemisphere,
)

logger = logging.getLogger(__name__)

SERIF_FONT = "'Inria Serif', 'Crimson', 'Garamond Libre', Georgia, serif"
SANS_FONT = "'Inria Sans', 'Cantarell', 'DejaVu Sans', sans-serif"

HemisphereTarget = Hemisphere | Literal["both"]


@dataclass(frozen=True, slots=True)
class GeneratedAssets:
    """Paths to all generated SVG and PNG assets for a single hemisphere."""

    hemisphere: Hemisphere
    output_dir: Path
    icon_svgs: dict[str, Path]
    icon_pngs: dict[str, Path]
    season_svgs: dict[str, Path]
    season_pngs: dict[str, Path]


def hemisphere_assets_root(base_dir: Path, hemisphere: Hemisphere) -> Path:
    """Return the hemisphere-scoped asset directory (`<base_dir>/<hemisphere>`)."""
    return base_dir.expanduser().resolve() / validate_hemisphere(hemisphere)


def _rim_dots(
    cx: float, cy: float, radius: float, count: int, color: str, dot_r: float
) -> str:
    dots: list[str] = []
    for i in range(count):
        ang = math.radians(-90.0 + i * (360.0 / count))
        x = cx + radius * math.cos(ang)
        y = cy + radius * math.sin(ang)
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{dot_r}" fill="{color}"/>')
    return "\n".join(dots)


def _week_medallion_parts(
    week: WeekSpec,
    *,
    id_prefix: str = "",
) -> tuple[str, str]:
    """Return (defs_fragment, group_fragment) for a 256x256 week medallion."""
    season = get_season_by_id(week.season_id, week.hemisphere)
    p: SeasonPalette = season.palette
    grad_id = f"{id_prefix}bg_{week.icon_stem}"
    glow_id = f"{id_prefix}glow_{week.icon_stem}"
    motif_svg = render_motif_fragment(week.motif_key, p)

    defs = f"""
    <radialGradient id="{grad_id}" cx="42%" cy="35%" r="68%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="52%" stop-color="{p.paper}"/>
      <stop offset="100%" stop-color="{p.ring_bg}"/>
    </radialGradient>
    <radialGradient id="{glow_id}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{p.gold}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{p.gold}" stop-opacity="0"/>
    </radialGradient>
    """

    if week.is_balance_week:
        rim_decor = f"""
        <circle cx="128" cy="128" r="120" fill="url(#{grad_id})" stroke="{p.gold}" stroke-width="4.5"/>
        <circle cx="128" cy="128" r="111" fill="none" stroke="{p.primary}" stroke-width="1.6"/>
        <circle cx="128" cy="128" r="105" fill="none" stroke="{p.gold}" stroke-width="1.2" stroke-dasharray="3 4"/>
        <circle cx="128" cy="114" r="76" fill="url(#{glow_id})"/>
        {_rim_dots(128, 128, 115.5, 24, p.gold, 2.0)}
        <polygon points="128,4 132,12 140,16 132,20 128,28 124,20 116,16 124,12"
                 fill="{p.gold}" stroke="{p.primary}" stroke-width="1.2"/>
        """
        badge_fill = p.gold
        badge_stroke = p.primary
        badge_text_color = p.ink
        badge_label = f"W{week.week_of_year:02d} · ★"
    else:
        rim_decor = f"""
        <circle cx="128" cy="128" r="118" fill="url(#{grad_id})" stroke="{p.primary}" stroke-width="3.4"/>
        <circle cx="128" cy="128" r="110" fill="none" stroke="{p.gold}" stroke-width="1.5"/>
        {_rim_dots(128, 128, 114, 12, p.gold, 1.8)}
        """
        badge_fill = p.primary
        badge_stroke = p.gold
        badge_text_color = p.paper
        badge_label = f"W{week.week_of_year:02d}"

    group = f"""
    <g id="{id_prefix}{week.icon_stem}">
      {rim_decor}
      <g transform="translate(52, 34) scale(0.76)">
        {motif_svg}
      </g>
      <rect x="88" y="201" width="80" height="24" rx="12"
            fill="{badge_fill}" stroke="{badge_stroke}" stroke-width="1.4"/>
      <text x="128" y="217.5" text-anchor="middle"
            font-family="{SERIF_FONT}" font-size="13" font-weight="700"
            letter-spacing="1.2" fill="{badge_text_color}">{escape(badge_label)}</text>
    </g>
    """
    return defs, group


def render_week_icon_svg(week: WeekSpec) -> str:
    """Render a standalone 256x256 SVG medallion for one of the 52 weeks."""
    season = get_season_by_id(week.season_id, week.hemisphere)
    defs, group = _week_medallion_parts(week)
    hemi_label = "Southern" if week.hemisphere == "south" else "Northern"
    title_text = escape(
        f"Week {week.week_of_year} ({hemi_label} {season.name} Week {week.week_of_season}): {week.title}"
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-label="{title_text}">
  <title>{title_text}</title>
  <defs>{defs}
  </defs>
  {group}
</svg>
"""


def render_festive_icon_svg(festive: FestiveDaySpec) -> str:
    """Render a standalone 256x256 ceremonial SVG medallion for a Festive Day."""
    p = festive.palette
    motif_svg = render_motif_fragment(festive.icon_stem, p)
    badge = "DAY OF TIME" if festive.kind == "year_day" else "LEAP DAY"
    title_text = escape(f"{festive.name} — {festive.subtitle}")

    cardinal_stars: list[str] = []
    for ang in (0, 45, 90, 135, 180, 225, 270, 315):
        rad = math.radians(ang)
        cx = 128 + 114 * math.cos(rad)
        cy = 128 + 114 * math.sin(rad)
        r = 3.2 if ang % 90 == 0 else 2.0
        cardinal_stars.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{p.gold}"/>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-label="{title_text}">
  <title>{title_text}</title>
  <defs>
    <radialGradient id="bg_{festive.icon_stem}" cx="46%" cy="38%" r="65%">
      <stop offset="0%" stop-color="{p.secondary}"/>
      <stop offset="72%" stop-color="{p.primary}"/>
      <stop offset="100%" stop-color="{p.ink}"/>
    </radialGradient>
  </defs>
  <g id="{festive.icon_stem}">
    <circle cx="128" cy="128" r="120" fill="url(#bg_{festive.icon_stem})" stroke="{p.gold}" stroke-width="4.2"/>
    <circle cx="128" cy="128" r="108" fill="none" stroke="{p.gold}" stroke-width="1.4" stroke-dasharray="4 4"/>
    {"".join(cardinal_stars)}
    <g transform="translate(44, 24) scale(0.84)">
      {motif_svg}
    </g>
    <rect x="76" y="196" width="104" height="22" rx="11"
          fill="{p.gold}" stroke="{p.paper}" stroke-width="1.3"/>
    <text x="128" y="211.2" text-anchor="middle"
          font-family="{SERIF_FONT}" font-size="10.8" font-weight="700"
          letter-spacing="1.2" fill="{p.ink}">{badge}</text>
  </g>
</svg>
"""


def _corner_flourish(x: int, y: int, sx: int, sy: int, color: str) -> str:
    return (
        f'<g transform="translate({x},{y}) scale({sx},{sy})">'
        f'<path d="M 0 0 L 44 0 M 0 0 L 0 44" stroke="{color}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M 10 10 C 26 10 34 18 34 34" fill="none" stroke="{color}" stroke-width="1.6"/>'
        f'<circle cx="10" cy="10" r="3.5" fill="{color}"/>'
        f"</g>"
    )


def render_season_poster_svg(season: SeasonSpec) -> str:
    """Render a 1600x1600 composite poster combining all 13 week icons of `season`.

    Layout follows the 12+1 philosophy: the 12 Action Weeks orbit clockwise
    around the solar dial while Week 13 (Balance & Rest) anchors the center.
    """
    p = season.palette
    season_weeks = get_weeks_for_season(season.id, season.hemisphere)
    action_weeks = season_weeks[:12]
    balance_week = season_weeks[12]

    cx, cy = 800.0, 865.0
    wheel_r = 528.0
    medallion_scale = 0.6875  # 176px diameter (256 * 0.6875)
    medallion_half = 128.0 * medallion_scale  # 88px
    id_ns = f"poster_{season.hemisphere}_{season.id}_"

    all_defs: list[str] = [
        f"""
        <radialGradient id="poster_bg_{season.hemisphere}_{season.id}" cx="50%" cy="46%" r="65%">
          <stop offset="0%" stop-color="#FFFFFF"/>
          <stop offset="56%" stop-color="{p.paper}"/>
          <stop offset="100%" stop-color="{p.ring_bg}"/>
        </radialGradient>
        <radialGradient id="center_halo_{season.hemisphere}_{season.id}" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="{p.gold}" stop-opacity="0.26"/>
          <stop offset="65%" stop-color="{p.gold}" stop-opacity="0.08"/>
          <stop offset="100%" stop-color="{p.gold}" stop-opacity="0"/>
        </radialGradient>
        """
    ]

    spokes: list[str] = []
    outer_icons: list[str] = []

    for idx, week in enumerate(action_weeks):
        angle_deg = -90.0 + idx * 30.0
        angle_rad = math.radians(angle_deg)
        wx = cx + wheel_r * math.cos(angle_rad)
        wy = cy + wheel_r * math.sin(angle_rad)

        sx1 = cx + 250.0 * math.cos(angle_rad)
        sy1 = cy + 250.0 * math.sin(angle_rad)
        sx2 = cx + (wheel_r - medallion_half - 10.0) * math.cos(angle_rad)
        sy2 = cy + (wheel_r - medallion_half - 10.0) * math.sin(angle_rad)
        spokes.append(
            f'<line x1="{sx1:.1f}" y1="{sy1:.1f}" x2="{sx2:.1f}" y2="{sy2:.1f}" '
            f'stroke="{p.gold}" stroke-width="1.6" stroke-dasharray="4 6" opacity="0.72"/>'
        )

        tx1 = cx + 356.0 * math.cos(angle_rad)
        ty1 = cy + 356.0 * math.sin(angle_rad)
        tx2 = cx + 372.0 * math.cos(angle_rad)
        ty2 = cy + 372.0 * math.sin(angle_rad)
        spokes.append(
            f'<line x1="{tx1:.1f}" y1="{ty1:.1f}" x2="{tx2:.1f}" y2="{ty2:.1f}" '
            f'stroke="{p.primary}" stroke-width="2" opacity="0.45"/>'
        )

        w_defs, w_group = _week_medallion_parts(week, id_prefix=id_ns)
        all_defs.append(w_defs)

        gx = wx - medallion_half
        gy = wy - medallion_half
        caption = escape(f"{week.week_of_season}. {week.title}")
        pill_w = max(136, min(198, len(caption) * 8 + 26))
        pill_x = wx - pill_w / 2.0
        pill_y = wy + medallion_half + 8.0

        outer_icons.append(
            f"""
            <g class="season-week-node" data-week="{week.week_of_year}">
              <g transform="translate({gx:.1f}, {gy:.1f}) scale({medallion_scale:.4f})">
                {w_group}
              </g>
              <rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="24" rx="12"
                    fill="{p.paper}" fill-opacity="0.94" stroke="{p.gold}" stroke-width="1.2"/>
              <text x="{wx:.1f}" y="{pill_y + 16.5:.1f}" text-anchor="middle"
                    font-family="{SANS_FONT}" font-size="13.5" font-weight="600"
                    fill="{p.ink}">{caption}</text>
            </g>
            """
        )

    b_defs, b_group = _week_medallion_parts(balance_week, id_prefix=id_ns)
    all_defs.append(b_defs)
    bx = cx - 128.0
    by = cy - 138.0

    compass_ticks: list[str] = []
    for i in range(72):
        rad = math.radians(i * 5.0)
        r_in = 360.0 if i % 6 == 0 else 364.0
        r_out = 370.0
        x1 = cx + r_in * math.cos(rad)
        y1 = cy + r_in * math.sin(rad)
        x2 = cx + r_out * math.cos(rad)
        y2 = cy + r_out * math.sin(rad)
        compass_ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{p.gold}" stroke-width="1.2" opacity="0.6"/>'
        )

    poster_title = escape(
        f"{season.hemisphere_label} — Perpetual Calendar Season Poster (Weeks {season.week_start}–{season.week_end})"
    )
    header_sub = escape(
        f"WEEKS {season.week_start}–{season.week_end}   ·   {season.gregorian_span.upper()}   ·   {season.astronomical_arc.upper()}"
    )
    balance_motto = escape(balance_week.motto)

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1600" width="1600" height="1600" role="img" aria-label="{poster_title}">
  <title>{poster_title}</title>
  <defs>
    {"".join(all_defs)}
  </defs>

  <!-- Parchment backdrop & engraved border -->
  <rect x="0" y="0" width="1600" height="1600" fill="url(#poster_bg_{season.hemisphere}_{season.id})"/>
  <rect x="38" y="38" width="1524" height="1524" rx="18" fill="none" stroke="{p.primary}" stroke-width="3"/>
  <rect x="50" y="50" width="1500" height="1500" rx="12" fill="none" stroke="{p.gold}" stroke-width="1.4"/>
  {_corner_flourish(64, 64, 1, 1, p.gold)}
  {_corner_flourish(1536, 64, -1, 1, p.gold)}
  {_corner_flourish(64, 1536, 1, -1, p.gold)}
  {_corner_flourish(1536, 1536, -1, -1, p.gold)}

  <!-- Header typography -->
  <text x="800" y="102" text-anchor="middle"
        font-family="{SANS_FONT}" font-size="16" font-weight="600" letter-spacing="5"
        fill="{p.secondary}">{escape(season.hemisphere_label.upper())}</text>
  <text x="800" y="168" text-anchor="middle"
        font-family="{SERIF_FONT}" font-size="70" font-weight="700" letter-spacing="18"
        fill="{p.primary}">{escape(season.name.upper())}</text>
  <text x="800" y="204" text-anchor="middle"
        font-family="{SANS_FONT}" font-size="15.5" font-weight="500" letter-spacing="2.4"
        fill="{p.ink}" opacity="0.82">{header_sub}</text>
  <line x1="420" y1="224" x2="778" y2="224" stroke="{p.gold}" stroke-width="1.6"/>
  <polygon points="800,216 808,224 800,232 792,224" fill="{p.gold}"/>
  <line x1="822" y1="224" x2="1180" y2="224" stroke="{p.gold}" stroke-width="1.6"/>

  <!-- Sacred astronomical dial rings & spokes -->
  <circle cx="{cx:.0f}" cy="{cy:.0f}" r="528" fill="none" stroke="{p.gold}" stroke-width="1.8" opacity="0.55"/>
  <circle cx="{cx:.0f}" cy="{cy:.0f}" r="370" fill="none" stroke="{p.primary}" stroke-width="1.5" opacity="0.32"/>
  <circle cx="{cx:.0f}" cy="{cy:.0f}" r="356" fill="none" stroke="{p.gold}" stroke-width="1.1" stroke-dasharray="4 6" opacity="0.5"/>
  <circle cx="{cx:.0f}" cy="{cy:.0f}" r="250" fill="url(#center_halo_{season.hemisphere}_{season.id})" stroke="{p.gold}" stroke-width="2" opacity="0.85"/>
  <circle cx="{cx:.0f}" cy="{cy:.0f}" r="238" fill="none" stroke="{p.primary}" stroke-width="1.1" stroke-dasharray="3 5" opacity="0.45"/>
  {"".join(compass_ticks)}
  {"".join(spokes)}

  <!-- 12 Action Weeks arranged clockwise around the seasonal dial -->
  {"".join(outer_icons)}

  <!-- Center Sanctuary: Week 13 (Balance & Rest) -->
  <g class="season-balance-center" data-week="{balance_week.week_of_year}">
    <text x="{cx:.0f}" y="{cy - 166:.0f}" text-anchor="middle"
          font-family="{SANS_FONT}" font-size="14" font-weight="700" letter-spacing="3.5"
          fill="{p.secondary}">WEEK 13 · BALANCE &amp; REST</text>
    <g transform="translate({bx:.1f}, {by:.1f})">
      {b_group}
    </g>
    <text x="{cx:.0f}" y="{cy + 148:.0f}" text-anchor="middle"
          font-family="{SERIF_FONT}" font-size="24" font-weight="700" letter-spacing="2.2"
          fill="{p.primary}">{escape(balance_week.title.upper())}</text>
    <text x="{cx:.0f}" y="{cy + 174:.0f}" text-anchor="middle"
          font-family="{SERIF_FONT}" font-style="italic" font-size="13.2"
          fill="{p.ink}" opacity="0.82">{balance_motto}</text>
  </g>

  <!-- Footer colophon -->
  <line x1="220" y1="1520" x2="1380" y2="1520" stroke="{p.gold}" stroke-width="1.2" opacity="0.7"/>
  <text x="800" y="1546" text-anchor="middle"
        font-family="{SANS_FONT}" font-size="13.5" font-weight="500" letter-spacing="2.6"
        fill="{p.ink}" opacity="0.76">12 WEEKS OF ACTION · 1 WEEK OF BALANCE &amp; REST · LIGHT · EARTH · WATER · AIR · STARS · MOON · SUN</text>
</svg>
"""


def render_svg_to_png(svg_path: Path, png_path: Path, *, size: int) -> Path:
    """Rasterize an SVG file into a square PNG using `rsvg-convert`."""
    rsvg = shutil.which("rsvg-convert")
    if rsvg is None:
        raise RuntimeError(
            "`rsvg-convert` was not found on PATH. Install `librsvg2-tools` or run with `--svg-only`."
        )
    png_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            rsvg,
            "--width",
            str(size),
            "--height",
            str(size),
            "--output",
            str(png_path),
            str(svg_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return png_path


def generate_hemisphere_assets(
    output_dir: Path,
    *,
    hemisphere: Hemisphere = DEFAULT_HEMISPHERE,
    export_png: bool = True,
    icon_png_size: int = 512,
    season_png_size: int = 1600,
) -> GeneratedAssets:
    """Generate all 52 weekly icons, 2 festive icons, and 4 seasonal posters for one hemisphere."""
    hemi = validate_hemisphere(hemisphere)
    hemi_dir = hemisphere_assets_root(output_dir, hemi)
    icons_dir = hemi_dir / "icons"
    seasons_dir = hemi_dir / "seasons"
    icons_dir.mkdir(parents=True, exist_ok=True)
    seasons_dir.mkdir(parents=True, exist_ok=True)

    icon_svgs: dict[str, Path] = {}
    icon_pngs: dict[str, Path] = {}
    season_svgs: dict[str, Path] = {}
    season_pngs: dict[str, Path] = {}

    for week in get_weeks(hemi):
        svg_path = icons_dir / f"{week.icon_stem}.svg"
        svg_path.write_text(render_week_icon_svg(week), encoding="utf-8")
        icon_svgs[week.icon_stem] = svg_path
        if export_png:
            png_path = icons_dir / f"{week.icon_stem}.png"
            render_svg_to_png(svg_path, png_path, size=icon_png_size)
            icon_pngs[week.icon_stem] = png_path

    for kind in ("year_day", "leap_day"):
        festive = get_festive_day(kind, hemi)
        svg_path = icons_dir / f"{festive.icon_stem}.svg"
        svg_path.write_text(render_festive_icon_svg(festive), encoding="utf-8")
        icon_svgs[festive.icon_stem] = svg_path
        if export_png:
            png_path = icons_dir / f"{festive.icon_stem}.png"
            render_svg_to_png(svg_path, png_path, size=icon_png_size)
            icon_pngs[festive.icon_stem] = png_path

    for season in get_seasons(hemi):
        svg_path = seasons_dir / f"{season.id}.svg"
        svg_path.write_text(render_season_poster_svg(season), encoding="utf-8")
        season_svgs[season.id] = svg_path
        if export_png:
            png_path = seasons_dir / f"{season.id}.png"
            render_svg_to_png(svg_path, png_path, size=season_png_size)
            season_pngs[season.id] = png_path

    logger.info(
        "Generated %d icons and %d season posters for hemisphere=%s in %s (png=%s)",
        len(icon_svgs),
        len(season_svgs),
        hemi,
        hemi_dir,
        export_png,
    )
    return GeneratedAssets(
        hemisphere=hemi,
        output_dir=hemi_dir,
        icon_svgs=icon_svgs,
        icon_pngs=icon_pngs,
        season_svgs=season_svgs,
        season_pngs=season_pngs,
    )


def generate_all_assets(
    output_dir: Path,
    *,
    hemisphere: HemisphereTarget = "both",
    export_png: bool = True,
    icon_png_size: int = 512,
    season_png_size: int = 1600,
) -> dict[Hemisphere, GeneratedAssets]:
    """Generate icons and season posters for one hemisphere or both hemispheres."""
    targets: tuple[Hemisphere, ...] = (
        HEMISPHERES if hemisphere == "both" else (validate_hemisphere(hemisphere),)
    )
    return {
        hemi: generate_hemisphere_assets(
            output_dir,
            hemisphere=hemi,
            export_png=export_png,
            icon_png_size=icon_png_size,
            season_png_size=season_png_size,
        )
        for hemi in targets
    }
