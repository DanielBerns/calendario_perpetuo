"""Canonical dual-hemisphere catalog of seasons, weekdays, 52 weeks, and festive days."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Hemisphere = Literal["south", "north"]
SeasonId = Literal["spring", "summer", "autumn", "winter"]
FestiveKind = Literal["year_day", "leap_day"]

HEMISPHERES: tuple[Hemisphere, ...] = ("south", "north")
DEFAULT_HEMISPHERE: Hemisphere = "south"

HEMISPHERE_DISPLAY_NAMES: dict[Hemisphere, str] = {
    "south": "Southern Hemisphere",
    "north": "Northern Hemisphere",
}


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
    """Metadata for one of the four 13-week seasons in a specific hemisphere."""

    id: SeasonId
    name: str
    index: int
    hemisphere: Hemisphere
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
    """Metadata for one of the 52 weeks of the perpetual year in a hemisphere."""

    week_of_year: int
    hemisphere: Hemisphere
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
    hemisphere: Hemisphere
    name: str
    subtitle: str
    motto: str
    symbol: str
    gregorian_month: int
    gregorian_day: int
    position_description: str
    icon_stem: str
    palette: SeasonPalette


SEASON_PALETTES: dict[SeasonId, SeasonPalette] = {
    "spring": SeasonPalette(
        primary="#1B4D3E",
        secondary="#2E7D5B",
        accent="#D46A7E",
        gold="#C99A3B",
        paper="#FAF7EF",
        ink="#162922",
        soft_bg="#EEF5EE",
        ring_bg="#E2EFE5",
    ),
    "summer": SeasonPalette(
        primary="#9A3412",
        secondary="#D97706",
        accent="#0E7490",
        gold="#E09F1F",
        paper="#FFFBF2",
        ink="#2B1A0E",
        soft_bg="#FEF3DC",
        ring_bg="#FDE6BC",
    ),
    "autumn": SeasonPalette(
        primary="#7C2D12",
        secondary="#B45309",
        accent="#6B214A",
        gold="#C7922E",
        paper="#FAF4EC",
        ink="#2A1814",
        soft_bg="#F5EAE0",
        ring_bg="#EBDDD0",
    ),
    "winter": SeasonPalette(
        primary="#1E3A5F",
        secondary="#3B6998",
        accent="#7C90B8",
        gold="#C9A24B",
        paper="#F4F7FB",
        ink="#132238",
        soft_bg="#E8EFF8",
        ring_bg="#DAE5F4",
    ),
}

_SEASON_METADATA: dict[SeasonId, tuple[str, str, str]] = {
    "spring": (
        "Spring",
        "Spring Equinox → Summer Solstice",
        "Awakening, sowing, and rising light across twelve weeks of action and one week of balance.",
    ),
    "summer": (
        "Summer",
        "Summer Solstice → Autumn Equinox",
        "High sun, open waters, and abundant radiance across twelve weeks of action and one week of balance.",
    ),
    "autumn": (
        "Autumn",
        "Autumn Equinox → Winter Solstice",
        "Harvest, pruning, and golden measure across twelve weeks of action and one week of balance.",
    ),
    "winter": (
        "Winter",
        "Winter Solstice → Spring Equinox",
        "Stillness, hearthlight, and deep roots across twelve weeks of action and one week of balance.",
    ),
}

_QUARTER_GREGORIAN_SPANS: tuple[str, str, str, str] = (
    "Sep 21 – Dec 20",
    "Dec 21 – Mar 21*",
    "Mar 22 – Jun 20",
    "Jun 21 – Sep 19",
)

_ROMAN_QUARTERS: tuple[str, str, str, str] = ("I", "II", "III", "IV")

_SEASON_ORDER_BY_HEMISPHERE: dict[Hemisphere, tuple[SeasonId, ...]] = {
    "south": ("spring", "summer", "autumn", "winter"),
    "north": ("autumn", "winter", "spring", "summer"),
}


def _build_seasons(hemisphere: Hemisphere) -> tuple[SeasonSpec, ...]:
    prefix = "Southern" if hemisphere == "south" else "Northern"
    specs: list[SeasonSpec] = []
    for idx, season_id in enumerate(_SEASON_ORDER_BY_HEMISPHERE[hemisphere]):
        name, arc, tagline = _SEASON_METADATA[season_id]
        week_start = idx * 13 + 1
        week_end = week_start + 12
        specs.append(
            SeasonSpec(
                id=season_id,
                name=name,
                index=idx,
                hemisphere=hemisphere,
                hemisphere_label=f"{prefix} {name} · Season {_ROMAN_QUARTERS[idx]}",
                gregorian_span=_QUARTER_GREGORIAN_SPANS[idx],
                astronomical_arc=arc,
                tagline=tagline,
                week_start=week_start,
                week_end=week_end,
                palette=SEASON_PALETTES[season_id],
            )
        )
    return tuple(specs)


SEASONS_BY_HEMISPHERE: dict[Hemisphere, tuple[SeasonSpec, ...]] = {
    hemisphere: _build_seasons(hemisphere) for hemisphere in HEMISPHERES
}

SEASON_LOOKUP_BY_HEMISPHERE: dict[Hemisphere, dict[SeasonId, SeasonSpec]] = {
    hemisphere: {season.id: season for season in seasons}
    for hemisphere, seasons in SEASONS_BY_HEMISPHERE.items()
}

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

_YEAR_FESTIVE_PALETTE = SeasonPalette(
    primary="#231F32",
    secondary="#4A3D6B",
    accent="#C89B3C",
    gold="#E5B95C",
    paper="#FAF6EC",
    ink="#1B1626",
    soft_bg="#EFEAF6",
    ring_bg="#E4DCF0",
)

_LEAP_FESTIVE_PALETTE = SeasonPalette(
    primary="#3D1C52",
    secondary="#7E2A53",
    accent="#D99B26",
    gold="#F2C14E",
    paper="#FDF7EC",
    ink="#261233",
    soft_bg="#F6EAF4",
    ring_bg="#ECD8E8",
)

FESTIVE_DAYS_BY_HEMISPHERE: dict[Hemisphere, dict[FestiveKind, FestiveDaySpec]] = {
    "south": {
        "year_day": FestiveDaySpec(
            kind="year_day",
            hemisphere="south",
            name="Day of Time",
            subtitle="Year Festive Day · Eve of Southern Spring",
            motto="A timeless threshold between Winter's stillness and Spring's first light.",
            symbol="❂",
            gregorian_month=9,
            gregorian_day=20,
            position_description="Between Winter Week 13 and Spring Week 1 (September 20)",
            icon_stem="festive_year",
            palette=_YEAR_FESTIVE_PALETTE,
        ),
        "leap_day": FestiveDaySpec(
            kind="leap_day",
            hemisphere="south",
            name="Day of the Great Turning",
            subtitle="Leap Festive Day · Southern Autumn Equinox",
            motto="A rare luminous pause bestowed only in leap years at the mid-year equinox.",
            symbol="✵",
            gregorian_month=3,
            gregorian_day=21,
            position_description="Between Summer Week 13 and Autumn Week 1 (March 21, Leap Years)",
            icon_stem="festive_leap",
            palette=_LEAP_FESTIVE_PALETTE,
        ),
    },
    "north": {
        "year_day": FestiveDaySpec(
            kind="year_day",
            hemisphere="north",
            name="Day of Time",
            subtitle="Year Festive Day · Eve of Northern Autumn",
            motto="A timeless threshold between Summer's radiance and Autumn's first harvest.",
            symbol="❂",
            gregorian_month=9,
            gregorian_day=20,
            position_description="Between Summer Week 13 and Autumn Week 1 (September 20)",
            icon_stem="festive_year",
            palette=_YEAR_FESTIVE_PALETTE,
        ),
        "leap_day": FestiveDaySpec(
            kind="leap_day",
            hemisphere="north",
            name="Day of the Great Turning",
            subtitle="Leap Festive Day · Northern Spring Equinox",
            motto="A rare luminous pause bestowed only in leap years at the Northern Spring Equinox.",
            symbol="✵",
            gregorian_month=3,
            gregorian_day=21,
            position_description="Between Winter Week 13 and Spring Week 1 (March 21, Leap Years)",
            icon_stem="festive_leap",
            palette=_LEAP_FESTIVE_PALETTE,
        ),
    },
}


def _season_week_templates(
    season_id: SeasonId,
    hemisphere: Hemisphere,
) -> tuple[tuple[int, str, str, str, str], ...]:
    """Return the 13 week templates (week_in_season, title, motif_key, motto, symbol) for a season."""
    is_south = hemisphere == "south"

    if season_id == "spring":
        swallow_motto = (
            "Swift wings return along southern currents."
            if is_south
            else "Swift wings return along northern currents."
        )
        return (
            (
                1,
                "Equinox Dawn",
                "equinox_dawn",
                "Light and shadow meet in perfect poise.",
                "◐",
            ),
            (
                2,
                "First Sprout",
                "first_sprout",
                "Twin green leaves break the quiet soil.",
                "🌱",
            ),
            (3, "Spring Rain", "spring_rain", "Soft clouds awaken thirsty earth.", "☂"),
            (
                4,
                "Waking Roots",
                "waking_roots",
                "Strength reaches downward before rising.",
                "⚘",
            ),
            (
                5,
                "First Blossom",
                "first_blossom",
                "Five open petals greet the warming wind.",
                "✿",
            ),
            (
                6,
                "Honeybee",
                "honeybee",
                "Patient craft weaves sweetness from bloom.",
                "⬡",
            ),
            (
                7,
                "Morning Dew",
                "morning_dew",
                "A single drop holds the whole morning sky.",
                "💧",
            ),
            (8, "Nesting Swallow", "nesting_swallow", swallow_motto, "🕊"),
            (
                9,
                "Pollen Wind",
                "pollen_wind",
                "Drifting seeds carry life across hills.",
                "༄",
            ),
            (
                10,
                "Clover Field",
                "clover_field",
                "Quiet abundance carpets the open meadow.",
                "☘",
            ),
            (
                11,
                "Monarch Wing",
                "monarch_wing",
                "Metamorphosis takes radiant flight.",
                "🦋",
            ),
            (
                12,
                "Green Canopy",
                "green_canopy",
                "Full foliage crowns the season of growth.",
                "🌳",
            ),
            (
                13,
                "Spring Balance",
                "spring_balance",
                "Pause in the green stillness to weigh what took root.",
                "⚖",
            ),
        )

    if season_id == "summer":
        wave_motto = (
            "Deep southern swells curl under bright skies."
            if is_south
            else "Deep summer swells curl under bright skies."
        )
        constellation = (
            (
                11,
                "Southern Cross",
                "southern_cross",
                "Four steadfast stars guide the clear night.",
                "✣",
            )
            if is_south
            else (
                11,
                "North Star",
                "north_star",
                "The steadfast pole star anchors the summer sky.",
                "✦",
            )
        )
        return (
            (
                1,
                "High Solstice",
                "high_solstice",
                "The noon shadow shrinks to its shortest measure.",
                "☀",
            ),
            (
                2,
                "Sunflower",
                "sunflower",
                "Golden spirals turn faithfully toward the light.",
                "🌻",
            ),
            (3, "Ocean Wave", "ocean_wave", wave_motto, "🌊"),
            (
                4,
                "Dragonfly",
                "dragonfly",
                "Iridescent wings hover above sunlit reeds.",
                "✧",
            ),
            (
                5,
                "Ripe Peach",
                "ripe_peach",
                "Orchard warmth ripens into fragrant sweetness.",
                "🍑",
            ),
            (
                6,
                "Cicada Song",
                "cicada_song",
                "Noon hums with the timeless chorus of heat.",
                "♫",
            ),
            (
                7,
                "Thundercloud",
                "thundercloud",
                "Towering summer storms clear the heavy air.",
                "⚡",
            ),
            (
                8,
                "Firefly Dusk",
                "firefly_dusk",
                "Living sparks lantern the warm twilight.",
                "✦",
            ),
            (
                9,
                "Coral Tide",
                "coral_tide",
                "Spiraling shells echo the rhythm of the sea.",
                "🐚",
            ),
            (
                10,
                "Wheat Sheaf",
                "wheat_sheaf",
                "Sun-cured grain bends ready for gathering.",
                "🌾",
            ),
            constellation,
            (
                12,
                "Desert Mirage",
                "desert_mirage",
                "Shimmering horizons test focus and endurance.",
                "≋",
            ),
            (
                13,
                "Summer Balance",
                "summer_balance",
                "Rest beneath the dial and temper peak fire.",
                "⚖",
            ),
        )

    if season_id == "autumn":
        return (
            (
                1,
                "Equinox Line",
                "equinox_line",
                "The pole's shadow traces a straight east-west line.",
                "━",
            ),
            (
                2,
                "Grape Vine",
                "grape_vine",
                "Rich clusters reward patient summer tending.",
                "🍇",
            ),
            (
                3,
                "Falling Leaf",
                "falling_leaf",
                "Crimson leaves teach the grace of letting go.",
                "🍁",
            ),
            (
                4,
                "Acorn & Oak",
                "acorn_oak",
                "Tomorrow's forest sleeps within a small shell.",
                "🌰",
            ),
            (
                5,
                "Harvest Moon",
                "harvest_moon",
                "Silver fullness watches over cooling fields.",
                "🌕",
            ),
            (
                6,
                "Migrating Flock",
                "migrating_flock",
                "Shared formation carries travelers further.",
                "∧",
            ),
            (
                7,
                "Forest Mushroom",
                "forest_mushroom",
                "Quiet renewal thrives beneath damp leaves.",
                "🍄",
            ),
            (
                8,
                "Golden Vessel",
                "golden_vessel",
                "Preserve the season's essence for cold days.",
                "🏺",
            ),
            (
                9,
                "Orb Weaver",
                "orb_weaver",
                "Delicate geometry catches the morning mist.",
                "🕸",
            ),
            (
                10,
                "Valley Mist",
                "valley_mist",
                "Low clouds soften sharp edges into mystery.",
                "☁",
            ),
            (
                11,
                "Lantern Glow",
                "lantern_glow",
                "Carried warmth answers the lengthening dusk.",
                "🏮",
            ),
            (
                12,
                "Bare Branches",
                "bare_branches",
                "Stripped to essentials, true form stands clear.",
                "ᛉ",
            ),
            (
                13,
                "Autumn Balance",
                "autumn_balance",
                "Weigh the harvest and prune habits before frost.",
                "⚖",
            ),
        )

    # Winter
    aurora = (
        (
            8,
            "Southern Aurora",
            "southern_aurora",
            "Curtains of light dance over southern polar skies.",
            "≋",
        )
        if is_south
        else (
            8,
            "Northern Aurora",
            "southern_aurora",
            "Curtains of light dance over northern polar skies.",
            "≋",
        )
    )
    return (
        (
            1,
            "Winter Solstice",
            "winter_solstice",
            "In the deepest night, the returning spark is born.",
            "☾",
        ),
        (
            2,
            "Frost Crystal",
            "frost_crystal",
            "Sixfold symmetry blooms in silent cold.",
            "❄",
        ),
        (
            3,
            "Hearth Flame",
            "hearth_flame",
            "Inner fire shelters community and craft.",
            "🔥",
        ),
        (
            4,
            "Evergreen Pine",
            "evergreen_pine",
            "Steadfast needles hold color through frost.",
            "🌲",
        ),
        (
            5,
            "Snowy Peak",
            "snowy_peak",
            "High ridges stand serene beneath bright stars.",
            "⛰",
        ),
        (
            6,
            "Owl Watch",
            "owl_watch",
            "Patient eyes read clearly through the dark.",
            "🦉",
        ),
        (
            7,
            "Frozen Lake",
            "frozen_lake",
            "Still ice mirrors the quiet winter zenith.",
            "◇",
        ),
        aurora,
        (
            9,
            "Deep Slumber",
            "deep_slumber",
            "Hidden below frost, unseen life gathers force.",
            "◎",
        ),
        (
            10,
            "Ice Stalactites",
            "ice_icicles",
            "Crystal spears catch the low oblique sun.",
            "▾",
        ),
        (
            11,
            "Comet Trail",
            "comet_trail",
            "A luminous visitor sweeps across clear midnight.",
            "☄",
        ),
        (
            12,
            "Melting Brook",
            "melting_brook",
            "First thaw murmurs beneath loosening ice.",
            "≈",
        ),
        (
            13,
            "Winter Balance",
            "winter_balance",
            "Turn the hourglass gently toward returning Spring.",
            "⚖",
        ),
    )


def _build_weeks(hemisphere: Hemisphere) -> tuple[WeekSpec, ...]:
    result: list[WeekSpec] = []
    week_of_year = 1
    for season_id in _SEASON_ORDER_BY_HEMISPHERE[hemisphere]:
        for week_in_season, title, motif_key, motto, symbol in _season_week_templates(
            season_id, hemisphere
        ):
            result.append(
                WeekSpec(
                    week_of_year=week_of_year,
                    hemisphere=hemisphere,
                    season_id=season_id,
                    week_of_season=week_in_season,
                    title=title,
                    motif_key=motif_key,
                    motto=motto,
                    symbol=symbol,
                    is_balance_week=(week_in_season == 13),
                )
            )
            week_of_year += 1
    return tuple(result)


WEEKS_BY_HEMISPHERE: dict[Hemisphere, tuple[WeekSpec, ...]] = {
    hemisphere: _build_weeks(hemisphere) for hemisphere in HEMISPHERES
}

WEEK_LOOKUP_BY_HEMISPHERE: dict[Hemisphere, dict[int, WeekSpec]] = {
    hemisphere: {week.week_of_year: week for week in weeks}
    for hemisphere, weeks in WEEKS_BY_HEMISPHERE.items()
}


def validate_hemisphere(hemisphere: str) -> Hemisphere:
    """Normalize and validate a hemisphere parameter ('south' or 'north')."""
    normalized = hemisphere.strip().lower()
    if normalized == "south":
        return "south"
    if normalized == "north":
        return "north"
    raise ValueError(f"Invalid hemisphere '{hemisphere}': expected 'south' or 'north'.")


def get_seasons(hemisphere: Hemisphere = DEFAULT_HEMISPHERE) -> tuple[SeasonSpec, ...]:
    """Return the 4 SeasonSpec entries in chronological order for `hemisphere`."""
    return SEASONS_BY_HEMISPHERE[hemisphere]


def get_season_by_id(
    season_id: SeasonId,
    hemisphere: Hemisphere = DEFAULT_HEMISPHERE,
) -> SeasonSpec:
    """Return the SeasonSpec for `season_id` in `hemisphere`."""
    return SEASON_LOOKUP_BY_HEMISPHERE[hemisphere][season_id]


def get_weeks(hemisphere: Hemisphere = DEFAULT_HEMISPHERE) -> tuple[WeekSpec, ...]:
    """Return all 52 WeekSpec entries in chronological order for `hemisphere`."""
    return WEEKS_BY_HEMISPHERE[hemisphere]


def get_week_by_number(
    week_of_year: int,
    hemisphere: Hemisphere = DEFAULT_HEMISPHERE,
) -> WeekSpec:
    """Return the WeekSpec for `week_of_year` (1..52) in `hemisphere`."""
    return WEEK_LOOKUP_BY_HEMISPHERE[hemisphere][week_of_year]


def get_weeks_for_season(
    season_id: SeasonId,
    hemisphere: Hemisphere = DEFAULT_HEMISPHERE,
) -> tuple[WeekSpec, ...]:
    """Return the 13 WeekSpec entries belonging to `season_id` in `hemisphere`."""
    return tuple(
        week for week in WEEKS_BY_HEMISPHERE[hemisphere] if week.season_id == season_id
    )


def get_festive_day(
    kind: FestiveKind,
    hemisphere: Hemisphere = DEFAULT_HEMISPHERE,
) -> FestiveDaySpec:
    """Return the hemisphere-specific FestiveDaySpec."""
    return FESTIVE_DAYS_BY_HEMISPHERE[hemisphere][kind]


# Backwards-compatible Southern Hemisphere defaults
SEASONS: tuple[SeasonSpec, ...] = SEASONS_BY_HEMISPHERE["south"]
SEASON_BY_ID: dict[SeasonId, SeasonSpec] = SEASON_LOOKUP_BY_HEMISPHERE["south"]
WEEKS: tuple[WeekSpec, ...] = WEEKS_BY_HEMISPHERE["south"]
WEEK_BY_NUMBER: dict[int, WeekSpec] = WEEK_LOOKUP_BY_HEMISPHERE["south"]
WEEKS_BY_SEASON: dict[SeasonId, tuple[WeekSpec, ...]] = {
    season.id: get_weeks_for_season(season.id, "south") for season in SEASONS
}
FESTIVE_YEAR_DAY: FestiveDaySpec = FESTIVE_DAYS_BY_HEMISPHERE["south"]["year_day"]
FESTIVE_LEAP_DAY: FestiveDaySpec = FESTIVE_DAYS_BY_HEMISPHERE["south"]["leap_day"]
FESTIVE_DAYS: dict[FestiveKind, FestiveDaySpec] = FESTIVE_DAYS_BY_HEMISPHERE["south"]
