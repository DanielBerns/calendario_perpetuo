# Perpetual Calendar (Southern Hemisphere Almanac)

A 52-week perpetual calendar anchored in the Southern Hemisphere with bespoke vector iconography, seasonal composite posters, a date lookup CLI, and a static website synchronized with the Western (Gregorian) calendar.

## Calendar Design

- **Structure:** 52 weeks × 7 days = 364 regular days, organized into **4 seasons of 13 weeks** each, plus **1 Festive Day** in common years (**2 Festive Days** in leap years).
- **12+1 Seasonal Rhythm:** Weeks 1–12 of each season are *Action* weeks; Week 13 is the *Balance & Rest* week.
- **Days of the Week:**
  1. **Day of Light**
  2. **Day of the Earth**
  3. **Day of the Water**
  4. **Day of the Air**
  5. **Day of the Stars**
  6. **Day of the Moon**
  7. **Day of the Sun**
- **Epoch:** **Monday, September 21, 2026** is **Day of Light, Week 1 of Spring, Year 1** (Southern Hemisphere).
- **Gregorian Synchronization & Leap Years:**
  - **Spring** (Weeks 1–13): `Sep 21 – Dec 20`
  - **Summer** (Weeks 14–26): `Dec 21 – Mar 21` (`Dec 21 – Mar 20` in leap years)
  - **Leap Festive Day — Day of the Great Turning** *(leap years only)*: `Mar 21` (Autumn Equinox, between Summer Week 13 and Autumn Week 1)
  - **Autumn** (Weeks 27–39): `Mar 22 – Jun 20`
  - **Winter** (Weeks 40–52): `Jun 21 – Sep 19`
  - **Year Festive Day — Day of Time** *(every year)*: `Sep 20` (Eve of Spring Equinox, between Winter Week 13 and Spring Week 1)

Placing the Leap Festive Day at the mid-year March 21 Equinox locks all four seasons and the Year Festive Day onto fixed Western calendar dates every year forever.

---

## Installation

### Prerequisites

- [uv](https://docs.astral.sh/uv/) (`0.10+`)
- `rsvg-convert` (`librsvg2-tools`) for high-resolution PNG export of the SVG icons and season posters (optional if running with `--svg-only`).

### Setup

```bash
cd perpetual_calendar
uv sync
```

---

## Configuration

Copy the example configuration file if you wish to override default asset paths, image sizes, or website parameters:

```bash
cp config/settings.example.yaml config/settings.yaml
```

Configuration is resolved in this order:
1. `--config <path>` CLI flag
2. `WORKING_DIRECTORY/config.yaml` or `CONFIG_FILE` environment variable
3. `config/settings.yaml` in the project directory
4. `~/Info/perpetual_calendar/config.yaml`
5. Built-in defaults

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `assets.output_dir` | `Path` | `assets` | Output directory for `icons/` and `seasons/` |
| `assets.icon_png_size` | `int` | `512` | PNG width/height in pixels for weekly & festive icons |
| `assets.season_png_size` | `int` | `1600` | PNG width/height in pixels for seasonal composite posters |
| `assets.export_png` | `bool` | `true` | Render PNG alongside SVG via `rsvg-convert` |
| `site.output_dir` | `Path` | `site` | Output directory for the generated static website |
| `site.title` | `str` | `Perpetual Calendar · Southern Hemisphere Almanac` | Website header title |
| `site.default_year` | `int` | `1` | Initial Perpetual Year shown on the website |
| `site.precomputed_start_year` | `int` | `1` | First year precomputed in `calendar_data.json` |
| `site.precomputed_end_year` | `int` | `6` | Last year precomputed in `calendar_data.json` |
| `logging.level` | `str` | `INFO` | Application log level |

---

## Initialization

Generate all 52 weekly icons, 2 festive day icons, and 4 seasonal composite posters (SVG + PNG), then build the synchronized static website:

```bash
uv run perpetual-assets
uv run perpetual-site
```

This creates:
- `assets/icons/week_01.svg` .. `week_52.svg` (and `.png`), plus `festive_year` and `festive_leap`
- `assets/seasons/spring.svg`, `summer.svg`, `autumn.svg`, `winter.svg` (and `.png`)
- `site/index.html` and all supporting self-contained static web assets

---

## Execution

### 1. Look Up Today or Any Date (`YYYYMMDD`)

```bash
# Today's date
uv run perpetual-date --today
# Or via the convenience script
uv run scripts/lookup_date.py --today

# Specific Gregorian dates (YYYYMMDD)
uv run perpetual-date 20260921   # Epoch: Day of Light, Week 1 of Spring, Year 1
uv run perpetual-date 20270920   # Year Festive Day (Day of Time)
uv run perpetual-date 20280321   # Leap Festive Day (Day of the Great Turning)

# Machine-readable JSON output (includes icon paths)
uv run perpetual-date 20260921 --json
```

### 2. Regenerate Icons & Season Composite Pictures

```bash
uv run perpetual-assets
# Or via convenience script
uv run scripts/generate_assets.py
```

### 3. Generate & Preview the Static Website

```bash
uv run perpetual-site
# Or via convenience script
uv run scripts/build_site.py --start-year 1 --end-year 6

# Serve locally
python3 -m http.server 8000 --directory site
```

### 4. Quality Assurance & Tests

```bash
uv run ruff check . && \
uv run ruff format --check . && \
uv run mypy src/ && \
uv run pytest
```
