"""Tests for the static website builder and Gregorian synchronization payload."""

from __future__ import annotations

import json
from pathlib import Path

from perpetual_calendar.site_builder import build_static_site


def test_build_static_site_generates_self_contained_bundle(
    tmp_assets_dir: Path, tmp_site_dir: Path
) -> None:
    built = build_static_site(
        tmp_site_dir,
        assets_dir=tmp_assets_dir,
        start_year=1,
        end_year=2,
        export_png=False,
    )

    assert built.index_html.exists()
    assert built.styles_css.exists()
    assert built.app_js.exists()
    assert built.data_json.exists()
    assert (built.assets_dir / "icons" / "week_01.svg").exists()
    assert (built.assets_dir / "icons" / "week_52.svg").exists()
    assert (built.assets_dir / "icons" / "festive_year.svg").exists()
    assert (built.assets_dir / "icons" / "festive_leap.svg").exists()
    assert (built.assets_dir / "seasons" / "spring.svg").exists()
    assert (built.assets_dir / "seasons" / "winter.svg").exists()

    html = built.index_html.read_text(encoding="utf-8")
    assert 'id="almanac-bootstrap"' in html
    assert "styles.css" in html
    assert "app.js" in html

    data = json.loads(built.data_json.read_text(encoding="utf-8"))
    assert data["epochGregorian"] == "2026-09-21"
    assert len(data["seasons"]) == 4
    assert len(data["daysOfWeek"]) == 7
    assert len(data["weeks"]) == 52
    assert set(data["precomputedYears"].keys()) == {"1", "2"}

    # Year 1: Common year (no leap festive day, Year Day on 2027-09-20)
    y1 = data["precomputedYears"]["1"]
    assert y1["isLeapYear"] is False
    assert y1["leapFestiveDay"] is None
    assert y1["yearFestiveDay"]["gregorian"] == "2027-09-20"
    assert y1["seasons"][0]["weeks"][0]["days"][0]["gregorian"] == "2026-09-21"
    assert y1["seasons"][0]["weeks"][0]["days"][0]["dayName"] == "Day of Light"

    # Year 2: Leap year (Leap Festive Day on 2028-03-21, Autumn starts 2028-03-22)
    y2 = data["precomputedYears"]["2"]
    assert y2["isLeapYear"] is True
    assert y2["leapFestiveDay"]["gregorian"] == "2028-03-21"
    assert y2["leapFestiveDay"]["dayName"] == "Day of the Great Turning"
    assert y2["seasons"][2]["weeks"][0]["days"][0]["gregorian"] == "2028-03-22"
    assert y2["yearFestiveDay"]["gregorian"] == "2028-09-20"
