"""Comprehensive tests for the perpetual calendar mathematical engine."""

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
from perpetual_calendar.weeks_catalog import DAYS_OF_WEEK, SEASONS, WEEKS


def test_catalog_invariants() -> None:
    assert len(SEASONS) == 4
    assert len(DAYS_OF_WEEK) == 7
    assert len(WEEKS) == 52
    assert [d.name for d in DAYS_OF_WEEK] == [
        "Day of Light",
        "Day of the Earth",
        "Day of the Water",
        "Day of the Air",
        "Day of the Stars",
        "Day of the Moon",
        "Day of the Sun",
    ]
    assert len({w.motif_key for w in WEEKS}) == 52
    assert len({w.title for w in WEEKS}) == 52
    balance_weeks = [w.week_of_year for w in WEEKS if w.is_balance_week]
    assert balance_weeks == [13, 26, 39, 52]


def test_epoch_date_monday_september_21_2026() -> None:
    assert EPOCH_GREGORIAN.isoformat() == "2026-09-21"
    assert EPOCH_GREGORIAN.strftime("%A") == "Monday"

    pdate = gregorian_to_perpetual(EPOCH_GREGORIAN)
    assert pdate.year == 1
    assert pdate.is_leap_year is False
    assert pdate.is_festive_day is False
    assert pdate.season is not None and pdate.season.id == "spring"
    assert pdate.week_of_year == 1
    assert pdate.week_of_season == 1
    assert pdate.day_of_week is not None and pdate.day_of_week.name == "Day of Light"
    assert pdate.day_of_year == 1
    assert pdate.icon_stem == "week_01"


def test_season_start_dates_locked_across_common_and_leap_years() -> None:
    # Year 1 (common: 2026-2027), Year 2 (leap: 2027-2028), Year 6 (leap: 2031-2032)
    for year, start_gy in [(1, 2026), (2, 2027), (3, 2028), (6, 2031)]:
        # Spring Week 1 Day 1 always Sep 21
        spring = gregorian_to_perpetual(date(start_gy, 9, 21))
        assert spring.year == year
        assert spring.season is not None and spring.season.id == "spring"
        assert spring.week_of_season == 1
        assert spring.day_of_week is not None and spring.day_of_week.number == 1

        # Summer Week 1 Day 1 always Dec 21
        summer = gregorian_to_perpetual(date(start_gy, 12, 21))
        assert summer.year == year
        assert summer.season is not None and summer.season.id == "summer"
        assert summer.week_of_season == 1
        assert summer.day_of_week is not None and summer.day_of_week.number == 1

        # Autumn Week 1 Day 1 always Mar 22
        autumn = gregorian_to_perpetual(date(start_gy + 1, 3, 22))
        assert autumn.year == year
        assert autumn.season is not None and autumn.season.id == "autumn"
        assert autumn.week_of_season == 1
        assert autumn.day_of_week is not None and autumn.day_of_week.number == 1

        # Winter Week 1 Day 1 always Jun 21
        winter = gregorian_to_perpetual(date(start_gy + 1, 6, 21))
        assert winter.year == year
        assert winter.season is not None and winter.season.id == "winter"
        assert winter.week_of_season == 1
        assert winter.day_of_week is not None and winter.day_of_week.number == 1

        # Year Festive Day always Sep 20
        year_day = gregorian_to_perpetual(date(start_gy + 1, 9, 20))
        assert year_day.year == year
        assert year_day.is_festive_day is True
        assert (
            year_day.festive_day is not None and year_day.festive_day.kind == "year_day"
        )
        assert year_day.icon_stem == "festive_year"


def test_leap_year_two_festive_days_and_march_21_transition() -> None:
    assert is_perpetual_leap_year(1) is False
    assert is_perpetual_leap_year(2) is True  # Contains 2028-02-29
    assert is_perpetual_leap_year(74) is False  # 2100 is not a Gregorian leap year
    assert is_perpetual_leap_year(374) is True  # 2400 is a Gregorian leap year

    # Summer Week 13 Day 7 in Year 2 (leap) is March 20, 2028
    summer_end = gregorian_to_perpetual(date(2028, 3, 20))
    assert summer_end.year == 2
    assert summer_end.season is not None and summer_end.season.id == "summer"
    assert summer_end.week_of_season == 13
    assert summer_end.week_of_year == 26
    assert summer_end.is_balance_week is True
    assert (
        summer_end.day_of_week is not None
        and summer_end.day_of_week.name == "Day of the Sun"
    )

    # March 21, 2028 is the special Leap Festive Day
    leap_day = gregorian_to_perpetual(date(2028, 3, 21))
    assert leap_day.year == 2
    assert leap_day.is_leap_year is True
    assert leap_day.is_festive_day is True
    assert leap_day.festive_day is not None
    assert leap_day.festive_day.kind == "leap_day"
    assert leap_day.festive_day.name == "Day of the Great Turning"
    assert leap_day.icon_stem == "festive_leap"

    # March 22, 2028 starts Autumn Week 1 Day 1
    autumn_start = gregorian_to_perpetual(date(2028, 3, 22))
    assert autumn_start.year == 2
    assert autumn_start.season is not None and autumn_start.season.id == "autumn"
    assert autumn_start.week_of_season == 1
    assert autumn_start.week_of_year == 27
    assert (
        autumn_start.day_of_week is not None
        and autumn_start.day_of_week.name == "Day of Light"
    )


def test_december_26_2026_reference_date() -> None:
    # Dec 21 = Summer W1 Day 1 (Light) -> Dec 26 = Summer W1 Day 6 (Moon)
    pdate = gregorian_to_perpetual(date(2026, 12, 26))
    assert pdate.year == 1
    assert pdate.season is not None and pdate.season.name == "Summer"
    assert pdate.week_of_season == 1
    assert pdate.week_of_year == 14
    assert pdate.day_of_week is not None and pdate.day_of_week.name == "Day of the Moon"


def test_pre_epoch_dates_and_bounds() -> None:
    prev_year_day = gregorian_to_perpetual(date(2026, 9, 20))
    assert prev_year_day.year == 0
    assert prev_year_day.is_festive_day is True
    assert (
        prev_year_day.festive_day is not None
        and prev_year_day.festive_day.kind == "year_day"
    )
    assert perpetual_year_bounds(0) == (date(2025, 9, 21), date(2026, 9, 20))


def test_full_400_year_bijective_roundtrip() -> None:
    """Verify exact 1-to-1 roundtrip across a complete 400-year Gregorian cycle."""
    start = date(2000, 9, 21)
    end = date(2400, 9, 20)
    current = start
    while current <= end:
        pdate = gregorian_to_perpetual(current)
        if pdate.is_festive_day and pdate.festive_day is not None:
            reconstructed = perpetual_to_gregorian(
                pdate.year, festive_kind=pdate.festive_day.kind
            )
        else:
            assert pdate.week_of_year is not None
            assert pdate.day_of_week is not None
            reconstructed = perpetual_to_gregorian(
                pdate.year,
                week_of_year=pdate.week_of_year,
                day_of_week=pdate.day_of_week.number,
            )
        assert reconstructed == current
        current += timedelta(days=1)


def test_generate_year_schedule_counts() -> None:
    s1 = generate_year_schedule(1)
    assert s1.is_leap_year is False
    assert s1.leap_festive_day is None
    assert len(generate_year_days(1)) == 365
    assert len(s1.seasons) == 4
    assert all(len(season.weeks) == 13 for season in s1.seasons)
    assert all(len(week.days) == 7 for season in s1.seasons for week in season.weeks)

    s2 = generate_year_schedule(2)
    assert s2.is_leap_year is True
    assert s2.leap_festive_day is not None
    assert s2.leap_festive_day.gregorian_date == date(2028, 3, 21)
    assert len(generate_year_days(2)) == 366


def test_parse_yyyymmdd_and_error_handling() -> None:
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
