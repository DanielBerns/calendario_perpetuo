"""Comprehensive tests for the dual-hemisphere perpetual calendar mathematical engine."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from perpetual_calendar.calendar_core import (
    EPOCH_GREGORIAN,
    generate_year_days,
    generate_year_schedule,
    gregorian_to_perpetual,
    is_perpetual_leap_year,
    parse_yyyymmdd,
    perpetual_to_gregorian,
    perpetual_year_bounds,
)
from perpetual_calendar.weeks_catalog import (
    DAYS_OF_WEEK,
    HEMISPHERES,
    get_seasons,
    get_weeks,
    validate_hemisphere,
)


def test_catalog_invariants_both_hemispheres() -> None:
    assert len(DAYS_OF_WEEK) == 7
    assert [d.name for d in DAYS_OF_WEEK] == [
        "Day of Light",
        "Day of the Earth",
        "Day of the Water",
        "Day of the Air",
        "Day of the Stars",
        "Day of the Moon",
        "Day of the Sun",
    ]

    for hemi in HEMISPHERES:
        seasons = get_seasons(hemi)
        weeks = get_weeks(hemi)
        assert len(seasons) == 4
        assert len(weeks) == 52
        assert len({w.title for w in weeks}) == 52
        assert [w.week_of_year for w in weeks if w.is_balance_week] == [13, 26, 39, 52]

    assert [s.id for s in get_seasons("south")] == [
        "spring",
        "summer",
        "autumn",
        "winter",
    ]
    assert [s.id for s in get_seasons("north")] == [
        "autumn",
        "winter",
        "spring",
        "summer",
    ]

    # Hemisphere-authentic astronomical motifs
    south_titles = {w.title for w in get_weeks("south")}
    north_titles = {w.title for w in get_weeks("north")}
    assert "Southern Cross" in south_titles
    assert "Southern Aurora" in south_titles
    assert "North Star" in north_titles
    assert "Northern Aurora" in north_titles
    assert "Southern Cross" not in north_titles


def test_epoch_date_monday_september_21_2026_south_and_north() -> None:
    assert EPOCH_GREGORIAN.isoformat() == "2026-09-21"
    assert EPOCH_GREGORIAN.strftime("%A") == "Monday"

    south = gregorian_to_perpetual(EPOCH_GREGORIAN, hemisphere="south")
    north = gregorian_to_perpetual(EPOCH_GREGORIAN, hemisphere="north")

    assert south.year == north.year == 1
    assert south.week_of_year == north.week_of_year == 1
    assert south.week_of_season == north.week_of_season == 1
    assert south.day_of_week == north.day_of_week
    assert south.day_of_week is not None and south.day_of_week.name == "Day of Light"

    assert south.season is not None and south.season.id == "spring"
    assert south.week_spec is not None and south.week_spec.title == "Equinox Dawn"
    assert south.astronomical_marker == "Spring Equinox · New Year"

    assert north.season is not None and north.season.id == "autumn"
    assert north.week_spec is not None and north.week_spec.title == "Equinox Line"
    assert north.astronomical_marker == "Autumn Equinox · New Year"


def test_season_start_dates_locked_across_common_and_leap_years_both_hemispheres() -> (
    None
):
    expected_seasons = {
        "south": ("spring", "summer", "autumn", "winter"),
        "north": ("autumn", "winter", "spring", "summer"),
    }
    for hemi in HEMISPHERES:
        q1, q2, q3, q4 = expected_seasons[hemi]
        for year, start_gy in [(1, 2026), (2, 2027), (3, 2028), (6, 2031)]:
            for target_dt, expected_season_id in [
                (date(start_gy, 9, 21), q1),
                (date(start_gy, 12, 21), q2),
                (date(start_gy + 1, 3, 22), q3),
                (date(start_gy + 1, 6, 21), q4),
            ]:
                pdate = gregorian_to_perpetual(target_dt, hemisphere=hemi)
                assert pdate.year == year
                assert (
                    pdate.season is not None and pdate.season.id == expected_season_id
                )
                assert pdate.week_of_season == 1
                assert pdate.day_of_week is not None and pdate.day_of_week.number == 1

            year_day = gregorian_to_perpetual(
                date(start_gy + 1, 9, 20), hemisphere=hemi
            )
            assert year_day.year == year
            assert year_day.is_festive_day is True
            assert (
                year_day.festive_day is not None
                and year_day.festive_day.kind == "year_day"
            )
            assert year_day.icon_stem == "festive_year"


def test_leap_year_two_festive_days_and_march_21_transition_both_hemispheres() -> None:
    assert is_perpetual_leap_year(1) is False
    assert is_perpetual_leap_year(2) is True  # Contains 2028-02-29
    assert is_perpetual_leap_year(74) is False  # 2100 is not a Gregorian leap year
    assert is_perpetual_leap_year(374) is True  # 2400 is a Gregorian leap year

    # South: Summer W13 -> Leap Day (Autumn Equinox) -> Autumn W1
    south_leap = gregorian_to_perpetual(date(2028, 3, 21), hemisphere="south")
    assert south_leap.is_festive_day is True
    assert (
        south_leap.festive_day is not None and south_leap.festive_day.kind == "leap_day"
    )
    assert south_leap.astronomical_marker == "Autumn Equinox · Leap Festive Day"

    # North: Winter W13 -> Leap Day (Spring Equinox) -> Spring W1
    north_end_winter = gregorian_to_perpetual(date(2028, 3, 20), hemisphere="north")
    assert (
        north_end_winter.season is not None and north_end_winter.season.id == "winter"
    )
    assert north_end_winter.week_of_season == 13
    assert north_end_winter.week_of_year == 26
    assert north_end_winter.is_balance_week is True

    north_leap = gregorian_to_perpetual(date(2028, 3, 21), hemisphere="north")
    assert north_leap.year == 2
    assert north_leap.is_leap_year is True
    assert north_leap.is_festive_day is True
    assert (
        north_leap.festive_day is not None and north_leap.festive_day.kind == "leap_day"
    )
    assert north_leap.astronomical_marker == "Spring Equinox · Leap Festive Day"

    north_spring = gregorian_to_perpetual(date(2028, 3, 22), hemisphere="north")
    assert north_spring.season is not None and north_spring.season.id == "spring"
    assert north_spring.week_of_season == 1
    assert north_spring.week_of_year == 27
    assert (
        north_spring.week_spec is not None
        and north_spring.week_spec.title == "Equinox Dawn"
    )
    assert north_spring.astronomical_marker == "Spring Equinox"


def test_december_26_2026_cross_hemisphere_sync() -> None:
    target = date(2026, 12, 26)
    south = gregorian_to_perpetual(target, hemisphere="south")
    north = gregorian_to_perpetual(target, hemisphere="north")

    assert south.year == north.year == 1
    assert south.week_of_year == north.week_of_year == 14
    assert south.week_of_season == north.week_of_season == 1
    assert south.day_of_week == north.day_of_week
    assert south.day_of_week is not None and south.day_of_week.name == "Day of the Moon"

    assert south.season is not None and south.season.name == "Summer"
    assert south.week_spec is not None and south.week_spec.title == "High Solstice"
    assert north.season is not None and north.season.name == "Winter"
    assert north.week_spec is not None and north.week_spec.title == "Winter Solstice"


def test_pre_epoch_dates_and_bounds() -> None:
    prev_year_day = gregorian_to_perpetual(date(2026, 9, 20), hemisphere="north")
    assert prev_year_day.year == 0
    assert prev_year_day.is_festive_day is True
    assert prev_year_day.astronomical_marker == "Eve of Autumn · Day of Time"
    assert perpetual_year_bounds(0) == (date(2025, 9, 21), date(2026, 9, 20))


def test_full_400_year_bijective_roundtrip_and_global_sync() -> None:
    """Verify exact 1-to-1 roundtrip and North/South global sync across 400 years."""
    opposite = {
        "spring": "autumn",
        "summer": "winter",
        "autumn": "spring",
        "winter": "summer",
    }
    current = date(2000, 9, 21)
    end = date(2400, 9, 20)
    while current <= end:
        south = gregorian_to_perpetual(current, hemisphere="south")
        north = gregorian_to_perpetual(current, hemisphere="north")

        # Global invariants
        assert south.year == north.year
        assert south.day_of_year == north.day_of_year
        assert south.is_festive_day == north.is_festive_day
        assert south.week_of_year == north.week_of_year
        assert south.day_of_week == north.day_of_week

        if south.is_festive_day and south.festive_day is not None:
            reconstructed = perpetual_to_gregorian(
                south.year, festive_kind=south.festive_day.kind
            )
        else:
            assert south.season is not None and north.season is not None
            assert opposite[south.season.id] == north.season.id
            assert south.week_of_year is not None and south.day_of_week is not None
            reconstructed = perpetual_to_gregorian(
                south.year,
                week_of_year=south.week_of_year,
                day_of_week=south.day_of_week.number,
            )
        assert reconstructed == current
        current += timedelta(days=1)


def test_generate_year_schedule_counts_both_hemispheres() -> None:
    for hemi in HEMISPHERES:
        s1 = generate_year_schedule(1, hemisphere=hemi)
        assert s1.hemisphere == hemi
        assert s1.is_leap_year is False
        assert s1.leap_festive_day is None
        assert len(generate_year_days(1, hemisphere=hemi)) == 365
        assert len(s1.seasons) == 4
        assert all(len(season.weeks) == 13 for season in s1.seasons)
        assert all(
            len(week.days) == 7 for season in s1.seasons for week in season.weeks
        )

        s2 = generate_year_schedule(2, hemisphere=hemi)
        assert s2.is_leap_year is True
        assert s2.leap_festive_day is not None
        assert s2.leap_festive_day.gregorian_date == date(2028, 3, 21)
        assert len(generate_year_days(2, hemisphere=hemi)) == 366


def test_validation_and_error_handling() -> None:
    assert validate_hemisphere("SOUTH") == "south"
    assert validate_hemisphere(" north ") == "north"
    with pytest.raises(ValueError, match="Invalid hemisphere"):
        validate_hemisphere("equator")

    assert parse_yyyymmdd("20260921") == date(2026, 9, 21)
    assert parse_yyyymmdd(" 20280229 ") == date(2028, 2, 29)

    with pytest.raises(ValueError, match="YYYYMMDD"):
        parse_yyyymmdd("2026-09-21")
    with pytest.raises(ValueError, match="Invalid calendar date"):
        parse_yyyymmdd("20260229")
    with pytest.raises(ValueError, match="not a leap year"):
        perpetual_to_gregorian(1, festive_kind="leap_day")
    with pytest.raises(ValueError, match=r"1\.\.52"):
        perpetual_to_gregorian(1, week_of_year=53, day_of_week=1)
    with pytest.raises(ValueError, match=r"1\.\.7"):
        perpetual_to_gregorian(1, week_of_year=1, day_of_week=8)
