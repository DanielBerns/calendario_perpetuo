"""Tests for SVG/PNG generation across both Southern and Northern hemispheres."""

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
    HEMISPHERES,
    get_festive_day,
    get_seasons,
    get_weeks,
    get_weeks_for_season,
)


def test_all_52_week_icons_are_valid_unique_svgs_per_hemisphere() -> None:
    for hemi in HEMISPHERES:
        rendered: list[str] = []
        for week in get_weeks(hemi):
            svg = render_week_icon_svg(week)
            root = ET.fromstring(svg)
            assert root.tag.endswith("svg")
            assert f"W{week.week_of_year:02d}" in svg
            rendered.append(svg)
        assert len(set(rendered)) == 52


def test_festive_icons_are_valid_svgs_both_hemispheres() -> None:
    for hemi in HEMISPHERES:
        year_svg = render_festive_icon_svg(get_festive_day("year_day", hemi))
        leap_svg = render_festive_icon_svg(get_festive_day("leap_day", hemi))
        assert ET.fromstring(year_svg).tag.endswith("svg")
        assert ET.fromstring(leap_svg).tag.endswith("svg")
        assert "DAY OF TIME" in year_svg
        assert "LEAP DAY" in leap_svg


def test_season_posters_embed_all_13_week_icons_both_hemispheres() -> None:
    for hemi in HEMISPHERES:
        prefix = "SOUTHERN" if hemi == "south" else "NORTHERN"
        for season in get_seasons(hemi):
            svg = render_season_poster_svg(season)
            root = ET.fromstring(svg)
            assert root.tag.endswith("svg")
            assert prefix in svg
            assert season.name.upper() in svg
            for week in get_weeks_for_season(season.id, hemi):
                assert f'data-week="{week.week_of_year}"' in svg
                escaped_title = week.title.replace("&", "&amp;")
                assert escaped_title in svg or escaped_title.upper() in svg


def test_generate_all_assets_both_hemispheres_svg_only(tmp_assets_dir: Path) -> None:
    generated_map = generate_all_assets(
        tmp_assets_dir, hemisphere="both", export_png=False
    )
    assert set(generated_map.keys()) == {"south", "north"}
    for hemi, generated in generated_map.items():
        assert generated.hemisphere == hemi
        assert len(generated.icon_svgs) == 54
        assert len(generated.season_svgs) == 4
        assert len(generated.icon_pngs) == 0
        for path in (*generated.icon_svgs.values(), *generated.season_svgs.values()):
            assert path.exists()
            assert path.stat().st_size > 500


@pytest.mark.skipif(
    shutil.which("rsvg-convert") is None, reason="rsvg-convert not installed"
)
def test_generate_single_hemisphere_with_png_export(tmp_assets_dir: Path) -> None:
    generated_map = generate_all_assets(
        tmp_assets_dir,
        hemisphere="north",
        export_png=True,
        icon_png_size=128,
        season_png_size=400,
    )
    assert set(generated_map.keys()) == {"north"}
    north = generated_map["north"]
    assert len(north.icon_pngs) == 54
    assert len(north.season_pngs) == 4
    for path in (*north.icon_pngs.values(), *north.season_pngs.values()):
        assert path.exists()
        assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
