"""Canonical catalog of seasons, weekdays, 52 weeks, and festive days."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

SeasonId = Literal["spring", "summer", "autumn", "winter"]
FestiveKind = Literal["year_day", "leap_day"]


@dataclass(frozen=True, slots=True)
class SeasonPalette:
    """Color palette defining a season's visual identity."""

    primary: str
    secondary: str
    accent: str
    gold: str
    paper: str
    ink: str
    soft_bg: str
    ring_bg: str


@dataclass(frozen=True, slots=True)
class SeasonSpec:
    """Metadata for one of the four 13-week seasons (Southern Hemisphere)."""

    id: SeasonId
    name: str
    index: int
    hemisphere_label: str
    gregorian_span: str
    astronomical_arc: str
    tagline: str
    week_start: int
    week_end: int
    palette: SeasonPalette


@dataclass(frozen=True, slots=True)
class DayOfWeekSpec:
    """Metadata for one of the seven perpetual days of the week."""

    number: int
    name: str
    short_name: str
    symbol: str
    element: str
    balance_focus: str
    balance_prompt: str


@dataclass(frozen=True, slots=True)
class WeekSpec:
    """Metadata for one of the 52 weeks of the perpetual year."""

    week_of_year: int
    season_id: SeasonId
    week_of_season: int
    title: str
    motif_key: str
    motto: str
    symbol: str
    is_balance_week: bool

    @property
    def icon_stem(self) -> str:
        """File stem (without extension) for this week's icon asset."""
        return f"week_{self.week_of_year:02d}"


@dataclass(frozen=True, slots=True)
class FestiveDaySpec:
    """Metadata for an extra-weekly festive day outside the 52-week grid."""

    kind: FestiveKind
    name: str
    subtitle: str
    motto: str
    symbol: str
    gregorian_month: int
    gregorian_day: int
    position_description: str
    icon_stem: str
    palette: SeasonPalette


SEASONS: tuple[SeasonSpec, ...] = (
    SeasonSpec(
        id="spring",
        name="Spring",
        index=0,
        hemisphere_label="Southern Spring · Season I",
        gregorian_span="Sep 21 – Dec 20",
        astronomical_arc="Spring Equinox → Summer Solstice",
        tagline="Awakening, sowing, and rising light across twelve weeks of action and one week of balance.",
        week_start=1,
        week_end=13,
        palette=SeasonPalette(
            primary="#1B4D3E",
            secondary="#2E7D5B",
            accent="#D46A7E",
            gold="#C99A3B",
            paper="#FAF7EF",
            ink="#162922",
            soft_bg="#EEF5EE",
            ring_bg="#E2EFE5",
        ),
    ),
    SeasonSpec(
        id="summer",
        name="Summer",
        index=1,
        hemisphere_label="Southern Summer · Season II",
        gregorian_span="Dec 21 – Mar 21*",
        astronomical_arc="Summer Solstice → Autumn Equinox",
        tagline="High sun, open waters, and abundant radiance across twelve weeks of action and one week of balance.",
        week_start=14,
        week_end=26,
        palette=SeasonPalette(
            primary="#9A3412",
            secondary="#D97706",
            accent="#0E7490",
            gold="#E09F1F",
            paper="#FFFBF2",
            ink="#2B1A0E",
            soft_bg="#FEF3DC",
            ring_bg="#FDE6BC",
        ),
    ),
    SeasonSpec(
        id="autumn",
        name="Autumn",
        index=2,
        hemisphere_label="Southern Autumn · Season III",
        gregorian_span="Mar 22 – Jun 20",
        astronomical_arc="Autumn Equinox → Winter Solstice",
        tagline="Harvest, pruning, and golden measure across twelve weeks of action and one week of balance.",
        week_start=27,
        week_end=39,
        palette=SeasonPalette(
            primary="#7C2D12",
            secondary="#B45309",
            accent="#6B214A",
            gold="#C7922E",
            paper="#FAF4EC",
            ink="#2A1814",
            soft_bg="#F5EAE0",
            ring_bg="#EBDDD0",
        ),
    ),
    SeasonSpec(
        id="winter",
        name="Winter",
        index=3,
        hemisphere_label="Southern Winter · Season IV",
        gregorian_span="Jun 21 – Sep 19",
        astronomical_arc="Winter Solstice → Spring Equinox",
        tagline="Stillness, hearthlight, and deep roots across twelve weeks of action and one week of balance.",
        week_start=40,
        week_end=52,
        palette=SeasonPalette(
            primary="#1E3A5F",
            secondary="#3B6998",
            accent="#7C90B8",
            gold="#C9A24B",
            paper="#F4F7FB",
            ink="#132238",
            soft_bg="#E8EFF8",
            ring_bg="#DAE5F4",
        ),
    ),
)

SEASON_BY_ID: dict[SeasonId, SeasonSpec] = {season.id: season for season in SEASONS}

DAYS_OF_WEEK: tuple[DayOfWeekSpec, ...] = (
    DayOfWeekSpec(
        number=1,
        name="Day of Light",
        short_name="Light",
        symbol="✦",
        element="Light",
        balance_focus="Clarity",
        balance_prompt="Review seasonal intentions: what was illuminated this quarter?",
    ),
    DayOfWeekSpec(
        number=2,
        name="Day of the Earth",
        short_name="Earth",
        symbol="❖",
        element="Earth",
        balance_focus="Grounding",
        balance_prompt="Tend body, craft, and home through unhurried hands-on care.",
    ),
    DayOfWeekSpec(
        number=3,
        name="Day of the Water",
        short_name="Water",
        symbol="≈",
        element="Water",
        balance_focus="Fluidity",
        balance_prompt="Reflect on emotion and flow: what moved freely and what stood still?",
    ),
    DayOfWeekSpec(
        number=4,
        name="Day of the Air",
        short_name="Air",
        symbol="∿",
        element="Air",
        balance_focus="Space",
        balance_prompt="Clear the mind: write down open loops and release mental weight.",
    ),
    DayOfWeekSpec(
        number=5,
        name="Day of the Stars",
        short_name="Stars",
        symbol="✶",
        element="Stars",
        balance_focus="Vision",
        balance_prompt="Step back to view the whole constellation of your year and purpose.",
    ),
    DayOfWeekSpec(
        number=6,
        name="Day of the Moon",
        short_name="Moon",
        symbol="☾",
        element="Moon",
        balance_focus="Intuition",
        balance_prompt="Honor silence, deep rest, inner rhythms, and quiet dreaming.",
    ),
    DayOfWeekSpec(
        number=7,
        name="Day of the Sun",
        short_name="Sun",
        symbol="☼",
        element="Sun",
        balance_focus="Vitality",
        balance_prompt="Celebrate harvests earned, offer gratitude, and renew vital warmth.",
    ),
)

FESTIVE_YEAR_DAY = FestiveDaySpec(
    kind="year_day",
    name="Day of Time",
    subtitle="Year Festive Day · Eve of the New Year",
    motto="A timeless threshold between Winter's stillness and Spring's first light.",
    symbol="❂",
    gregorian_month=9,
    gregorian_day=20,
    position_description="Between Winter Week 13 and Spring Week 1 (September 20)",
    icon_stem="festive_year",
    palette=SeasonPalette(
        primary="#231F32",
        secondary="#4A3D6B",
        accent="#C89B3C",
        gold="#E5B95C",
        paper="#FAF6EC",
        ink="#1B1626",
        soft_bg="#EFEAF6",
        ring_bg="#E4DCF0",
    ),
)

FESTIVE_LEAP_DAY = FestiveDaySpec(
    kind="leap_day",
    name="Day of the Great Turning",
    subtitle="Leap Festive Day · Very Special Equinox Celebration",
    motto="A rare luminous pause bestowed only in leap years at the mid-year equinox.",
    symbol="✵",
    gregorian_month=3,
    gregorian_day=21,
    position_description="Between Summer Week 13 and Autumn Week 1 (March 21, Leap Years)",
    icon_stem="festive_leap",
    palette=SeasonPalette(
        primary="#3D1C52",
        secondary="#7E2A53",
        accent="#D99B26",
        gold="#F2C14E",
        paper="#FDF7EC",
        ink="#261233",
        soft_bg="#F6EAF4",
        ring_bg="#ECD8E8",
    ),
)

FESTIVE_DAYS: dict[FestiveKind, FestiveDaySpec] = {
    "year_day": FESTIVE_YEAR_DAY,
    "leap_day": FESTIVE_LEAP_DAY,
}


def _build_weeks() -> tuple[WeekSpec, ...]:
    raw_weeks: list[tuple[SeasonId, int, str, str, str, str]] = [
        # Spring (Weeks 1-13)
        (
            "spring",
            1,
            "Equinox Dawn",
            "equinox_dawn",
            "Light and shadow meet in perfect poise.",
            "◐",
        ),
        (
            "spring",
            2,
            "First Sprout",
            "first_sprout",
            "Twin green leaves break the quiet soil.",
            "🌱",
        ),
        (
            "spring",
            3,
            "Spring Rain",
            "spring_rain",
            "Soft clouds awaken thirsty earth.",
            "☂",
        ),
        (
            "spring",
            4,
            "Waking Roots",
            "waking_roots",
            "Strength reaches downward before rising.",
            "⚘",
        ),
        (
            "spring",
            5,
            "First Blossom",
            "first_blossom",
            "Five open petals greet the warming wind.",
            "✿",
        ),
        (
            "spring",
            6,
            "Honeybee",
            "honeybee",
            "Patient craft weaves sweetness from bloom.",
            "⬡",
        ),
        (
            "spring",
            7,
            "Morning Dew",
            "morning_dew",
            "A single drop holds the whole morning sky.",
            "💧",
        ),
        (
            "spring",
            8,
            "Nesting Swallow",
            "nesting_swallow",
            "Swift wings return along southern currents.",
            "🕊",
        ),
        (
            "spring",
            9,
            "Pollen Wind",
            "pollen_wind",
            "Drifting seeds carry life across hills.",
            "༄",
        ),
        (
            "spring",
            10,
            "Clover Field",
            "clover_field",
            "Quiet abundance carpets the open meadow.",
            "☘",
        ),
        (
            "spring",
            11,
            "Monarch Wing",
            "monarch_wing",
            "Metamorphosis takes radiant flight.",
            "🦋",
        ),
        (
            "spring",
            12,
            "Green Canopy",
            "green_canopy",
            "Full foliage crowns the season of growth.",
            "🌳",
        ),
        (
            "spring",
            13,
            "Spring Balance",
            "spring_balance",
            "Pause in the green stillness to weigh what took root.",
            "⚖",
        ),
        # Summer (Weeks 14-26)
        (
            "summer",
            1,
            "High Solstice",
            "high_solstice",
            "The noon shadow shrinks to its shortest measure.",
            "☀",
        ),
        (
            "summer",
            2,
            "Sunflower",
            "sunflower",
            "Golden spirals turn faithfully toward the light.",
            "🌻",
        ),
        (
            "summer",
            3,
            "Ocean Wave",
            "ocean_wave",
            "Deep southern swells curl under bright skies.",
            "🌊",
        ),
        (
            "summer",
            4,
            "Dragonfly",
            "dragonfly",
            "Iridescent wings hover above sunlit reeds.",
            "✧",
        ),
        (
            "summer",
            5,
            "Ripe Peach",
            "ripe_peach",
            "Orchard warmth ripens into fragrant sweetness.",
            "🍑",
        ),
        (
            "summer",
            6,
            "Cicada Song",
            "cicada_song",
            "Noon hums with the timeless chorus of heat.",
            "♫",
        ),
        (
            "summer",
            7,
            "Thundercloud",
            "thundercloud",
            "Towering summer storms clear the heavy air.",
            "⚡",
        ),
        (
            "summer",
            8,
            "Firefly Dusk",
            "firefly_dusk",
            "Living sparks lantern the warm twilight.",
            "✦",
        ),
        (
            "summer",
            9,
            "Coral Tide",
            "coral_tide",
            "Spiraling shells echo the rhythm of the sea.",
            "🐚",
        ),
        (
            "summer",
            10,
            "Wheat Sheaf",
            "wheat_sheaf",
            "Sun-cured grain bends ready for gathering.",
            "🌾",
        ),
        (
            "summer",
            11,
            "Southern Cross",
            "southern_cross",
            "Four steadfast stars guide the clear night.",
            "✣",
        ),
        (
            "summer",
            12,
            "Desert Mirage",
            "desert_mirage",
            "Shimmering horizons test focus and endurance.",
            "≋",
        ),
        (
            "summer",
            13,
            "Summer Balance",
            "summer_balance",
            "Rest beneath the dial and temper peak fire.",
            "⚖",
        ),
        # Autumn (Weeks 27-39)
        (
            "autumn",
            1,
            "Equinox Line",
            "equinox_line",
            "The pole's shadow traces a straight east-west line.",
            "━",
        ),
        (
            "autumn",
            2,
            "Grape Vine",
            "grape_vine",
            "Rich clusters reward patient summer tending.",
            "🍇",
        ),
        (
            "autumn",
            3,
            "Falling Leaf",
            "falling_leaf",
            "Crimson leaves teach the grace of letting go.",
            "🍁",
        ),
        (
            "autumn",
            4,
            "Acorn & Oak",
            "acorn_oak",
            "Tomorrow's forest sleeps within a small shell.",
            "🌰",
        ),
        (
            "autumn",
            5,
            "Harvest Moon",
            "harvest_moon",
            "Silver fullness watches over cooling fields.",
            "🌕",
        ),
        (
            "autumn",
            6,
            "Migrating Flock",
            "migrating_flock",
            "Shared formation carries travelers further.",
            "∧",
        ),
        (
            "autumn",
            7,
            "Forest Mushroom",
            "forest_mushroom",
            "Quiet renewal thrives beneath damp leaves.",
            "🍄",
        ),
        (
            "autumn",
            8,
            "Golden Vessel",
            "golden_vessel",
            "Preserve the season's essence for cold days.",
            "🏺",
        ),
        (
            "autumn",
            9,
            "Orb Weaver",
            "orb_weaver",
            "Delicate geometry catches the morning mist.",
            "🕸",
        ),
        (
            "autumn",
            10,
            "Valley Mist",
            "valley_mist",
            "Low clouds soften sharp edges into mystery.",
            "☁",
        ),
        (
            "autumn",
            11,
            "Lantern Glow",
            "lantern_glow",
            "Carried warmth answers the lengthening dusk.",
            "🏮",
        ),
        (
            "autumn",
            12,
            "Bare Branches",
            "bare_branches",
            "Stripped to essentials, true form stands clear.",
            "ᛉ",
        ),
        (
            "autumn",
            13,
            "Autumn Balance",
            "autumn_balance",
            "Weigh the harvest and prune habits before frost.",
            "⚖",
        ),
        # Winter (Weeks 40-52)
        (
            "winter",
            1,
            "Winter Solstice",
            "winter_solstice",
            "In the deepest night, the returning spark is born.",
            "☾",
        ),
        (
            "winter",
            2,
            "Frost Crystal",
            "frost_crystal",
            "Sixfold symmetry blooms in silent cold.",
            "❄",
        ),
        (
            "winter",
            3,
            "Hearth Flame",
            "hearth_flame",
            "Inner fire shelters community and craft.",
            "🔥",
        ),
        (
            "winter",
            4,
            "Evergreen Pine",
            "evergreen_pine",
            "Steadfast needles hold color through frost.",
            "🌲",
        ),
        (
            "winter",
            5,
            "Snowy Peak",
            "snowy_peak",
            "High ridges stand serene beneath bright stars.",
            "⛰",
        ),
        (
            "winter",
            6,
            "Owl Watch",
            "owl_watch",
            "Patient eyes read clearly through the dark.",
            "🦉",
        ),
        (
            "winter",
            7,
            "Frozen Lake",
            "frozen_lake",
            "Still ice mirrors the quiet winter zenith.",
            "◇",
        ),
        (
            "winter",
            8,
            "Southern Aurora",
            "southern_aurora",
            "Curtains of light dance over polar skies.",
            "≋",
        ),
        (
            "winter",
            9,
            "Deep Slumber",
            "deep_slumber",
            "Hidden below frost, unseen life gathers force.",
            "◎",
        ),
        (
            "winter",
            10,
            "Ice Stalactites",
            "ice_icicles",
            "Crystal spears catch the low oblique sun.",
            "▾",
        ),
        (
            "winter",
            11,
            "Comet Trail",
            "comet_trail",
            "A luminous visitor sweeps across clear midnight.",
            "☄",
        ),
        (
            "winter",
            12,
            "Melting Brook",
            "melting_brook",
            "First thaw murmurs beneath loosening ice.",
            "≈",
        ),
        (
            "winter",
            13,
            "Winter Balance",
            "winter_balance",
            "Turn the hourglass gently toward returning Spring.",
            "⚖",
        ),
    ]
    result: list[WeekSpec] = []
    for week_of_year, (
        season_id,
        week_in_season,
        title,
        motif_key,
        motto,
        symbol,
    ) in enumerate(raw_weeks, start=1):
        result.append(
            WeekSpec(
                week_of_year=week_of_year,
                season_id=season_id,
                week_of_season=week_in_season,
                title=title,
                motif_key=motif_key,
                motto=motto,
                symbol=symbol,
                is_balance_week=(week_in_season == 13),
            )
        )
    return tuple(result)


WEEKS: tuple[WeekSpec, ...] = _build_weeks()
WEEK_BY_NUMBER: dict[int, WeekSpec] = {week.week_of_year: week for week in WEEKS}
WEEKS_BY_SEASON: dict[SeasonId, tuple[WeekSpec, ...]] = {
    season.id: tuple(week for week in WEEKS if week.season_id == season.id)
    for season in SEASONS
}
