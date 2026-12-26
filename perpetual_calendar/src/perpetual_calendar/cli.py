"""CLI entrypoints for date lookup, asset generation, and static website building."""

from __future__ import annotations

import argparse
import json
import logging
import shutil
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from perpetual_calendar.artwork import (
    HemisphereTarget,
    generate_all_assets,
    hemisphere_assets_root,
    render_festive_icon_svg,
    render_season_poster_svg,
    render_svg_to_png,
    render_week_icon_svg,
)
from perpetual_calendar.calendar_core import (
    PerpetualDate,
    gregorian_to_perpetual,
    parse_yyyymmdd,
)
from perpetual_calendar.config import load_config
from perpetual_calendar.weeks_catalog import (
    HEMISPHERE_DISPLAY_NAMES,
    validate_hemisphere,
)

logger = logging.getLogger(__name__)


def _configure_logging(level_name: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level_name.upper(), logging.INFO),
        format="%(levelname)s %(name)s: %(message)s",
    )


def _ensure_lookup_assets(
    pdate: PerpetualDate,
    assets_dir: Path,
    *,
    export_png: bool,
    icon_png_size: int,
    season_png_size: int,
) -> tuple[Path, Path | None, Path | None, Path | None]:
    """Ensure the icon (and season poster when applicable) exist on disk for `pdate`."""
    hemi_root = hemisphere_assets_root(assets_dir, pdate.hemisphere)
    icons_dir = hemi_root / "icons"
    seasons_dir = hemi_root / "seasons"
    icons_dir.mkdir(parents=True, exist_ok=True)
    seasons_dir.mkdir(parents=True, exist_ok=True)

    icon_svg = icons_dir / f"{pdate.icon_stem}.svg"
    if not icon_svg.exists():
        if pdate.festive_day is not None:
            icon_svg.write_text(
                render_festive_icon_svg(pdate.festive_day), encoding="utf-8"
            )
        elif pdate.week_spec is not None:
            icon_svg.write_text(render_week_icon_svg(pdate.week_spec), encoding="utf-8")

    icon_png: Path | None = None
    candidate_icon_png = icons_dir / f"{pdate.icon_stem}.png"
    if candidate_icon_png.exists():
        icon_png = candidate_icon_png
    elif export_png and shutil.which("rsvg-convert") is not None:
        icon_png = render_svg_to_png(icon_svg, candidate_icon_png, size=icon_png_size)

    season_svg: Path | None = None
    season_png: Path | None = None
    if pdate.season is not None:
        season_svg = seasons_dir / f"{pdate.season.id}.svg"
        if not season_svg.exists():
            season_svg.write_text(
                render_season_poster_svg(pdate.season), encoding="utf-8"
            )
        candidate_season_png = seasons_dir / f"{pdate.season.id}.png"
        if candidate_season_png.exists():
            season_png = candidate_season_png
        elif export_png and shutil.which("rsvg-convert") is not None:
            season_png = render_svg_to_png(
                season_svg, candidate_season_png, size=season_png_size
            )

    return icon_svg, icon_png, season_svg, season_png


def build_lookup_payload(
    pdate: PerpetualDate,
    *,
    icon_svg: Path,
    icon_png: Path | None,
    season_svg: Path | None,
    season_png: Path | None,
) -> dict[str, Any]:
    """Serialize a PerpetualDate lookup result into a JSON-ready dictionary."""
    return {
        "gregorian_date": pdate.gregorian_date.isoformat(),
        "gregorian_yyyymmdd": pdate.gregorian_date.strftime("%Y%m%d"),
        "gregorian_weekday": pdate.gregorian_weekday,
        "hemisphere": pdate.hemisphere,
        "hemisphere_name": HEMISPHERE_DISPLAY_NAMES[pdate.hemisphere],
        "perpetual_year": pdate.year,
        "is_leap_year": pdate.is_leap_year,
        "day_of_year": pdate.day_of_year,
        "is_festive_day": pdate.is_festive_day,
        "festive_kind": pdate.festive_day.kind if pdate.festive_day else None,
        "day_of_week": pdate.display_day_name,
        "day_of_week_number": pdate.day_of_week.number if pdate.day_of_week else None,
        "week_of_year": pdate.week_of_year,
        "week_of_season": pdate.week_of_season,
        "week_title": (
            pdate.week_spec.title
            if pdate.week_spec is not None
            else (pdate.festive_day.name if pdate.festive_day else None)
        ),
        "week_motto": (
            pdate.week_spec.motto
            if pdate.week_spec is not None
            else (pdate.festive_day.motto if pdate.festive_day else None)
        ),
        "is_balance_week": pdate.is_balance_week,
        "season": pdate.season.name if pdate.season else "Festive Day (Out of Season)",
        "season_id": pdate.season.id if pdate.season else None,
        "astronomical_marker": pdate.astronomical_marker,
        "icon_stem": pdate.icon_stem,
        "icon_svg_path": str(icon_svg),
        "icon_png_path": str(icon_png) if icon_png is not None else None,
        "season_poster_svg_path": str(season_svg) if season_svg is not None else None,
        "season_poster_png_path": str(season_png) if season_png is not None else None,
    }


def _render_rich_lookup(
    pdate: PerpetualDate,
    *,
    icon_svg: Path,
    icon_png: Path | None,
    season_svg: Path | None,
    season_png: Path | None,
    console: Console,
) -> None:
    if pdate.festive_day is not None:
        border_color = "magenta" if pdate.festive_day.kind == "leap_day" else "yellow"
        crest = f"{pdate.festive_day.symbol}  {pdate.festive_day.name}"
        motto = pdate.festive_day.motto
        season_display = f"Festive Day · {pdate.festive_day.subtitle}"
        week_display = "Outside the 52-week cycle (Festive Day)"
        day_display = f"{pdate.festive_day.symbol} {pdate.festive_day.name}"
    else:
        assert pdate.season is not None
        assert pdate.week_spec is not None
        assert pdate.day_of_week is not None
        color_map = {
            "spring": "green",
            "summer": "dark_orange",
            "autumn": "red",
            "winter": "blue",
        }
        border_color = "gold1" if pdate.is_balance_week else color_map[pdate.season.id]
        crest = f"{pdate.week_spec.symbol}  W{pdate.week_spec.week_of_year:02d} · {pdate.week_spec.title}"
        motto = pdate.week_spec.motto
        season_display = f"{pdate.season.name} ({pdate.season.hemisphere_label} · {pdate.season.gregorian_span})"
        balance_suffix = "  ★ Balance & Rest Week" if pdate.is_balance_week else ""
        week_display = (
            f"Week {pdate.week_of_season} of {pdate.season.name} "
            f"(Week {pdate.week_of_year} of 52){balance_suffix}"
        )
        day_display = (
            f"{pdate.day_of_week.symbol} {pdate.day_of_week.name} "
            f"(Day {pdate.day_of_week.number} of 7 · {pdate.day_of_week.element})"
        )

    hemi_name = HEMISPHERE_DISPLAY_NAMES[pdate.hemisphere]
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan", justify="right", no_wrap=True)
    table.add_column()

    table.add_row("Hemisphere", hemi_name)
    table.add_row(
        "Western Date",
        f"{pdate.gregorian_weekday}, {pdate.gregorian_date.strftime('%B %d, %Y')} ({pdate.gregorian_date.isoformat()})",
    )
    table.add_row(
        "Perpetual Year",
        f"Year {pdate.year} ({'Leap Year · 366 days · 2 Festive Days' if pdate.is_leap_year else 'Common Year · 365 days · 1 Festive Day'}) · Day {pdate.day_of_year}",
    )
    table.add_row("Day of Week", day_display)
    table.add_row("Week Number", week_display)
    table.add_row("Season", season_display)
    table.add_row("Week Icon Emblem", f'{crest} — "{motto}"')
    if pdate.astronomical_marker is not None:
        table.add_row("Astronomical", f"✦ {pdate.astronomical_marker}")
    if pdate.is_balance_week and pdate.day_of_week is not None:
        table.add_row(
            "Balance Focus",
            f"{pdate.day_of_week.balance_focus}: {pdate.day_of_week.balance_prompt}",
        )
    table.add_row("Icon SVG", str(icon_svg))
    if icon_png is not None:
        table.add_row("Icon PNG", str(icon_png))
    if season_svg is not None:
        table.add_row("Season Poster SVG", str(season_svg))
    if season_png is not None:
        table.add_row("Season Poster PNG", str(season_png))

    title = Text(f"Perpetual Calendar · {hemi_name}", style="bold")
    console.print(Panel(table, title=title, border_style=border_color, expand=False))


def main_lookup(argv: Sequence[str] | None = None) -> int:
    """Entrypoint for `perpetual-date`: look up `--today` or `YYYYMMDD`."""
    parser = argparse.ArgumentParser(
        prog="perpetual-date",
        description="Look up the perpetual day of the week, week number, week icon, and season for --today or a YYYYMMDD date.",
    )
    parser.add_argument(
        "date_str",
        nargs="?",
        help="Gregorian date string in YYYYMMDD format (e.g., 20260921).",
    )
    parser.add_argument(
        "--today",
        action="store_true",
        help="Use today's local Gregorian date.",
    )
    parser.add_argument(
        "--hemisphere",
        choices=("south", "north"),
        default=None,
        help="Hemisphere for seasonal naming, motifs, and astronomical markers (default: south).",
    )
    parser.add_argument(
        "--assets-dir",
        type=Path,
        default=None,
        help="Base directory containing (or to store) generated hemisphere SVG/PNG icons and posters.",
    )
    parser.add_argument(
        "--svg-only",
        action="store_true",
        help="Do not render missing PNG files if only SVG is needed.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit machine-readable JSON output.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Optional path to YAML settings file.",
    )

    try:
        args = parser.parse_args(argv)
        config = load_config(config_path=args.config)
        _configure_logging(config.logging.level)

        if args.today and args.date_str is not None:
            parser.error("Provide either --today or a YYYYMMDD date string, not both.")
        if not args.today and args.date_str is None:
            parser.error("Provide --today or a YYYYMMDD date string (e.g., 20260921).")

        hemisphere = validate_hemisphere(args.hemisphere or config.calendar.hemisphere)
        target_date = date.today() if args.today else parse_yyyymmdd(args.date_str)
        pdate = gregorian_to_perpetual(target_date, hemisphere=hemisphere)

        assets_dir = args.assets_dir or config.assets.output_dir
        export_png = config.assets.export_png and not args.svg_only
        icon_svg, icon_png, season_svg, season_png = _ensure_lookup_assets(
            pdate,
            assets_dir,
            export_png=export_png,
            icon_png_size=config.assets.icon_png_size,
            season_png_size=config.assets.season_png_size,
        )

        if args.as_json:
            payload = build_lookup_payload(
                pdate,
                icon_svg=icon_svg,
                icon_png=icon_png,
                season_svg=season_svg,
                season_png=season_png,
            )
            sys.stdout.write(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
        else:
            _render_rich_lookup(
                pdate,
                icon_svg=icon_svg,
                icon_png=icon_png,
                season_svg=season_svg,
                season_png=season_png,
                console=Console(),
            )
        return 0
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 1
    except Exception:
        logger.exception("Date lookup failed")
        return 1


def main_assets(argv: Sequence[str] | None = None) -> int:
    """Entrypoint for `perpetual-assets`: generate icons and season posters."""
    parser = argparse.ArgumentParser(
        prog="perpetual-assets",
        description="Generate 52 weekly icons, 2 festive day icons, and 4 seasonal composite pictures per hemisphere (SVG + PNG).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Destination directory for generated assets (default: assets/).",
    )
    parser.add_argument(
        "--hemisphere",
        choices=("south", "north", "both"),
        default="both",
        help="Which hemisphere asset set to generate (default: both).",
    )
    parser.add_argument(
        "--svg-only",
        action="store_true",
        help="Generate vector SVG files only without PNG rasterization.",
    )
    parser.add_argument(
        "--icon-size",
        type=int,
        default=None,
        help="PNG width/height in pixels for icons (default: 512).",
    )
    parser.add_argument(
        "--season-size",
        type=int,
        default=None,
        help="PNG width/height in pixels for season composite posters (default: 1600).",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Optional path to YAML settings file.",
    )

    try:
        args = parser.parse_args(argv)
        config = load_config(config_path=args.config)
        _configure_logging(config.logging.level)

        out_dir = args.output or config.assets.output_dir
        export_png = config.assets.export_png and not args.svg_only
        target: HemisphereTarget = args.hemisphere
        generated_map = generate_all_assets(
            out_dir,
            hemisphere=target,
            export_png=export_png,
            icon_png_size=args.icon_size or config.assets.icon_png_size,
            season_png_size=args.season_size or config.assets.season_png_size,
        )
        console = Console()
        for hemi, generated in generated_map.items():
            console.print(
                f"[bold green]Generated {HEMISPHERE_DISPLAY_NAMES[hemi]} assets in[/bold green] {generated.output_dir}\n"
                f"  • Weekly & festive icons: {len(generated.icon_svgs)} SVG"
                f"{f', {len(generated.icon_pngs)} PNG' if generated.icon_pngs else ''}\n"
                f"  • Season composite posters: {len(generated.season_svgs)} SVG"
                f"{f', {len(generated.season_pngs)} PNG' if generated.season_pngs else ''}"
            )
        return 0
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 1
    except Exception:
        logger.exception("Asset generation failed")
        return 1


def main_site(argv: Sequence[str] | None = None) -> int:
    """Entrypoint for `perpetual-site`: generate the synchronized static website."""
    from perpetual_calendar.site_builder import build_static_site

    parser = argparse.ArgumentParser(
        prog="perpetual-site",
        description="Generate a self-contained static website with the perpetual calendar synced to the Western calendar and a live South/North hemisphere toggle.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output directory for the generated website (default: site/).",
    )
    parser.add_argument(
        "--assets-dir",
        type=Path,
        default=None,
        help="Directory of generated icons and season posters (auto-generated if absent).",
    )
    parser.add_argument(
        "--hemisphere",
        choices=("south", "north"),
        default=None,
        help="Default initial hemisphere displayed when opening the website (default: south).",
    )
    parser.add_argument(
        "--start-year",
        type=int,
        default=None,
        help="First Perpetual Year to precompute into calendar_data.json (default: 1).",
    )
    parser.add_argument(
        "--end-year",
        type=int,
        default=None,
        help="Last Perpetual Year to precompute into calendar_data.json (default: 6).",
    )
    parser.add_argument(
        "--default-year",
        type=int,
        default=None,
        help="Default Perpetual Year shown when outside precomputed range (default: 1).",
    )
    parser.add_argument(
        "--svg-only",
        action="store_true",
        help="Generate SVG assets only if assets need to be built.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Optional path to YAML settings file.",
    )

    try:
        args = parser.parse_args(argv)
        config = load_config(config_path=args.config)
        _configure_logging(config.logging.level)

        default_hemi = validate_hemisphere(
            args.hemisphere or config.site.default_hemisphere
        )
        built = build_static_site(
            args.output or config.site.output_dir,
            assets_dir=args.assets_dir or config.assets.output_dir,
            site_title=config.site.title,
            default_hemisphere=default_hemi,
            default_year=args.default_year or config.site.default_year,
            start_year=args.start_year or config.site.precomputed_start_year,
            end_year=args.end_year or config.site.precomputed_end_year,
            export_png=config.assets.export_png and not args.svg_only,
            icon_png_size=config.assets.icon_png_size,
            season_png_size=config.assets.season_png_size,
        )
        console = Console()
        console.print(
            f"[bold green]Dual-hemisphere static website built at[/bold green] {built.output_dir}\n"
            f"  • Default hemisphere: {HEMISPHERE_DISPLAY_NAMES[built.default_hemisphere]} (live South/North toggle enabled)\n"
            f"  • Entry page: {built.index_html}\n"
            f"  • Calendar JSON: {built.data_json}\n"
            f"  • Preview locally: python3 -m http.server 8000 --directory {built.output_dir}"
        )
        return 0
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 1
    except Exception:
        logger.exception("Static site generation failed")
        return 1
