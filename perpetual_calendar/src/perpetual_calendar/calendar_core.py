"""Core mathematical engine for the Southern Hemisphere Perpetual Calendar.

Calendar Definition
-------------------
- 52 regular weeks of 7 days (364 days), arranged into 4 seasons of 13 weeks each:
  Spring (Weeks 1-13), Summer (Weeks 14-26), Autumn (Weeks 27-39), Winter (Weeks 40-52).
- Week 13 of every season is the Balance & Rest week (12+1 rhythm).
- Days of the week:
  1. Day of Light
  2. Day of the Earth
  3. Day of the Water
  4. Day of the Air
  5. Day of the Stars
  6. Day of the Moon
  7. Day of the Sun
- Epoch: Monday, September 21, 2026 = Day of Light, Week 1 of Spring, Year 1.
- Perpetual Year Y spans September 21 of Gregorian year (2025 + Y) through
  September 20 of Gregorian year (2026 + Y).
- Festive Days (outside the 7-day week and 52-week cycle):
  * Year Festive Day ("Day of Time"): every year on September 20, right after Winter Week 13.
  * Leap Festive Day ("Day of the Great Turning"): in leap years (when Gregorian year 2026 + Y
    contains Feb 29), placed at mid-year on March 21, right between Summer Week 13 and
    Autumn Week 1. This keeps all four season starts locked to fixed Gregorian dates:
    Spring Sep 21, Summer Dec 21, Autumn Mar 22, Winter Jun 21, and Day of Time Sep 20.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, timedelta

from perpetual_calendar.weeks_catalog import (
    DAYS_OF_WEEK,
    FESTIVE_LEAP_DAY,
    FESTIVE_YEAR_DAY,
    SEASONS,
    WEEK_BY_NUMBER,
    DayOfWeekSpec,
    FestiveDaySpec,
    FestiveKind,
    SeasonSpec,
    WeekSpec,
)

EPOCH_GREGORIAN = date(2026, 9, 21)
EPOCH_MONTH = 9
EPOCH_DAY = 21
DAYS_PER_WEEK = 7
WEEKS_PER_SEASON = 13
DAYS_PER_SEASON = DAYS_PER_WEEK * WEEKS_PER_SEASON  # 91
WEEKS_PER_YEAR = 52
REGULAR_DAYS_PER_YEAR = DAYS_PER_WEEK * WEEKS_PER_YEAR  # 364
LEAP_DAY_OFFSET = DAYS_PER_SEASON * 2  # 182 -> March 21 in leap years


@dataclass(frozen=True, slots=True)
class PerpetualDate:
    """Complete perpetual calendar representation synced with a Gregorian date."""

    gregorian_date: date
    year: int
    is_leap_year: bool
    day_of_year: int
    is_festive_day: bool
    festive_day: FestiveDaySpec | None
    season: SeasonSpec | None
    week_of_year: int | None
    week_of_season: int | None
    week_spec: WeekSpec | None
    day_of_week: DayOfWeekSpec | None
    is_balance_week: bool

    @property
    def icon_stem(self) -> str:
        """Stem name of the icon asset representing this date's week or festive day."""
        if self.festive_day is not None:
            return self.festive_day.icon_stem
        if self.week_spec is not None:
            return self.week_spec.icon_stem
        raise RuntimeError(
            "Invalid PerpetualDate: neither festive_day nor week_spec set"
        )

    @property
    def display_day_name(self) -> str:
        """Human-readable perpetual day name."""
        if self.festive_day is not None:
            return self.festive_day.name
        if self.day_of_week is not None:
            return self.day_of_week.name
        raise RuntimeError("Invalid PerpetualDate: missing day name")

    @property
    def display_season_name(self) -> str:
        """Human-readable season label (or Festive Day descriptor)."""
        if self.festive_day is not None:
            return f"Festive Day ({self.festive_day.subtitle})"
        if self.season is not None:
            return self.season.name
        raise RuntimeError("Invalid PerpetualDate: missing season")

    @property
    def display_week_label(self) -> str:
        """Human-readable week descriptor."""
        if self.festive_day is not None:
            return "Outside the 52-week cycle (Festive Day)"
        if (
            self.season is not None
            and self.week_of_season is not None
            and self.week_of_year is not None
            and self.week_spec is not None
        ):
            balance_tag = " · Balance & Rest" if self.is_balance_week else ""
            return (
                f"Week {self.week_of_season} of {self.season.name} "
                f"(Week {self.week_of_year} of 52 · {self.week_spec.title}{balance_tag})"
            )
        raise RuntimeError("Invalid PerpetualDate: missing week fields")

    @property
    def gregorian_weekday(self) -> str:
        """Western/Gregorian weekday name (e.g., Monday)."""
        return self.gregorian_date.strftime("%A")

    @property
    def astronomical_marker(self) -> str | None:
        """Astronomical / threshold marker when this date starts a season or festive day."""
        month = self.gregorian_date.month
        day = self.gregorian_date.day
        if month == 9 and day == 21:
            return "Spring Equinox · New Year"
        if month == 12 and day == 21:
            return "Summer Solstice"
        if self.festive_day is not None and self.festive_day.kind == "leap_day":
            return "Autumn Equinox · Leap Festive Day"
        if month == 3 and day == 22:
            return "Autumn Equinox"
        if month == 6 and day == 21:
            return "Winter Solstice"
        if self.festive_day is not None and self.festive_day.kind == "year_day":
            return "Eve of Spring · Day of Time"
        return None


@dataclass(frozen=True, slots=True)
class WeekSchedule:
    """Seven synchronized days belonging to a single perpetual week."""

    week_spec: WeekSpec
    days: tuple[PerpetualDate, ...]


@dataclass(frozen=True, slots=True)
class SeasonSchedule:
    """Thirteen synchronized weeks belonging to a single season of a perpetual year."""

    season: SeasonSpec
    weeks: tuple[WeekSchedule, ...]


@dataclass(frozen=True, slots=True)
class PerpetualYearSchedule:
    """Full synchronized structure of one perpetual year (365 or 366 days)."""

    year: int
    is_leap_year: bool
    start_date: date
    end_date: date
    seasons: tuple[SeasonSchedule, ...]
    leap_festive_day: PerpetualDate | None
    year_festive_day: PerpetualDate


def perpetual_year_start_gregorian_year(perpetual_year: int) -> int:
    """Return the Gregorian year containing September 21 of `perpetual_year`."""
    return 2025 + perpetual_year


def is_perpetual_leap_year(perpetual_year: int) -> bool:
    """Return True if `perpetual_year` contains February 29 (hence 366 days & 2 festive days)."""
    february_gregorian_year = perpetual_year_start_gregorian_year(perpetual_year) + 1
    return calendar.isleap(february_gregorian_year)


def perpetual_year_bounds(perpetual_year: int) -> tuple[date, date]:
    """Return inclusive (start_date, end_date) in Gregorian dates for `perpetual_year`."""
    start_gy = perpetual_year_start_gregorian_year(perpetual_year)
    return date(start_gy, EPOCH_MONTH, EPOCH_DAY), date(start_gy + 1, 9, 20)


def parse_yyyymmdd(raw: str) -> date:
    """Strictly parse a YYYYMMDD string into a Gregorian date."""
    cleaned = raw.strip()
    if len(cleaned) != 8 or not cleaned.isdigit():
        raise ValueError(
            f"Invalid date string '{raw}': expected 8 digits in YYYYMMDD format (e.g., 20260921)."
        )
    year = int(cleaned[0:4])
    month = int(cleaned[4:6])
    day = int(cleaned[6:8])
    try:
        return date(year, month, day)
    except ValueError as err:
        raise ValueError(f"Invalid calendar date '{raw}': {err}") from err


def gregorian_to_perpetual(target_date: date) -> PerpetualDate:
    """Convert any Gregorian date to its exact PerpetualDate representation."""
    sept_21_this_year = date(target_date.year, EPOCH_MONTH, EPOCH_DAY)
    cycle_start_gy = (
        target_date.year if target_date >= sept_21_this_year else target_date.year - 1
    )
    perpetual_year = cycle_start_gy - 2025
    cycle_start = date(cycle_start_gy, EPOCH_MONTH, EPOCH_DAY)
    leap = calendar.isleap(cycle_start_gy + 1)
    offset = (target_date - cycle_start).days
    day_of_year = offset + 1

    # Leap Festive Day: March 21 (offset 182) in leap years, between Summer & Autumn
    if leap and offset == LEAP_DAY_OFFSET:
        return PerpetualDate(
            gregorian_date=target_date,
            year=perpetual_year,
            is_leap_year=True,
            day_of_year=day_of_year,
            is_festive_day=True,
            festive_day=FESTIVE_LEAP_DAY,
            season=None,
            week_of_year=None,
            week_of_season=None,
            week_spec=None,
            day_of_week=None,
            is_balance_week=False,
        )

    # Year Festive Day: September 20 (last day of every perpetual year)
    year_day_offset = REGULAR_DAYS_PER_YEAR + (1 if leap else 0)
    if offset == year_day_offset:
        return PerpetualDate(
            gregorian_date=target_date,
            year=perpetual_year,
            is_leap_year=leap,
            day_of_year=day_of_year,
            is_festive_day=True,
            festive_day=FESTIVE_YEAR_DAY,
            season=None,
            week_of_year=None,
            week_of_season=None,
            week_spec=None,
            day_of_week=None,
            is_balance_week=False,
        )

    # Regular day within the 364-day (52 x 7) structure
    regular_index = offset - 1 if (leap and offset > LEAP_DAY_OFFSET) else offset
    if not 0 <= regular_index < REGULAR_DAYS_PER_YEAR:
        raise RuntimeError(
            f"Unexpected regular_index={regular_index} for {target_date.isoformat()}"
        )

    week_of_year = (regular_index // DAYS_PER_WEEK) + 1
    day_index = regular_index % DAYS_PER_WEEK
    season_index = (week_of_year - 1) // WEEKS_PER_SEASON
    week_of_season = ((week_of_year - 1) % WEEKS_PER_SEASON) + 1
    week_spec = WEEK_BY_NUMBER[week_of_year]

    return PerpetualDate(
        gregorian_date=target_date,
        year=perpetual_year,
        is_leap_year=leap,
        day_of_year=day_of_year,
        is_festive_day=False,
        festive_day=None,
        season=SEASONS[season_index],
        week_of_year=week_of_year,
        week_of_season=week_of_season,
        week_spec=week_spec,
        day_of_week=DAYS_OF_WEEK[day_index],
        is_balance_week=week_spec.is_balance_week,
    )


def perpetual_to_gregorian(
    year: int,
    *,
    week_of_year: int | None = None,
    day_of_week: int | None = None,
    festive_kind: FestiveKind | None = None,
) -> date:
    """Convert a Perpetual Calendar date back to its exact Gregorian date."""
    start_date, end_date = perpetual_year_bounds(year)
    leap = is_perpetual_leap_year(year)

    if festive_kind is not None:
        if week_of_year is not None or day_of_week is not None:
            raise ValueError(
                "Specify either festive_kind OR (week_of_year, day_of_week), not both."
            )
        if festive_kind == "year_day":
            return end_date
        if festive_kind == "leap_day":
            if not leap:
                raise ValueError(
                    f"Perpetual Year {year} is not a leap year and has no Leap Festive Day."
                )
            return start_date + timedelta(days=LEAP_DAY_OFFSET)
        raise ValueError(f"Unknown festive_kind: {festive_kind}")

    if week_of_year is None or day_of_week is None:
        raise ValueError(
            "Both week_of_year (1..52) and day_of_week (1..7) are required for regular dates."
        )
    if not 1 <= week_of_year <= WEEKS_PER_YEAR:
        raise ValueError(f"week_of_year must be in 1..52, got {week_of_year}")
    if not 1 <= day_of_week <= DAYS_PER_WEEK:
        raise ValueError(f"day_of_week must be in 1..7, got {day_of_week}")

    regular_index = (week_of_year - 1) * DAYS_PER_WEEK + (day_of_week - 1)
    offset = (
        regular_index + 1
        if (leap and regular_index >= LEAP_DAY_OFFSET)
        else regular_index
    )
    return start_date + timedelta(days=offset)


def generate_year_days(perpetual_year: int) -> list[PerpetualDate]:
    """Generate every PerpetualDate in chronological order for a perpetual year."""
    start_date, end_date = perpetual_year_bounds(perpetual_year)
    total_days = (end_date - start_date).days + 1
    return [
        gregorian_to_perpetual(start_date + timedelta(days=delta))
        for delta in range(total_days)
    ]


def generate_year_schedule(perpetual_year: int) -> PerpetualYearSchedule:
    """Build a structured Season -> Week -> Day schedule for a full perpetual year."""
    start_date, end_date = perpetual_year_bounds(perpetual_year)
    leap = is_perpetual_leap_year(perpetual_year)
    all_days = generate_year_days(perpetual_year)

    days_by_week: dict[int, list[PerpetualDate]] = {
        w: [] for w in range(1, WEEKS_PER_YEAR + 1)
    }
    leap_festive: PerpetualDate | None = None
    year_festive: PerpetualDate | None = None

    for pdate in all_days:
        if pdate.is_festive_day and pdate.festive_day is not None:
            if pdate.festive_day.kind == "leap_day":
                leap_festive = pdate
            elif pdate.festive_day.kind == "year_day":
                year_festive = pdate
        elif pdate.week_of_year is not None:
            days_by_week[pdate.week_of_year].append(pdate)

    if year_festive is None:
        raise RuntimeError(f"Year {perpetual_year} schedule missing year_festive_day")

    season_schedules: list[SeasonSchedule] = []
    for season in SEASONS:
        week_schedules = tuple(
            WeekSchedule(
                week_spec=WEEK_BY_NUMBER[week_num],
                days=tuple(days_by_week[week_num]),
            )
            for week_num in range(season.week_start, season.week_end + 1)
        )
        season_schedules.append(SeasonSchedule(season=season, weeks=week_schedules))

    return PerpetualYearSchedule(
        year=perpetual_year,
        is_leap_year=leap,
        start_date=start_date,
        end_date=end_date,
        seasons=tuple(season_schedules),
        leap_festive_day=leap_festive,
        year_festive_day=year_festive,
    )
