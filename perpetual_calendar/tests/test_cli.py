"""Tests for CLI entrypoints with South and North hemisphere parameters."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from perpetual_calendar.cli import main_assets, main_lookup, main_site


def test_lookup_epoch_date_south_and_north_json(
    tmp_assets_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # South (default)
    rc_s = main_lookup(
        ["20260921", "--assets-dir", str(tmp_assets_dir), "--svg-only", "--json"]
    )
    assert rc_s == 0
    south = json.loads(capsys.readouterr().out)
    assert south["hemisphere"] == "south"
    assert south["gregorian_date"] == "2026-09-21"
    assert south["gregorian_weekday"] == "Monday"
    assert south["perpetual_year"] == 1
    assert south["day_of_week"] == "Day of Light"
    assert south["week_of_year"] == 1
    assert south["season"] == "Spring"
    assert south["week_title"] == "Equinox Dawn"
    assert Path(south["icon_svg_path"]).exists()
    assert "/south/icons/week_01.svg" in south["icon_svg_path"]

    # North
    rc_n = main_lookup(
        [
            "20260921",
            "--hemisphere",
            "north",
            "--assets-dir",
            str(tmp_assets_dir),
            "--svg-only",
            "--json",
        ]
    )
    assert rc_n == 0
    north = json.loads(capsys.readouterr().out)
    assert north["hemisphere"] == "north"
    assert north["perpetual_year"] == 1
    assert north["day_of_week"] == "Day of Light"
    assert north["week_of_year"] == 1
    assert north["season"] == "Autumn"
    assert north["week_title"] == "Equinox Line"
    assert north["astronomical_marker"] == "Autumn Equinox · New Year"
    assert Path(north["icon_svg_path"]).exists()
    assert "/north/icons/week_01.svg" in north["icon_svg_path"]


def test_lookup_leap_festive_day_north_json(
    tmp_assets_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rc = main_lookup(
        [
            "20280321",
            "--hemisphere",
            "north",
            "--assets-dir",
            str(tmp_assets_dir),
            "--svg-only",
            "--json",
        ]
    )
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["hemisphere"] == "north"
    assert payload["perpetual_year"] == 2
    assert payload["is_leap_year"] is True
    assert payload["is_festive_day"] is True
    assert payload["festive_kind"] == "leap_day"
    assert payload["astronomical_marker"] == "Spring Equinox · Leap Festive Day"
    assert Path(payload["icon_svg_path"]).exists()


def test_lookup_today_rich_output_north(
    tmp_assets_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rc = main_lookup(
        [
            "--today",
            "--hemisphere",
            "north",
            "--assets-dir",
            str(tmp_assets_dir),
            "--svg-only",
        ]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "Northern Hemisphere" in out
    assert "Icon SVG" in out


def test_lookup_invalid_args_and_date(tmp_assets_dir: Path) -> None:
    assert main_lookup(["--today", "20260921"]) == 2
    assert main_lookup([]) == 2
    assert main_lookup(["20260921", "--hemisphere", "west"]) == 2
    assert main_lookup(["2026-09-21", "--assets-dir", str(tmp_assets_dir)]) == 1


def test_assets_and_site_cli_dual_hemisphere_svg_only(
    tmp_assets_dir: Path, tmp_site_dir: Path
) -> None:
    assert (
        main_assets(
            ["--output", str(tmp_assets_dir), "--hemisphere", "both", "--svg-only"]
        )
        == 0
    )
    assert (tmp_assets_dir / "south" / "icons" / "week_52.svg").exists()
    assert (tmp_assets_dir / "north" / "icons" / "week_52.svg").exists()
    assert (tmp_assets_dir / "south" / "seasons" / "winter.svg").exists()
    assert (tmp_assets_dir / "north" / "seasons" / "spring.svg").exists()

    assert (
        main_site(
            [
                "--output",
                str(tmp_site_dir),
                "--assets-dir",
                str(tmp_assets_dir),
                "--hemisphere",
                "north",
                "--start-year",
                "1",
                "--end-year",
                "2",
                "--svg-only",
            ]
        )
        == 0
    )
    assert (tmp_site_dir / "index.html").exists()
    data = json.loads((tmp_site_dir / "data" / "calendar_data.json").read_text("utf-8"))
    assert data["defaultHemisphere"] == "north"
    assert set(data["hemispheres"].keys()) == {"south", "north"}
