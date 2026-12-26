# Perpetual Calendar (Dual-Hemisphere Solar Almanac)

A 52-week perpetual calendar with a **`hemisphere` (`south` / `north`) parameter**, bespoke vector iconography, seasonal 12+1 composite posters, a date lookup CLI, and a static website synchronized with the Western (Gregorian) calendar featuring a live South/North hemisphere toggle.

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
- **Global Epoch:** **Monday, September 21, 2026** is **Day of Light, Week 1 of Year 1** worldwide (**Spring Week 1** in `south`; **Autumn Week 1** in `north`).
- **Dual-Hemisphere Synchronization:** Both hemispheres share the exact same Perpetual Year, week numbers (`W01–W52`), 7-day cycle, and Festive Days on every date on Earth while flipping seasons, astronomical markers, and seasonal motifs by 6 months:

| Quarter / Festive Day | Western Dates | Southern Hemisphere (`south`) | Northern Hemisphere (`north`) |
| --- | --- | --- | --- |
| **Weeks 1–13** | `Sep 21 – Dec 20` | **Spring** (Spring Equinox → Summer Solstice) | **Autumn** (Autumn Equinox → Winter Solstice) |
| **Weeks 14–26** | `Dec 21 – Mar 21*` | **Summer** (Summer Solstice → Autumn Equinox) | **Winter** (Winter Solstice → Spring Equinox) |
| **Leap Festive Day** | `Mar 21` *(leap years)* | **Day of the Great Turning** · Autumn Equinox | **Day of the Great Turning** · Spring Equinox |
| **Weeks 27–39** | `Mar 22 – Jun 20` | **Autumn** (Autumn Equinox → Winter Solstice) | **Spring** (Spring Equinox → Summer Solstice) |
| **Weeks 40–52** | `Jun 21 – Sep 19` | **Winter** (Winter Solstice → Spring Equinox) | **Summer** (Summer Solstice → Autumn Equinox) |
| **Year Festive Day** | `Sep 20` *(every year)* | **Day of Time** · Eve of Spring | **Day of Time** · Eve of Autumn |

Placing the Leap Festive Day on March 21 absorbs February 29 cleanly so all four seasons and the Year Festive Day stay locked to fixed Western dates across centuries.

---

## Installation

### Prerequisites

- [uv](https://docs.astral.sh/uv/) (`0.10+`)
- `rsvg-convert` (`librsvg2-tools`) for high-resolution PNG export of SVG icons and season posters (optional when using `--svg-only`).

### Setup

```bash
cd perpetual_calendar
uv sync
```

---

## Configuration

Copy the example configuration file if you wish to override default hemisphere, asset paths, image sizes, or website parameters:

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
| `calendar.hemisphere` | `"south" \| "north"` | `"south"` | Default hemisphere for date lookups |
| `assets.output_dir` | `Path` | `assets` | Base output directory (`assets/south/` & `assets/north/`) |
| `assets.icon_png_size` | `int` | `512` | PNG width/height in pixels for weekly & festive icons |
| `assets.season_png_size` | `int` | `1600` | PNG width/height in pixels for seasonal composite posters |
| `assets.export_png` | `bool` | `true` | Render PNG alongside SVG via `rsvg-convert` |
| `site.output_dir` | `Path` | `site` | Output directory for the generated static website |
| `site.title` | `str` | `Perpetual Calendar · Solar Almanac` | Website header title |
| `site.default_hemisphere` | `"south" \| "north"` | `"south"` | Initial hemisphere shown when opening the site |
| `site.default_year` | `int` | `1` | Initial Perpetual Year shown on the website |
| `site.precomputed_start_year` | `int` | `1` | First year precomputed in `calendar_data.json` |
| `site.precomputed_end_year` | `int` | `6` | Last year precomputed in `calendar_data.json` |
| `logging.level` | `str` | `INFO` | Application log level |

---

## Initialization

Generate icons and seasonal composite posters for both hemispheres (SVG + PNG), then build the dual-hemisphere static website:

```bash
uv run perpetual-assets --hemisphere both
uv run perpetual-site --hemisphere south
```

This creates:
- `assets/south/icons/week_01..52.{svg,png}`, `festive_year.{svg,png}`, `festive_leap.{svg,png}`
- `assets/south/seasons/{spring,summer,autumn,winter}.{svg,png}`
- `assets/north/icons/week_01..52.{svg,png}`, `festive_year.{svg,png}`, `festive_leap.{svg,png}`
- `assets/north/seasons/{spring,summer,autumn,winter}.{svg,png}`
- `site/index.html` and all self-contained web assets with an interactive **South / North** switcher

---

## Execution

### 1. Look Up Today or Any Date (`YYYYMMDD`) in Either Hemisphere

```bash
# Today's date (Southern Hemisphere default, or Northern Hemisphere)
uv run perpetual-date --today
uv run perpetual-date --today --hemisphere north

# Same date compared across hemispheres
uv run perpetual-date 20260921 --hemisphere south   # Day of Light, Week 1 of Spring, Year 1
uv run perpetual-date 20260921 --hemisphere north   # Day of Light, Week 1 of Autumn, Year 1
uv run perpetual-date 20261226 --hemisphere south   # Day of the Moon, Week 1 of Summer (W14)
uv run perpetual-date 20261226 --hemisphere north   # Day of the Moon, Week 1 of Winter (W14)
uv run perpetual-date 20280321 --hemisphere north   # Leap Festive Day (Northern Spring Equinox)

# Machine-readable JSON output or via convenience script
uv run perpetual-date 20260921 --hemisphere north --json
uv run scripts/lookup_date.py --today --hemisphere north
```

### 2. Regenerate Icons & Season Composite Pictures

```bash
uv run perpetual-assets --hemisphere both
uv run perpetual-assets --hemisphere north
uv run scripts/generate_assets.py --hemisphere south
```

### 3. Generate & Preview the Static Website

```bash
# Default view set to south or north (live toggle switches both instantly)
uv run perpetual-site --hemisphere south
uv run perpetual-site --hemisphere north
uv run scripts/build_site.py --hemisphere north --start-year 1 --end-year 6

# Preview locally (also supports ?hemisphere=north or ?hemisphere=south)
python3 -m http.server 8000 --directory site
```

### 4. Quality Assurance & Tests

```bash
uv run ruff check . && \
uv run ruff format --check . && \
uv run mypy src/ && \
uv run pytest
```
