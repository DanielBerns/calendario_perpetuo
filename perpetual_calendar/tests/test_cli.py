"""Tests for CLI entrypoints (`perpetual-date`, `perpetual-assets`, `perpetual-site`)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from perpetual_calendar.cli import main_assets, main_lookup, main_site


def test_lookup_epoch_date_json(
    tmp_assets_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rc = main_lookup(
        ["20260921", "--assets-dir", str(tmp_assets_dir), "--svg-only", "--json"]
    )
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["gregorian_date"] == "2026-09-21"
    assert payload["gregorian_weekday"] == "Monday"
    assert payload["perpetual_year"] == 1
    assert payload["day_of_week"] == "Day of Light"
    assert payload["week_of_year"] == 1
    assert payload["week_of_season"] == 1
    assert payload["season"] == "Spring"
    assert Path(payload["icon_svg_path"]).exists()
    assert Path(payload["season_poster_svg_path"]).exists()


def test_lookup_leap_festive_day_json(
    tmp_assets_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rc = main_lookup(
        ["20280321", "--assets-dir", str(tmp_assets_dir), "--svg-only", "--json"]
    )
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["perpetual_year"] == 2
    assert payload["is_leap_year"] is True
    assert payload["is_festive_day"] is True
    assert payload["festive_kind"] == "leap_day"
    assert payload["day_of_week"] == "Day of the Great Turning"
    assert payload["icon_stem"] == "festive_leap"
    assert Path(payload["icon_svg_path"]).exists()


def test_lookup_today_rich_output(
    tmp_assets_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rc = main_lookup(["--today", "--assets-dir", str(tmp_assets_dir), "--svg-only"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Perpetual Calendar" in out
    assert "Icon SVG" in out


def test_lookup_invalid_args_and_date(tmp_assets_dir: Path) -> None:
    assert main_lookup(["--today", "20260921"]) == 2
    assert main_lookup([]) == 2
    assert main_lookup(["2026-09-21", "--assets-dir", str(tmp_assets_dir)]) == 1


def test_assets_and_site_cli_svg_only(tmp_assets_dir: Path, tmp_site_dir: Path) -> None:
    assert main_assets(["--output", str(tmp_assets_dir), "--svg-only"]) == 0
    assert (tmp_assets_dir / "icons" / "week_52.svg").exists()
    assert (tmp_assets_dir / "seasons" / "winter.svg").exists()

    assert (
        main_site(
            [
                "--output",
                str(tmp_site_dir),
                "--assets-dir",
                str(tmp_assets_dir),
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
    assert (tmp_site_dir / "data" / "calendar_data.json").exists()
