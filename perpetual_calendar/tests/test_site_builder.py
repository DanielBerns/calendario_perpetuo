"""Tests for the dual-hemisphere static website builder and sync payload."""

from __future__ import annotations

import json
from pathlib import Path

from perpetual_calendar.site_builder import build_static_site


def test_build_static_site_generates_dual_hemisphere_bundle(
    tmp_assets_dir: Path, tmp_site_dir: Path
) -> None:
    built = build_static_site(
        tmp_site_dir,
        assets_dir=tmp_assets_dir,
        default_hemisphere="north",
        start_year=1,
        end_year=2,
        export_png=False,
    )

    assert built.default_hemisphere == "north"
    assert built.index_html.exists()
    assert built.styles_css.exists()
    assert built.app_js.exists()
    assert built.data_json.exists()

    for hemi in ("south", "north"):
        assert (built.assets_dir / hemi / "icons" / "week_01.svg").exists()
        assert (built.assets_dir / hemi / "icons" / "week_52.svg").exists()
        assert (built.assets_dir / hemi / "icons" / "festive_year.svg").exists()
        assert (built.assets_dir / hemi / "icons" / "festive_leap.svg").exists()
        assert (built.assets_dir / hemi / "seasons" / "spring.svg").exists()
        assert (built.assets_dir / hemi / "seasons" / "winter.svg").exists()

    html = built.index_html.read_text(encoding="utf-8")
    assert 'id="almanac-bootstrap"' in html
    assert 'data-hemisphere="south"' in html
    assert 'data-hemisphere="north"' in html

    data = json.loads(built.data_json.read_text(encoding="utf-8"))
    assert data["epochGregorian"] == "2026-09-21"
    assert data["defaultHemisphere"] == "north"
    assert set(data["hemispheres"].keys()) == {"south", "north"}

    # South Year 1 starts in Spring; North Year 1 starts in Autumn on the same date
    south_y1 = data["hemispheres"]["south"]["precomputedYears"]["1"]
    north_y1 = data["hemispheres"]["north"]["precomputedYears"]["1"]
    assert south_y1["seasons"][0]["seasonId"] == "spring"
    assert north_y1["seasons"][0]["seasonId"] == "autumn"
    assert south_y1["seasons"][0]["weeks"][0]["days"][0]["gregorian"] == "2026-09-21"
    assert north_y1["seasons"][0]["weeks"][0]["days"][0]["gregorian"] == "2026-09-21"
    assert south_y1["seasons"][0]["weeks"][0]["days"][0]["dayName"] == "Day of Light"
    assert north_y1["seasons"][0]["weeks"][0]["days"][0]["dayName"] == "Day of Light"

    # Year 2 Leap Day is 2028-03-21 in both hemispheres, with opposite equinox markers
    south_y2 = data["hemispheres"]["south"]["precomputedYears"]["2"]
    north_y2 = data["hemispheres"]["north"]["precomputedYears"]["2"]
    assert south_y2["leapFestiveDay"]["gregorian"] == "2028-03-21"
    assert north_y2["leapFestiveDay"]["gregorian"] == "2028-03-21"
    assert "Autumn Equinox" in south_y2["leapFestiveDay"]["marker"]
    assert "Spring Equinox" in north_y2["leapFestiveDay"]["marker"]
    assert north_y2["seasons"][2]["seasonId"] == "spring"
    assert north_y2["seasons"][2]["weeks"][0]["days"][0]["gregorian"] == "2028-03-22"
