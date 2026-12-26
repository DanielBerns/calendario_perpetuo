"""Tests for SVG/PNG generation of 52 week icons, 2 festive icons, and 4 season posters."""

from __future__ import annotations

import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from perpetual_calendar.artwork import (
    generate_all_assets,
    render_festive_icon_svg,
    render_season_poster_svg,
    render_week_icon_svg,
)
from perpetual_calendar.weeks_catalog import (
    FESTIVE_LEAP_DAY,
    FESTIVE_YEAR_DAY,
    SEASONS,
    WEEKS,
    WEEKS_BY_SEASON,
)


def test_all_52_week_icons_are_valid_unique_svgs() -> None:
    rendered: list[str] = []
    for week in WEEKS:
        svg = render_week_icon_svg(week)
        root = ET.fromstring(svg)
        assert root.tag.endswith("svg")
        assert f"W{week.week_of_year:02d}" in svg
        rendered.append(svg)
    assert len(set(rendered)) == 52


def test_festive_icons_are_valid_svgs() -> None:
    year_svg = render_festive_icon_svg(FESTIVE_YEAR_DAY)
    leap_svg = render_festive_icon_svg(FESTIVE_LEAP_DAY)
    assert ET.fromstring(year_svg).tag.endswith("svg")
    assert ET.fromstring(leap_svg).tag.endswith("svg")
    assert "DAY OF TIME" in year_svg
    assert "LEAP DAY" in leap_svg


def test_season_posters_embed_all_13_week_icons() -> None:
    for season in SEASONS:
        svg = render_season_poster_svg(season)
        root = ET.fromstring(svg)
        assert root.tag.endswith("svg")
        assert season.name.upper() in svg
        for week in WEEKS_BY_SEASON[season.id]:
            assert f'data-week="{week.week_of_year}"' in svg
            escaped_title = week.title.replace("&", "&amp;")
            assert escaped_title in svg or escaped_title.upper() in svg


def test_generate_all_assets_svg_only(tmp_assets_dir: Path) -> None:
    generated = generate_all_assets(tmp_assets_dir, export_png=False)
    assert len(generated.icon_svgs) == 54
    assert len(generated.season_svgs) == 4
    assert len(generated.icon_pngs) == 0
    assert len(generated.season_pngs) == 0
    for path in (*generated.icon_svgs.values(), *generated.season_svgs.values()):
        assert path.exists()
        assert path.stat().st_size > 500


@pytest.mark.skipif(
    shutil.which("rsvg-convert") is None, reason="rsvg-convert not installed"
)
def test_generate_all_assets_with_png_export(tmp_assets_dir: Path) -> None:
    generated = generate_all_assets(
        tmp_assets_dir,
        export_png=True,
        icon_png_size=128,
        season_png_size=400,
    )
    assert len(generated.icon_pngs) == 54
    assert len(generated.season_pngs) == 4
    for path in (*generated.icon_pngs.values(), *generated.season_pngs.values()):
        assert path.exists()
        assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
