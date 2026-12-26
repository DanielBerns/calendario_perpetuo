"""Static website generator for the Dual-Hemisphere Perpetual Calendar."""

from __future__ import annotations

import json
import logging
import shutil
from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Any

from perpetual_calendar.artwork import generate_all_assets, hemisphere_assets_root
from perpetual_calendar.calendar_core import (
    EPOCH_GREGORIAN,
    PerpetualDate,
    generate_year_schedule,
)
from perpetual_calendar.weeks_catalog import (
    DAYS_OF_WEEK,
    DEFAULT_HEMISPHERE,
    HEMISPHERE_DISPLAY_NAMES,
    HEMISPHERES,
    Hemisphere,
    get_festive_day,
    get_seasons,
    get_weeks,
    validate_hemisphere,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class BuiltSite:
    """Paths produced by the static website build."""

    output_dir: Path
    default_hemisphere: Hemisphere
    index_html: Path
    styles_css: Path
    app_js: Path
    data_json: Path
    assets_dir: Path


def _serialize_day(pdate: PerpetualDate) -> dict[str, Any]:
    return {
        "gregorian": pdate.gregorian_date.isoformat(),
        "gregorianWeekday": pdate.gregorian_weekday,
        "hemisphere": pdate.hemisphere,
        "year": pdate.year,
        "isLeapYear": pdate.is_leap_year,
        "dayOfYear": pdate.day_of_year,
        "isFestive": pdate.is_festive_day,
        "festiveKind": pdate.festive_day.kind if pdate.festive_day else None,
        "dayName": pdate.display_day_name,
        "dayNumber": pdate.day_of_week.number if pdate.day_of_week else None,
        "seasonId": pdate.season.id if pdate.season else None,
        "weekOfYear": pdate.week_of_year,
        "weekOfSeason": pdate.week_of_season,
        "isBalanceWeek": pdate.is_balance_week,
        "iconStem": pdate.icon_stem,
        "marker": pdate.astronomical_marker,
    }


def _build_hemisphere_payload(
    hemisphere: Hemisphere,
    *,
    start_year: int,
    end_year: int,
    has_png: bool,
) -> dict[str, Any]:
    seasons_payload = [
        {
            "id": s.id,
            "name": s.name,
            "index": s.index,
            "hemisphere": s.hemisphere,
            "hemisphereLabel": s.hemisphere_label,
            "gregorianSpan": s.gregorian_span,
            "astronomicalArc": s.astronomical_arc,
            "tagline": s.tagline,
            "weekStart": s.week_start,
            "weekEnd": s.week_end,
            "posterSvg": f"assets/{hemisphere}/seasons/{s.id}.svg",
            "posterPng": f"assets/{hemisphere}/seasons/{s.id}.png" if has_png else None,
            "palette": {
                "primary": s.palette.primary,
                "secondary": s.palette.secondary,
                "accent": s.palette.accent,
                "gold": s.palette.gold,
                "paper": s.palette.paper,
                "ink": s.palette.ink,
                "softBg": s.palette.soft_bg,
                "ringBg": s.palette.ring_bg,
            },
        }
        for s in get_seasons(hemisphere)
    ]

    weeks_payload = [
        {
            "weekOfYear": w.week_of_year,
            "hemisphere": w.hemisphere,
            "seasonId": w.season_id,
            "weekOfSeason": w.week_of_season,
            "title": w.title,
            "motto": w.motto,
            "symbol": w.symbol,
            "isBalanceWeek": w.is_balance_week,
            "iconStem": w.icon_stem,
            "iconSvg": f"assets/{hemisphere}/icons/{w.icon_stem}.svg",
            "iconPng": f"assets/{hemisphere}/icons/{w.icon_stem}.png"
            if has_png
            else None,
        }
        for w in get_weeks(hemisphere)
    ]

    festive_payload = {
        kind: {
            "kind": f.kind,
            "hemisphere": f.hemisphere,
            "name": f.name,
            "subtitle": f.subtitle,
            "motto": f.motto,
            "symbol": f.symbol,
            "positionDescription": f.position_description,
            "iconStem": f.icon_stem,
            "iconSvg": f"assets/{hemisphere}/icons/{f.icon_stem}.svg",
            "iconPng": f"assets/{hemisphere}/icons/{f.icon_stem}.png"
            if has_png
            else None,
        }
        for kind in ("year_day", "leap_day")
        for f in (get_festive_day(kind, hemisphere),)
    }

    precomputed_years: dict[str, Any] = {}
    for year in range(start_year, end_year + 1):
        sched = generate_year_schedule(year, hemisphere=hemisphere)
        precomputed_years[str(year)] = {
            "year": sched.year,
            "hemisphere": sched.hemisphere,
            "isLeapYear": sched.is_leap_year,
            "startDate": sched.start_date.isoformat(),
            "endDate": sched.end_date.isoformat(),
            "leapFestiveDay": (
                _serialize_day(sched.leap_festive_day)
                if sched.leap_festive_day is not None
                else None
            ),
            "yearFestiveDay": _serialize_day(sched.year_festive_day),
            "seasons": [
                {
                    "seasonId": season_sched.season.id,
                    "weeks": [
                        {
                            "weekOfYear": wk.week_spec.week_of_year,
                            "days": [_serialize_day(day) for day in wk.days],
                        }
                        for wk in season_sched.weeks
                    ],
                }
                for season_sched in sched.seasons
            ],
        }

    return {
        "id": hemisphere,
        "displayName": HEMISPHERE_DISPLAY_NAMES[hemisphere],
        "seasons": seasons_payload,
        "weeks": weeks_payload,
        "festiveDays": festive_payload,
        "precomputedYears": precomputed_years,
    }


def _build_catalog_payload(
    *,
    site_title: str,
    default_hemisphere: Hemisphere,
    default_year: int,
    start_year: int,
    end_year: int,
    has_png: bool,
) -> dict[str, Any]:
    days_payload = [
        {
            "number": d.number,
            "name": d.name,
            "shortName": d.short_name,
            "symbol": d.symbol,
            "element": d.element,
            "balanceFocus": d.balance_focus,
            "balancePrompt": d.balance_prompt,
        }
        for d in DAYS_OF_WEEK
    ]

    return {
        "siteTitle": site_title,
        "epochGregorian": EPOCH_GREGORIAN.isoformat(),
        "defaultHemisphere": default_hemisphere,
        "defaultYear": default_year,
        "precomputedRange": [start_year, end_year],
        "hasPng": has_png,
        "daysOfWeek": days_payload,
        "hemispheres": {
            hemi: _build_hemisphere_payload(
                hemi,
                start_year=start_year,
                end_year=end_year,
                has_png=has_png,
            )
            for hemi in HEMISPHERES
        },
    }


def _render_css() -> str:
    return """/* Perpetual Calendar · Dual-Hemisphere Solar Almanac Stylesheet */
:root {
  --bg: #f6f2e7;
  --surface: #fcfaf4;
  --surface-alt: #f0eadc;
  --ink: #1a2125;
  --ink-muted: #525d63;
  --border: #ddd3be;
  --gold: #c69638;
  --gold-soft: #f7ebd1;
  --spring: #1b4d3e;
  --spring-soft: #e8f3eb;
  --summer: #9a3412;
  --summer-soft: #fdf0d8;
  --autumn: #7c2d12;
  --autumn-soft: #f5e7db;
  --winter: #1e3a5f;
  --winter-soft: #e6eef8;
  --festive: #261b3a;
  --leap: #461c5c;
  --serif: 'Inria Serif', 'Crimson', 'Garamond Libre', Georgia, serif;
  --sans: 'Inria Sans', 'Cantarell', -apple-system, BlinkMacSystemFont, sans-serif;
  --radius: 14px;
  --shadow: 0 10px 30px rgba(26, 33, 37, 0.07);
}

*, *::before, *::after {
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
}

body {
  margin: 0;
  font-family: var(--sans);
  color: var(--ink);
  background:
    radial-gradient(circle at 12% 8%, rgba(198, 150, 56, 0.09), transparent 36%),
    radial-gradient(circle at 88% 12%, rgba(27, 77, 62, 0.07), transparent 40%),
    var(--bg);
  line-height: 1.55;
  min-height: 100vh;
}

a {
  color: inherit;
}

button, input, select {
  font-family: inherit;
}

.shell {
  max-width: 1320px;
  margin: 0 auto;
  padding: 0 22px 64px;
}

/* Header & Navigation */
.topbar {
  position: sticky;
  top: 0;
  z-index: 40;
  background: rgba(246, 242, 231, 0.94);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
}

.topbar-inner {
  max-width: 1320px;
  margin: 0 auto;
  padding: 13px 22px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-mark {
  width: 40px;
  height: 40px;
  flex-shrink: 0;
}

.brand-title {
  font-family: var(--serif);
  font-size: 1.2rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  margin: 0;
}

.brand-sub {
  font-size: 0.78rem;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: var(--ink-muted);
  margin: 0;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}

/* Segmented Hemisphere Switcher */
.hemi-switch {
  display: inline-flex;
  align-items: center;
  padding: 3px;
  border-radius: 999px;
  background: var(--surface-alt);
  border: 1px solid var(--border);
  gap: 2px;
}

.hemi-btn {
  border: none;
  background: transparent;
  color: var(--ink-muted);
  padding: 6px 13px;
  border-radius: 999px;
  font-size: 0.82rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  transition: all 0.16s ease;
}

.hemi-btn:hover {
  color: var(--ink);
}

.hemi-btn.active {
  background: var(--gold);
  color: #1f1504;
  box-shadow: 0 2px 6px rgba(198, 150, 56, 0.35);
}

.nav-tabs {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.tab-btn {
  border: 1px solid transparent;
  background: transparent;
  color: var(--ink-muted);
  padding: 8px 14px;
  border-radius: 999px;
  font-size: 0.88rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.18s ease;
}

.tab-btn:hover {
  color: var(--ink);
  background: rgba(198, 150, 56, 0.12);
}

.tab-btn.active {
  color: var(--surface);
  background: var(--ink);
  border-color: var(--ink);
}

/* Hero / Synced Date Inspector */
.hero {
  margin-top: 26px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 28px;
  box-shadow: var(--shadow);
  display: grid;
  grid-template-columns: 184px 1fr 290px;
  gap: 28px;
  align-items: center;
  position: relative;
  overflow: hidden;
}

.hero::before {
  content: "";
  position: absolute;
  inset: 0;
  border-top: 4px solid var(--hero-accent, var(--gold));
  pointer-events: none;
}

.hero-icon-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.hero-icon {
  width: 172px;
  height: 172px;
  filter: drop-shadow(0 8px 18px rgba(26, 33, 37, 0.12));
  transition: transform 0.25s ease;
}

.hero-icon:hover {
  transform: scale(1.03);
}

.hero-badge-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  margin-bottom: 10px;
}

.pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  background: var(--surface-alt);
  color: var(--ink);
  border: 1px solid var(--border);
}

.pill-gold {
  background: var(--gold-soft);
  color: #6b4c0e;
  border-color: var(--gold);
}

.pill-festive {
  background: var(--festive);
  color: #f8dfa2;
  border-color: var(--gold);
}

.pill-leap {
  background: var(--leap);
  color: #fce2a6;
  border-color: var(--gold);
}

.hero-day {
  font-family: var(--serif);
  font-size: clamp(1.9rem, 3vw, 2.55rem);
  font-weight: 700;
  margin: 0 0 6px;
  line-height: 1.15;
}

.hero-meta {
  font-size: 1.05rem;
  color: var(--ink);
  margin: 0 0 8px;
}

.hero-motto {
  font-family: var(--serif);
  font-style: italic;
  color: var(--ink-muted);
  margin: 0 0 12px;
  font-size: 1rem;
}

.hero-western {
  font-size: 0.92rem;
  color: var(--ink-muted);
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

.balance-note {
  margin-top: 12px;
  padding: 10px 14px;
  border-radius: 10px;
  background: var(--gold-soft);
  border-left: 3px solid var(--gold);
  font-size: 0.88rem;
  color: #4f3809;
}

.hero-controls {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-left: 22px;
  border-left: 1px solid var(--border);
}

.control-label {
  font-size: 0.74rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--ink-muted);
  display: block;
  margin-bottom: 5px;
}

.date-row {
  display: flex;
  gap: 8px;
}

.date-input {
  flex: 1;
  padding: 9px 11px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--ink);
  font-size: 0.92rem;
}

.btn {
  padding: 9px 14px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--surface-alt);
  color: var(--ink);
  font-size: 0.86rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.16s ease;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}

.btn:hover {
  border-color: var(--gold);
  background: var(--gold-soft);
}

.btn-primary {
  background: var(--ink);
  color: var(--surface);
  border-color: var(--ink);
}

.btn-primary:hover {
  background: #2f3b42;
  border-color: #2f3b42;
  color: #fff;
}

.quick-jumps {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.quick-jumps .btn {
  padding: 5px 10px;
  font-size: 0.77rem;
}

/* Year Toolbar */
.year-toolbar {
  margin-top: 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  padding: 16px 20px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
}

.year-nav {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.year-heading {
  font-family: var(--serif);
  font-size: 1.35rem;
  font-weight: 700;
  margin: 0;
}

.year-span {
  font-size: 0.88rem;
  color: var(--ink-muted);
}

.season-pills {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.season-pill {
  padding: 6px 13px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--bg);
  font-size: 0.83rem;
  font-weight: 600;
  text-decoration: none;
  transition: transform 0.15s ease, border-color 0.15s ease;
}

.season-pill:hover {
  transform: translateY(-1px);
  border-color: var(--gold);
}

/* Views */
.view-panel {
  display: none;
  margin-top: 22px;
}

.view-panel.active {
  display: block;
}

/* Season Calendar Blocks */
.season-card {
  margin-bottom: 28px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 18px;
  overflow: hidden;
  box-shadow: var(--shadow);
}

.season-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  padding: 20px 24px;
  border-bottom: 1px solid var(--border);
  background: var(--season-soft, var(--surface-alt));
  border-left: 6px solid var(--season-primary, var(--ink));
}

.season-title-group h2 {
  font-family: var(--serif);
  font-size: 1.6rem;
  margin: 0 0 3px;
  color: var(--season-primary, var(--ink));
}

.season-title-group p {
  margin: 0;
  font-size: 0.88rem;
  color: var(--ink-muted);
}

.season-table-wrap {
  overflow-x: auto;
}

.cal-table {
  width: 100%;
  border-collapse: collapse;
  min-width: 820px;
}

.cal-table th {
  text-align: center;
  padding: 12px 8px;
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--ink-muted);
  background: rgba(246, 242, 231, 0.75);
  border-bottom: 1px solid var(--border);
}

.cal-table th.week-col {
  text-align: left;
  padding-left: 18px;
  width: 245px;
}

.day-header-symbol {
  display: block;
  font-size: 1rem;
  margin-bottom: 2px;
  color: var(--gold);
}

.cal-table td {
  border-bottom: 1px solid #ebe3d3;
  vertical-align: middle;
}

.cal-table tr:last-child td {
  border-bottom: none;
}

.cal-table tr.balance-row {
  background: linear-gradient(90deg, rgba(198, 150, 56, 0.14), rgba(198, 150, 56, 0.06));
}

.week-cell {
  padding: 10px 12px 10px 18px;
}

.week-cell-btn {
  display: flex;
  align-items: center;
  gap: 11px;
  width: 100%;
  background: transparent;
  border: none;
  padding: 2px;
  text-align: left;
  cursor: pointer;
  border-radius: 10px;
  transition: background 0.15s ease;
}

.week-cell-btn:hover {
  background: rgba(198, 150, 56, 0.14);
}

.week-thumb {
  width: 48px;
  height: 48px;
  flex-shrink: 0;
}

.week-label-main {
  font-family: var(--serif);
  font-weight: 700;
  font-size: 0.96rem;
  color: var(--ink);
  display: block;
}

.week-label-sub {
  font-size: 0.76rem;
  color: var(--ink-muted);
  display: block;
}

.balance-tag {
  display: inline-block;
  margin-top: 2px;
  padding: 1px 7px;
  border-radius: 999px;
  background: var(--gold);
  color: #211604;
  font-size: 0.66rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.day-cell {
  padding: 6px;
  text-align: center;
}

.day-btn {
  width: 100%;
  min-height: 60px;
  border: 1px solid transparent;
  border-radius: 10px;
  background: transparent;
  padding: 7px 6px;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  transition: all 0.15s ease;
}

.day-btn:hover {
  background: var(--surface-alt);
  border-color: var(--gold);
}

.day-btn.is-today {
  background: var(--gold-soft);
  border: 2px solid var(--gold);
  box-shadow: 0 0 0 2px rgba(198, 150, 56, 0.22);
}

.day-btn.is-selected {
  background: var(--ink);
  color: var(--surface);
  border-color: var(--ink);
}

.day-btn.is-selected .day-wd,
.day-btn.is-selected .day-focus,
.day-btn.is-selected .day-marker {
  color: #ebd59d;
}

.day-greg {
  font-weight: 700;
  font-size: 0.92rem;
}

.day-wd {
  font-size: 0.72rem;
  color: var(--ink-muted);
}

.day-focus {
  font-size: 0.66rem;
  font-weight: 700;
  color: #7c5911;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.day-marker {
  font-size: 0.65rem;
  font-weight: 700;
  color: var(--season-primary, var(--gold));
}

.today-dot {
  font-size: 0.62rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  color: #7c560b;
}

/* Ceremonial Festive Day Banners */
.festive-banner {
  margin: 26px 0;
  border-radius: 18px;
  padding: 22px 26px;
  color: #fbf5e6;
  background: linear-gradient(135deg, #211b33 0%, #3d2e5c 100%);
  border: 2px solid var(--gold);
  box-shadow: var(--shadow);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  flex-wrap: wrap;
  cursor: pointer;
  transition: transform 0.16s ease;
}

.festive-banner:hover {
  transform: translateY(-2px);
}

.festive-banner.leap-banner {
  background: linear-gradient(135deg, #3c1852 0%, #7d2850 60%, #9b551c 100%);
}

.festive-banner.is-selected {
  box-shadow: 0 0 0 4px rgba(198, 150, 56, 0.45), var(--shadow);
}

.festive-left {
  display: flex;
  align-items: center;
  gap: 18px;
}

.festive-icon {
  width: 82px;
  height: 82px;
  flex-shrink: 0;
}

.festive-banner h3 {
  font-family: var(--serif);
  font-size: 1.45rem;
  margin: 0 0 4px;
  color: #f9dfa0;
}

.festive-banner p {
  margin: 0;
  font-size: 0.92rem;
  color: rgba(251, 245, 230, 0.88);
}

.festive-date-box {
  text-align: right;
  padding: 10px 16px;
  border-radius: 12px;
  background: rgba(0, 0, 0, 0.24);
  border: 1px solid rgba(242, 193, 78, 0.45);
}

.festive-date-box strong {
  display: block;
  font-family: var(--serif);
  font-size: 1.1rem;
  color: #fce4a8;
}

.festive-date-box span {
  font-size: 0.8rem;
  color: rgba(251, 245, 230, 0.82);
}

/* Season Posters Gallery */
.posters-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
  gap: 24px;
}

.poster-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 18px;
  overflow: hidden;
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
}

.poster-img-btn {
  border: none;
  padding: 0;
  background: var(--surface-alt);
  cursor: zoom-in;
  display: block;
}

.poster-img-btn img {
  width: 100%;
  aspect-ratio: 1 / 1;
  display: block;
  object-fit: contain;
}

.poster-body {
  padding: 18px 20px 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.poster-body h3 {
  font-family: var(--serif);
  font-size: 1.35rem;
  margin: 0;
}

.poster-body p {
  margin: 0;
  font-size: 0.9rem;
  color: var(--ink-muted);
}

.poster-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 4px;
}

/* 52-Week Icon Atlas */
.atlas-controls {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 18px;
}

.filter-pills {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.search-input {
  padding: 9px 14px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
  min-width: 240px;
  font-size: 0.9rem;
}

.atlas-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(195px, 1fr));
  gap: 16px;
}

.atlas-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 16px 14px;
  text-align: center;
  cursor: pointer;
  transition: transform 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.atlas-card:hover {
  transform: translateY(-3px);
  border-color: var(--gold);
  box-shadow: var(--shadow);
}

.atlas-card.is-balance {
  border-color: var(--gold);
  background: linear-gradient(180deg, #fffdf7 0%, #fbf3df 100%);
}

.atlas-card img {
  width: 112px;
  height: 112px;
}

.atlas-card h4 {
  font-family: var(--serif);
  font-size: 1.02rem;
  margin: 0;
}

.atlas-card .atlas-sub {
  font-size: 0.78rem;
  color: var(--ink-muted);
}

.atlas-card .atlas-dates {
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--ink);
  padding: 3px 9px;
  border-radius: 999px;
  background: var(--surface-alt);
}

/* Guide View */
.guide-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
  gap: 20px;
}

.guide-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 22px 24px;
  box-shadow: var(--shadow);
}

.guide-card h3 {
  font-family: var(--serif);
  margin: 0 0 10px;
  font-size: 1.3rem;
}

.guide-card p, .guide-card li {
  font-size: 0.93rem;
  color: var(--ink-muted);
}

.guide-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 12px;
  font-size: 0.88rem;
}

.guide-table th, .guide-table td {
  padding: 9px 10px;
  border-bottom: 1px solid var(--border);
  text-align: left;
}

.guide-table th {
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--ink-muted);
}

/* Modal / Lightbox */
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(16, 20, 24, 0.74);
  backdrop-filter: blur(4px);
  display: none;
  align-items: center;
  justify-content: center;
  padding: 20px;
  z-index: 100;
}

.modal-backdrop.open {
  display: flex;
}

.modal-box {
  background: var(--surface);
  border: 1px solid var(--gold);
  border-radius: 20px;
  max-width: 780px;
  width: 100%;
  max-height: 92vh;
  overflow-y: auto;
  padding: 24px;
  position: relative;
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.35);
}

.modal-box.poster-modal {
  max-width: 920px;
  text-align: center;
}

.modal-close {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 36px;
  height: 36px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface-alt);
  font-size: 1.1rem;
  cursor: pointer;
}

.modal-week-layout {
  display: grid;
  grid-template-columns: 200px 1fr;
  gap: 22px;
  align-items: start;
}

.modal-week-days {
  list-style: none;
  padding: 0;
  margin: 14px 0 0;
  display: grid;
  gap: 6px;
}

.modal-week-days li {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 7px 11px;
  border-radius: 9px;
  background: var(--surface-alt);
  font-size: 0.87rem;
}

.footer {
  margin-top: 44px;
  padding-top: 20px;
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 0.84rem;
  color: var(--ink-muted);
}

@media (max-width: 980px) {
  .hero {
    grid-template-columns: 1fr;
    text-align: center;
  }
  .hero-badge-row, .hero-western, .quick-jumps {
    justify-content: center;
  }
  .hero-controls {
    border-left: none;
    border-top: 1px solid var(--border);
    padding-left: 0;
    padding-top: 18px;
  }
  .modal-week-layout {
    grid-template-columns: 1fr;
    text-align: center;
  }
  .modal-week-layout img {
    margin: 0 auto;
  }
}
"""


def _render_js() -> str:
    return """/* Perpetual Calendar · Dual-Hemisphere Synchronized Client */
(() => {
  "use strict";

  const MS_PER_DAY = 86400000;
  const LEAP_DAY_OFFSET = 182;
  const REGULAR_DAYS = 364;
  const STORAGE_KEY = "perpetual_calendar_hemisphere";
  const MONTHS_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const MONTHS_LONG = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
  ];
  const WEEKDAYS_SHORT = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  const WEEKDAYS_LONG = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

  const bootstrapEl = document.getElementById("almanac-bootstrap");
  if (!bootstrapEl) return;
  const DATA = JSON.parse(bootstrapEl.textContent || "{}");
  const DAY_MAP = Object.fromEntries(DATA.daysOfWeek.map((d) => [d.number, d]));

  function getHemiData(hemi) {
    return DATA.hemispheres[hemi] || DATA.hemispheres.south;
  }

  function getSeasonMap(hemi) {
    return Object.fromEntries(getHemiData(hemi).seasons.map((s) => [s.id, s]));
  }

  function getWeekMap(hemi) {
    return Object.fromEntries(getHemiData(hemi).weeks.map((w) => [w.weekOfYear, w]));
  }

  function isGregorianLeap(gy) {
    return (gy % 4 === 0 && gy % 100 !== 0) || (gy % 400 === 0);
  }

  function makeUtcDate(y, m, d) {
    return new Date(Date.UTC(y, m - 1, d));
  }

  function formatIso(dt) {
    const y = dt.getUTCFullYear();
    const m = String(dt.getUTCMonth() + 1).padStart(2, "0");
    const d = String(dt.getUTCDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }

  function parseIso(iso) {
    const [y, m, d] = iso.split("-").map(Number);
    return makeUtcDate(y, m, d);
  }

  function formatLongGregorian(iso) {
    const dt = parseIso(iso);
    return `${WEEKDAYS_LONG[dt.getUTCDay()]}, ${MONTHS_LONG[dt.getUTCMonth()]} ${dt.getUTCDate()}, ${dt.getUTCFullYear()}`;
  }

  function formatShortGregorian(iso) {
    const dt = parseIso(iso);
    return `${MONTHS_SHORT[dt.getUTCMonth()]} ${dt.getUTCDate()}`;
  }

  function getLocalTodayIso() {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    const d = String(now.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }

  function resolveInitialHemisphere() {
    try {
      const params = new URLSearchParams(window.location.search);
      const q = (params.get("hemisphere") || "").toLowerCase();
      if (q === "south" || q === "north") return q;
    } catch (_err) {
      // Ignore query errors on restricted origins
    }
    try {
      const saved = (window.localStorage.getItem(STORAGE_KEY) || "").toLowerCase();
      if (saved === "south" || saved === "north") return saved;
    } catch (_err) {
      // Ignore storage errors on file:// or private mode
    }
    return DATA.defaultHemisphere === "north" ? "north" : "south";
  }

  function gregorianToPerpetual(iso, hemi) {
    const hData = getHemiData(hemi);
    const weekMap = getWeekMap(hemi);
    const isSouth = hemi === "south";

    const dt = parseIso(iso);
    const gy = dt.getUTCFullYear();
    const gm = dt.getUTCMonth() + 1;
    const gd = dt.getUTCDate();
    const sept21 = makeUtcDate(gy, 9, 21);
    const cycleStartGy = dt >= sept21 ? gy : gy - 1;
    const perpetualYear = cycleStartGy - 2025;
    const cycleStart = makeUtcDate(cycleStartGy, 9, 21);
    const isLeapYear = isGregorianLeap(cycleStartGy + 1);
    const offset = Math.round((dt.getTime() - cycleStart.getTime()) / MS_PER_DAY);
    const dayOfYear = offset + 1;
    const gregorianWeekday = WEEKDAYS_LONG[dt.getUTCDay()];

    if (isLeapYear && offset === LEAP_DAY_OFFSET) {
      const f = hData.festiveDays.leap_day;
      return {
        gregorian: iso,
        gregorianWeekday,
        hemisphere: hemi,
        year: perpetualYear,
        isLeapYear: true,
        dayOfYear,
        isFestive: true,
        festiveKind: "leap_day",
        dayName: f.name,
        dayNumber: null,
        seasonId: null,
        weekOfYear: null,
        weekOfSeason: null,
        isBalanceWeek: false,
        iconStem: f.iconStem,
        marker: isSouth ? "Autumn Equinox · Leap Festive Day" : "Spring Equinox · Leap Festive Day",
      };
    }

    const yearDayOffset = REGULAR_DAYS + (isLeapYear ? 1 : 0);
    if (offset === yearDayOffset) {
      const f = hData.festiveDays.year_day;
      return {
        gregorian: iso,
        gregorianWeekday,
        hemisphere: hemi,
        year: perpetualYear,
        isLeapYear,
        dayOfYear,
        isFestive: true,
        festiveKind: "year_day",
        dayName: f.name,
        dayNumber: null,
        seasonId: null,
        weekOfYear: null,
        weekOfSeason: null,
        isBalanceWeek: false,
        iconStem: f.iconStem,
        marker: isSouth ? "Eve of Spring · Day of Time" : "Eve of Autumn · Day of Time",
      };
    }

    const regularIndex = isLeapYear && offset > LEAP_DAY_OFFSET ? offset - 1 : offset;
    const weekOfYear = Math.floor(regularIndex / 7) + 1;
    const dayNumber = (regularIndex % 7) + 1;
    const seasonIndex = Math.floor((weekOfYear - 1) / 13);
    const weekOfSeason = ((weekOfYear - 1) % 13) + 1;
    const season = hData.seasons[seasonIndex];
    const weekSpec = weekMap[weekOfYear];
    const daySpec = DAY_MAP[dayNumber];

    let marker = null;
    if (gm === 9 && gd === 21) marker = isSouth ? "Spring Equinox · New Year" : "Autumn Equinox · New Year";
    else if (gm === 12 && gd === 21) marker = isSouth ? "Summer Solstice" : "Winter Solstice";
    else if (gm === 3 && gd === 22) marker = isSouth ? "Autumn Equinox" : "Spring Equinox";
    else if (gm === 6 && gd === 21) marker = isSouth ? "Winter Solstice" : "Summer Solstice";

    return {
      gregorian: iso,
      gregorianWeekday,
      hemisphere: hemi,
      year: perpetualYear,
      isLeapYear,
      dayOfYear,
      isFestive: false,
      festiveKind: null,
      dayName: daySpec.name,
      dayNumber,
      seasonId: season.id,
      weekOfYear,
      weekOfSeason,
      isBalanceWeek: weekSpec.isBalanceWeek,
      iconStem: weekSpec.iconStem,
      marker,
    };
  }

  function getYearSchedule(perpetualYear, hemi) {
    const hData = getHemiData(hemi);
    const cached = hData.precomputedYears[String(perpetualYear)];
    if (cached) return cached;

    const startGy = 2025 + perpetualYear;
    const startDt = makeUtcDate(startGy, 9, 21);
    const endDt = makeUtcDate(startGy + 1, 9, 20);
    const isLeapYear = isGregorianLeap(startGy + 1);
    const totalDays = isLeapYear ? 366 : 365;

    const daysByWeek = new Map();
    for (let w = 1; w <= 52; w++) daysByWeek.set(w, []);
    let leapFestiveDay = null;
    let yearFestiveDay = null;

    for (let i = 0; i < totalDays; i++) {
      const dt = new Date(startDt.getTime() + i * MS_PER_DAY);
      const entry = gregorianToPerpetual(formatIso(dt), hemi);
      if (entry.isFestive) {
        if (entry.festiveKind === "leap_day") leapFestiveDay = entry;
        else yearFestiveDay = entry;
      } else {
        daysByWeek.get(entry.weekOfYear).push(entry);
      }
    }

    const schedule = {
      year: perpetualYear,
      hemisphere: hemi,
      isLeapYear,
      startDate: formatIso(startDt),
      endDate: formatIso(endDt),
      leapFestiveDay,
      yearFestiveDay,
      seasons: hData.seasons.map((s) => ({
        seasonId: s.id,
        weeks: Array.from({ length: 13 }, (_, idx) => {
          const wNum = s.weekStart + idx;
          return { weekOfYear: wNum, days: daysByWeek.get(wNum) };
        }),
      })),
    };
    hData.precomputedYears[String(perpetualYear)] = schedule;
    return schedule;
  }

  // Application State
  const todayIso = getLocalTodayIso();
  const initialHemisphere = resolveInitialHemisphere();
  const todayPerpetual = gregorianToPerpetual(todayIso, initialHemisphere);
  const state = {
    hemisphere: initialHemisphere,
    activeTab: "calendar",
    selectedIso: todayIso,
    activeYear: todayPerpetual.year >= 1 && todayPerpetual.year <= 20 ? todayPerpetual.year : DATA.defaultYear,
    atlasFilter: "all",
    atlasQuery: "",
  };

  function renderHeaderHemisphere() {
    const hData = getHemiData(state.hemisphere);
    document.getElementById("brand-sub").textContent = `${hData.displayName} · 52 Weeks + Festive Days`;
    document.getElementById("brand-mark").src = `assets/${state.hemisphere}/icons/week_01.svg`;
    document.getElementById("footer-hemi-note").textContent =
      `Perpetual Calendar · ${hData.displayName} · Global Epoch: Monday, September 21, 2026`;
    document.querySelectorAll("[data-hemisphere]").forEach((btn) => {
      const active = btn.dataset.hemisphere === state.hemisphere;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-pressed", String(active));
    });
  }

  function renderHero() {
    const hemi = state.hemisphere;
    const hData = getHemiData(hemi);
    const seasonMap = getSeasonMap(hemi);
    const weekMap = getWeekMap(hemi);
    const p = gregorianToPerpetual(state.selectedIso, hemi);
    const hero = document.getElementById("hero-panel");
    const isToday = p.gregorian === todayIso;

    let accent = "#c69638";
    const iconSrc = `assets/${hemi}/icons/${p.iconStem}.svg`;
    const badges = [];
    let metaLine = "";
    let mottoLine = "";
    let balanceHtml = "";

    if (isToday) {
      badges.push('<span class="pill pill-gold">Today · Live Sync</span>');
    }
    badges.push(`<span class="pill">${hemi === "south" ? "Southern" : "Northern"} Hemisphere</span>`);
    badges.push(
      `<span class="pill">Year ${p.year}${p.isLeapYear ? " · Leap Year ★" : ""}</span>`
    );

    if (p.isFestive) {
      const f = hData.festiveDays[p.festiveKind];
      accent = p.festiveKind === "leap_day" ? "#7e2a53" : "#4a3d6b";
      badges.push(
        `<span class="pill ${p.festiveKind === "leap_day" ? "pill-leap" : "pill-festive"}">${f.symbol} ${f.subtitle}</span>`
      );
      metaLine = `Outside the 52-week cycle · Day ${p.dayOfYear} of ${p.isLeapYear ? 366 : 365}`;
      mottoLine = f.motto;
    } else {
      const season = seasonMap[p.seasonId];
      const week = weekMap[p.weekOfYear];
      const daySpec = DAY_MAP[p.dayNumber];
      accent = season.palette.primary;
      badges.push(
        `<span class="pill" style="background:${season.palette.softBg};color:${season.palette.primary};border-color:${season.palette.gold};">${season.name} · Week ${p.weekOfSeason} of 13</span>`
      );
      if (p.isBalanceWeek) {
        badges.push('<span class="pill pill-gold">★ Balance &amp; Rest Week</span>');
        balanceHtml = `
          <div class="balance-note">
            <strong>Week 13 Focus · ${daySpec.balanceFocus}:</strong> ${daySpec.balancePrompt}
          </div>
        `;
      }
      metaLine = `Week ${p.weekOfYear} of 52 — <strong>${week.title}</strong> · Day ${p.dayNumber} of 7 (${daySpec.element})`;
      mottoLine = `“${week.motto}”`;
    }

    if (p.marker) {
      badges.push(`<span class="pill pill-gold">✦ ${p.marker}</span>`);
    }

    hero.style.setProperty("--hero-accent", accent);
    document.getElementById("hero-icon").src = iconSrc;
    document.getElementById("hero-icon").alt = p.dayName;
    document.getElementById("hero-badges").innerHTML = badges.join("");
    document.getElementById("hero-day").textContent = p.dayName;
    document.getElementById("hero-meta").innerHTML = metaLine;
    document.getElementById("hero-motto").textContent = mottoLine;
    document.getElementById("hero-western").innerHTML = `
      <span>Western Calendar: <strong>${formatLongGregorian(p.gregorian)}</strong> (${p.gregorian})</span>
      <span>· Day ${p.dayOfYear} of ${p.isLeapYear ? 366 : 365}</span>
    `;
    document.getElementById("hero-balance-slot").innerHTML = balanceHtml;
    document.getElementById("date-picker").value = p.gregorian;
  }

  function renderYearToolbar(sched) {
    const hData = getHemiData(state.hemisphere);
    document.getElementById("year-heading").innerHTML =
      `Perpetual Year ${sched.year} ${sched.isLeapYear ? '<span class="pill pill-leap" style="vertical-align:middle;margin-left:6px;">★ Leap Year · 2 Festive Days</span>' : '<span class="pill" style="vertical-align:middle;margin-left:6px;">Common Year · 1 Festive Day</span>'}`;
    document.getElementById("year-span").textContent =
      `${formatLongGregorian(sched.startDate)}  —  ${formatLongGregorian(sched.endDate)} · ${hData.displayName}`;

    const pills = hData.seasons.map(
      (s) => `<a class="season-pill" href="#season-${s.id}" style="color:${s.palette.primary};background:${s.palette.softBg};">${s.name}</a>`
    );
    if (sched.leapFestiveDay) {
      pills.push('<a class="season-pill" href="#festive-leap" style="background:#461c5c;color:#fce2a6;border-color:#c69638;">✵ Leap Day (Mar 21)</a>');
    }
    pills.push('<a class="season-pill" href="#festive-year" style="background:#261b3a;color:#f8dfa2;border-color:#c69638;">❂ Day of Time (Sep 20)</a>');
    document.getElementById("season-pills").innerHTML = pills.join("");
  }

  function renderFestiveBannerHtml(entry, idAttr) {
    const hData = getHemiData(state.hemisphere);
    const f = hData.festiveDays[entry.festiveKind];
    const isLeap = entry.festiveKind === "leap_day";
    const isSelected = entry.gregorian === state.selectedIso;
    const isToday = entry.gregorian === todayIso;
    return `
      <section id="${idAttr}" class="festive-banner ${isLeap ? "leap-banner" : ""} ${isSelected ? "is-selected" : ""}"
               data-select-iso="${entry.gregorian}" role="button" tabindex="0">
        <div class="festive-left">
          <img class="festive-icon" src="${f.iconSvg}" alt="${f.name}" />
          <div>
            <span class="pill ${isLeap ? "pill-leap" : "pill-festive"}" style="margin-bottom:6px;">
              ${f.symbol} ${f.subtitle}${isToday ? " · TODAY" : ""}
            </span>
            <h3>${f.name}</h3>
            <p>${f.motto}</p>
          </div>
        </div>
        <div class="festive-date-box">
          <strong>${formatLongGregorian(entry.gregorian)}</strong>
          <span>Day ${entry.dayOfYear} of Year ${entry.year} · Outside 7-day week</span>
        </div>
      </section>
    `;
  }

  function renderCalendarView() {
    const hemi = state.hemisphere;
    const seasonMap = getSeasonMap(hemi);
    const weekMap = getWeekMap(hemi);
    const sched = getYearSchedule(state.activeYear, hemi);
    renderYearToolbar(sched);

    const dayHeaders = DATA.daysOfWeek
      .map(
        (d) => `
        <th>
          <span class="day-header-symbol">${d.symbol}</span>
          ${d.shortName}
        </th>`
      )
      .join("");

    const chunks = [];
    sched.seasons.forEach((seasonSched, quarterIdx) => {
      const s = seasonMap[seasonSched.seasonId];
      const rows = seasonSched.weeks
        .map((wk) => {
          const wSpec = weekMap[wk.weekOfYear];
          const firstIso = wk.days[0].gregorian;
          const lastIso = wk.days[wk.days.length - 1].gregorian;
          const dayCells = wk.days
            .map((d) => {
              const dt = parseIso(d.gregorian);
              const wdShort = WEEKDAYS_SHORT[dt.getUTCDay()];
              const isToday = d.gregorian === todayIso;
              const isSelected = d.gregorian === state.selectedIso;
              const showMonth = dt.getUTCDate() === 1 || d.dayNumber === 1;
              const dateText = showMonth
                ? `${MONTHS_SHORT[dt.getUTCMonth()]} ${dt.getUTCDate()}`
                : String(dt.getUTCDate());
              const daySpec = DAY_MAP[d.dayNumber];
              const markerTag = d.marker
                ? `<span class="day-marker">✦ ${d.marker.split(" · ")[0]}</span>`
                : "";
              const focusTag = wSpec.isBalanceWeek
                ? `<span class="day-focus">${daySpec.balanceFocus}</span>`
                : "";
              const todayTag = isToday ? '<span class="today-dot">TODAY</span>' : "";

              return `
                <td class="day-cell">
                  <button type="button" class="day-btn ${isToday ? "is-today" : ""} ${isSelected ? "is-selected" : ""}"
                          data-select-iso="${d.gregorian}"
                          title="${d.dayName} · ${formatLongGregorian(d.gregorian)}">
                    ${todayTag}
                    <span class="day-greg">${dateText}</span>
                    <span class="day-wd">${wdShort}</span>
                    ${markerTag}
                    ${focusTag}
                  </button>
                </td>
              `;
            })
            .join("");

          return `
            <tr class="${wSpec.isBalanceWeek ? "balance-row" : ""}">
              <td class="week-cell">
                <button type="button" class="week-cell-btn" data-open-week="${wSpec.weekOfYear}">
                  <img class="week-thumb" src="${wSpec.iconSvg}" alt="${wSpec.title}" loading="lazy" />
                  <div>
                    <span class="week-label-main">${wSpec.title}</span>
                    <span class="week-label-sub">W${String(wSpec.weekOfYear).padStart(2, "0")} · ${s.name} W${wSpec.weekOfSeason} · ${formatShortGregorian(firstIso)}–${formatShortGregorian(lastIso)}</span>
                    ${wSpec.isBalanceWeek ? '<span class="balance-tag">★ Balance &amp; Rest</span>' : ""}
                  </div>
                </button>
              </td>
              ${dayCells}
            </tr>
          `;
        })
        .join("");

      chunks.push(`
        <article id="season-${s.id}" class="season-card"
                 style="--season-primary:${s.palette.primary};--season-soft:${s.palette.softBg};">
          <div class="season-header">
            <div class="season-title-group">
              <h2>${s.name} · Weeks ${s.weekStart}–${s.weekEnd}</h2>
              <p>${s.hemisphereLabel} · ${s.astronomicalArc} · ${s.tagline}</p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button type="button" class="btn" data-open-poster="${s.id}">View ${s.name} Poster</button>
            </div>
          </div>
          <div class="season-table-wrap">
            <table class="cal-table">
              <thead>
                <tr>
                  <th class="week-col">Week &amp; Icon</th>
                  ${dayHeaders}
                </tr>
              </thead>
              <tbody>${rows}</tbody>
            </table>
          </div>
        </article>
      `);

      // Leap Festive Day always sits between Quarter II (index 1) and Quarter III (index 2)
      if (quarterIdx === 1 && sched.leapFestiveDay) {
        chunks.push(renderFestiveBannerHtml(sched.leapFestiveDay, "festive-leap"));
      }
    });

    chunks.push(renderFestiveBannerHtml(sched.yearFestiveDay, "festive-year"));
    document.getElementById("calendar-container").innerHTML = chunks.join("");
  }

  function renderPostersView() {
    const hData = getHemiData(state.hemisphere);
    const html = hData.seasons
      .map(
        (s) => `
        <article class="poster-card">
          <button type="button" class="poster-img-btn" data-open-poster="${s.id}" aria-label="Zoom ${s.name} Poster">
            <img src="${s.posterSvg}" alt="${s.hemisphereLabel} Composite Poster" loading="lazy" />
          </button>
          <div class="poster-body">
            <span class="pill" style="align-self:flex-start;background:${s.palette.softBg};color:${s.palette.primary};border-color:${s.palette.gold};">${s.hemisphereLabel}</span>
            <h3>${s.name} · Weeks ${s.weekStart}–${s.weekEnd}</h3>
            <p>${s.gregorianSpan} · ${s.tagline}</p>
            <div class="poster-actions">
              <button type="button" class="btn btn-primary" data-open-poster="${s.id}">Inspect Full Poster</button>
              <a class="btn" href="${s.posterSvg}" download="${state.hemisphere}_${s.id}.svg">Download SVG</a>
              ${s.posterPng ? `<a class="btn" href="${s.posterPng}" download="${state.hemisphere}_${s.id}.png">Download PNG</a>` : ""}
            </div>
          </div>
        </article>
      `
      )
      .join("");
    document.getElementById("posters-grid").innerHTML = html;
  }

  function renderAtlasView() {
    const hemi = state.hemisphere;
    const hData = getHemiData(hemi);
    const seasonMap = getSeasonMap(hemi);
    const sched = getYearSchedule(state.activeYear, hemi);
    const weekDates = new Map();
    sched.seasons.forEach((ss) => {
      ss.weeks.forEach((wk) => {
        weekDates.set(
          wk.weekOfYear,
          `${formatShortGregorian(wk.days[0].gregorian)} – ${formatShortGregorian(wk.days[6].gregorian)}`
        );
      });
    });

    const query = state.atlasQuery.trim().toLowerCase();
    const cards = [];

    if (state.atlasFilter === "all" || state.atlasFilter === "festive") {
      [hData.festiveDays.year_day, hData.festiveDays.leap_day].forEach((f) => {
        const hay = `${f.name} ${f.subtitle} ${f.motto}`.toLowerCase();
        if (query && !hay.includes(query)) return;
        const dateNote =
          f.kind === "year_day"
            ? formatShortGregorian(sched.yearFestiveDay.gregorian)
            : sched.leapFestiveDay
              ? formatShortGregorian(sched.leapFestiveDay.gregorian)
              : "Mar 21 (Leap Years)";
        cards.push(`
          <div class="atlas-card is-balance" data-open-festive="${f.kind}" role="button" tabindex="0">
            <img src="${f.iconSvg}" alt="${f.name}" loading="lazy" />
            <h4>${f.name}</h4>
            <div class="atlas-sub">${f.subtitle}</div>
            <div class="atlas-dates">${dateNote}</div>
          </div>
        `);
      });
    }

    hData.weeks.forEach((w) => {
      if (state.atlasFilter === "festive") return;
      if (state.atlasFilter === "balance" && !w.isBalanceWeek) return;
      if (
        ["spring", "summer", "autumn", "winter"].includes(state.atlasFilter) &&
        w.seasonId !== state.atlasFilter
      ) {
        return;
      }
      const s = seasonMap[w.seasonId];
      const hay = `week ${w.weekOfYear} ${w.title} ${w.motto} ${s.name}`.toLowerCase();
      if (query && !hay.includes(query)) return;

      cards.push(`
        <div class="atlas-card ${w.isBalanceWeek ? "is-balance" : ""}" data-open-week="${w.weekOfYear}" role="button" tabindex="0">
          <img src="${w.iconSvg}" alt="${w.title}" loading="lazy" />
          <h4>${w.title}</h4>
          <div class="atlas-sub">W${String(w.weekOfYear).padStart(2, "0")} · ${s.name} Week ${w.weekOfSeason}${w.isBalanceWeek ? " ★" : ""}</div>
          <div class="atlas-dates">${weekDates.get(w.weekOfYear)}</div>
        </div>
      `);
    });

    document.getElementById("atlas-grid").innerHTML =
      cards.join("") || '<p style="color:var(--ink-muted);">No matching icons found.</p>';
  }

  function renderGuideView() {
    const hemi = state.hemisphere;
    const hData = getHemiData(hemi);
    const activeSeasonsList = hData.seasons
      .map(
        (s) =>
          `<li><strong>${s.name} (Weeks ${s.weekStart}–${s.weekEnd}):</strong> ${s.gregorianSpan} · <em>${s.astronomicalArc}</em></li>`
      )
      .join("");

    document.getElementById("guide-active-title").textContent =
      `Seasonal Alignment · ${hData.displayName}`;
    document.getElementById("guide-active-seasons").innerHTML = `
      ${activeSeasonsList}
      <li><strong>Leap Festive Day (Mar 21, leap years):</strong> ${hData.festiveDays.leap_day.subtitle}</li>
      <li><strong>Year Festive Day (Sep 20, every year):</strong> ${hData.festiveDays.year_day.subtitle}</li>
    `;

    const balanceRows = DATA.daysOfWeek
      .map(
        (d) => `
        <tr>
          <td><strong>${d.symbol} ${d.name}</strong></td>
          <td>${d.element}</td>
          <td><strong>${d.balanceFocus}</strong></td>
          <td>${d.balancePrompt}</td>
        </tr>
      `
      )
      .join("");
    document.getElementById("guide-balance-body").innerHTML = balanceRows;
  }

  function openModal(html, isPoster = false) {
    const box = document.getElementById("modal-box");
    box.className = isPoster ? "modal-box poster-modal" : "modal-box";
    document.getElementById("modal-content").innerHTML = html;
    document.getElementById("modal-backdrop").classList.add("open");
  }

  function closeModal() {
    document.getElementById("modal-backdrop").classList.remove("open");
  }

  function openWeekModal(weekNum) {
    const hemi = state.hemisphere;
    const seasonMap = getSeasonMap(hemi);
    const weekMap = getWeekMap(hemi);
    const w = weekMap[weekNum];
    const s = seasonMap[w.seasonId];
    const sched = getYearSchedule(state.activeYear, hemi);
    const seasonSched = sched.seasons.find((item) => item.seasonId === w.seasonId);
    const weekSched = seasonSched.weeks.find((item) => item.weekOfYear === weekNum);

    const daysList = weekSched.days
      .map((d) => {
        const daySpec = DAY_MAP[d.dayNumber];
        return `
          <li>
            <span><strong>${daySpec.symbol} ${d.dayName}</strong>${w.isBalanceWeek ? ` · <em>${daySpec.balanceFocus}</em>` : ""}</span>
            <span>${formatLongGregorian(d.gregorian)}</span>
          </li>
        `;
      })
      .join("");

    openModal(`
      <div class="modal-week-layout">
        <div style="text-align:center;">
          <img src="${w.iconSvg}" alt="${w.title}" style="width:190px;height:190px;" />
          <div style="display:flex;gap:8px;justify-content:center;margin-top:10px;flex-wrap:wrap;">
            <a class="btn" href="${w.iconSvg}" download="${hemi}_${w.iconStem}.svg">SVG</a>
            ${w.iconPng ? `<a class="btn" href="${w.iconPng}" download="${hemi}_${w.iconStem}.png">PNG</a>` : ""}
          </div>
        </div>
        <div>
          <span class="pill" style="background:${s.palette.softBg};color:${s.palette.primary};border-color:${s.palette.gold};">
            ${s.hemisphereLabel} · Week ${w.weekOfSeason} of 13 · Week ${w.weekOfYear} of 52
          </span>
          ${w.isBalanceWeek ? '<span class="pill pill-gold" style="margin-left:6px;">★ Balance &amp; Rest</span>' : ""}
          <h2 style="font-family:var(--serif);margin:10px 0 4px;">${w.title}</h2>
          <p style="font-family:var(--serif);font-style:italic;color:var(--ink-muted);margin:0;">“${w.motto}”</p>
          <p style="font-size:0.84rem;color:var(--ink-muted);margin:10px 0 0;">Synchronized Western dates for Perpetual Year ${sched.year}:</p>
          <ul class="modal-week-days">${daysList}</ul>
        </div>
      </div>
    `);
  }

  function openFestiveModal(kind) {
    const hemi = state.hemisphere;
    const f = getHemiData(hemi).festiveDays[kind];
    openModal(`
      <div class="modal-week-layout">
        <div style="text-align:center;">
          <img src="${f.iconSvg}" alt="${f.name}" style="width:190px;height:190px;" />
          <div style="display:flex;gap:8px;justify-content:center;margin-top:10px;flex-wrap:wrap;">
            <a class="btn" href="${f.iconSvg}" download="${hemi}_${f.iconStem}.svg">SVG</a>
            ${f.iconPng ? `<a class="btn" href="${f.iconPng}" download="${hemi}_${f.iconStem}.png">PNG</a>` : ""}
          </div>
        </div>
        <div>
          <span class="pill ${kind === "leap_day" ? "pill-leap" : "pill-festive"}">${f.symbol} ${f.subtitle}</span>
          <h2 style="font-family:var(--serif);margin:10px 0 6px;">${f.name}</h2>
          <p style="font-family:var(--serif);font-style:italic;color:var(--ink-muted);margin:0 0 12px;">“${f.motto}”</p>
          <p style="font-size:0.92rem;color:var(--ink);"><strong>Placement:</strong> ${f.positionDescription}</p>
          <p style="font-size:0.9rem;color:var(--ink-muted);">Festive Days stand outside the 7-day perpetual week so that both hemispheres stay synchronized worldwide while locking all four seasons to fixed solar dates.</p>
        </div>
      </div>
    `);
  }

  function openPosterModal(seasonId) {
    const hemi = state.hemisphere;
    const s = getSeasonMap(hemi)[seasonId];
    openModal(
      `
      <h2 style="font-family:var(--serif);margin:0 0 6px;color:${s.palette.primary};">${s.name} · Composite Season Wheel</h2>
      <p style="margin:0 0 14px;color:var(--ink-muted);font-size:0.9rem;">${s.hemisphereLabel} · ${s.gregorianSpan} · ${s.astronomicalArc}</p>
      <img src="${s.posterSvg}" alt="${s.hemisphereLabel} Poster" style="width:100%;max-width:760px;height:auto;border-radius:12px;border:1px solid var(--border);" />
      <div style="display:flex;gap:10px;justify-content:center;margin-top:14px;flex-wrap:wrap;">
        <a class="btn btn-primary" href="${s.posterSvg}" download="${hemi}_${s.id}.svg">Download Vector SVG</a>
        ${s.posterPng ? `<a class="btn" href="${s.posterPng}" download="${hemi}_${s.id}.png">Download High-Res PNG</a>` : ""}
      </div>
      `,
      true
    );
  }

  function renderAll() {
    renderHeaderHemisphere();
    renderHero();
    renderCalendarView();
    renderPostersView();
    renderAtlasView();
    renderGuideView();
  }

  function setHemisphere(hemi) {
    if (hemi !== "south" && hemi !== "north") return;
    if (state.hemisphere === hemi) return;
    state.hemisphere = hemi;
    try {
      window.localStorage.setItem(STORAGE_KEY, hemi);
    } catch (_err) {
      // Ignore storage errors
    }
    try {
      const url = new URL(window.location.href);
      url.searchParams.set("hemisphere", hemi);
      window.history.replaceState({}, "", url.toString());
    } catch (_err) {
      // Ignore history API errors on file:// origins
    }
    renderAll();
  }

  function selectIsoDate(iso) {
    if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(iso)) return;
    state.selectedIso = iso;
    const p = gregorianToPerpetual(iso, state.hemisphere);
    state.activeYear = p.year;
    renderHero();
    renderCalendarView();
    renderAtlasView();
  }

  function setTab(tabName) {
    state.activeTab = tabName;
    document.querySelectorAll(".tab-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.tab === tabName);
    });
    document.querySelectorAll(".view-panel").forEach((panel) => {
      panel.classList.toggle("active", panel.id === `view-${tabName}`);
    });
  }

  // Event Wiring
  document.addEventListener("click", (evt) => {
    const hemiBtn = evt.target.closest("[data-hemisphere]");
    if (hemiBtn) {
      setHemisphere(hemiBtn.dataset.hemisphere);
      return;
    }

    const tabBtn = evt.target.closest(".tab-btn");
    if (tabBtn) {
      setTab(tabBtn.dataset.tab);
      return;
    }

    const selectEl = evt.target.closest("[data-select-iso]");
    if (selectEl) {
      selectIsoDate(selectEl.dataset.selectIso);
      return;
    }

    const weekEl = evt.target.closest("[data-open-week]");
    if (weekEl) {
      openWeekModal(Number(weekEl.dataset.openWeek));
      return;
    }

    const festiveEl = evt.target.closest("[data-open-festive]");
    if (festiveEl) {
      openFestiveModal(festiveEl.dataset.openFestive);
      return;
    }

    const posterEl = evt.target.closest("[data-open-poster]");
    if (posterEl) {
      openPosterModal(posterEl.dataset.openPoster);
      return;
    }

    const filterBtn = evt.target.closest("[data-atlas-filter]");
    if (filterBtn) {
      state.atlasFilter = filterBtn.dataset.atlasFilter;
      document.querySelectorAll("[data-atlas-filter]").forEach((btn) => {
        btn.classList.toggle("btn-primary", btn.dataset.atlasFilter === state.atlasFilter);
      });
      renderAtlasView();
      return;
    }

    if (evt.target.id === "modal-backdrop" || evt.target.closest("#modal-close")) {
      closeModal();
    }
  });

  document.addEventListener("keydown", (evt) => {
    if (evt.key === "Escape") closeModal();
  });

  document.getElementById("date-picker").addEventListener("change", (evt) => {
    if (evt.target.value) selectIsoDate(evt.target.value);
  });

  document.getElementById("btn-today").addEventListener("click", () => {
    selectIsoDate(todayIso);
  });

  document.getElementById("btn-prev-year").addEventListener("click", () => {
    state.activeYear -= 1;
    renderCalendarView();
    renderAtlasView();
  });

  document.getElementById("btn-next-year").addEventListener("click", () => {
    state.activeYear += 1;
    renderCalendarView();
    renderAtlasView();
  });

  document.getElementById("atlas-search").addEventListener("input", (evt) => {
    state.atlasQuery = evt.target.value;
    renderAtlasView();
  });

  // Initial render
  renderAll();
})();
"""


def _render_html(payload: dict[str, Any]) -> str:
    title = escape(str(payload["siteTitle"]))
    default_hemi = str(payload["defaultHemisphere"])
    default_hemi_name = escape(
        HEMISPHERE_DISPLAY_NAMES["north" if default_hemi == "north" else "south"]
    )
    embedded_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand">
        <img id="brand-mark" class="brand-mark" src="assets/{default_hemi}/icons/week_01.svg" alt="Perpetual Calendar Crest" />
        <div>
          <h1 class="brand-title">Perpetual Calendar</h1>
          <p id="brand-sub" class="brand-sub">{default_hemi_name} · 52 Weeks + Festive Days</p>
        </div>
      </div>
      <div class="topbar-right">
        <div class="hemi-switch" role="group" aria-label="Hemisphere selector">
          <button type="button" class="hemi-btn {"active" if default_hemi == "south" else ""}" data-hemisphere="south" aria-pressed="{"true" if default_hemi == "south" else "false"}">South</button>
          <button type="button" class="hemi-btn {"active" if default_hemi == "north" else ""}" data-hemisphere="north" aria-pressed="{"true" if default_hemi == "north" else "false"}">North</button>
        </div>
        <nav class="nav-tabs" aria-label="Primary Views">
          <button type="button" class="tab-btn active" data-tab="calendar">Synced Calendar</button>
          <button type="button" class="tab-btn" data-tab="posters">Season Posters (4)</button>
          <button type="button" class="tab-btn" data-tab="atlas">52-Week Icon Atlas</button>
          <button type="button" class="tab-btn" data-tab="guide">Almanac Guide</button>
        </nav>
      </div>
    </div>
  </header>

  <main class="shell">
    <!-- Live Synced Hero / Date Inspector -->
    <section id="hero-panel" class="hero" aria-label="Selected Date Inspector">
      <div class="hero-icon-wrap">
        <img id="hero-icon" class="hero-icon" src="assets/{default_hemi}/icons/week_01.svg" alt="Week Icon" />
      </div>
      <div>
        <div id="hero-badges" class="hero-badge-row"></div>
        <h2 id="hero-day" class="hero-day">Day of Light</h2>
        <p id="hero-meta" class="hero-meta"></p>
        <p id="hero-motto" class="hero-motto"></p>
        <div id="hero-western" class="hero-western"></div>
        <div id="hero-balance-slot"></div>
      </div>
      <div class="hero-controls">
        <div>
          <label class="control-label" for="date-picker">Inspect Any Western Date</label>
          <div class="date-row">
            <input id="date-picker" class="date-input" type="date" />
            <button id="btn-today" type="button" class="btn btn-primary">Today</button>
          </div>
        </div>
        <div>
          <span class="control-label">Milestone Dates</span>
          <div class="quick-jumps">
            <button type="button" class="btn" data-select-iso="2026-09-21">Epoch · Sep 21, 2026</button>
            <button type="button" class="btn" data-select-iso="2026-12-21">Solstice · Dec 21, 2026</button>
            <button type="button" class="btn" data-select-iso="2027-09-20">Day of Time · Sep 20, 2027</button>
            <button type="button" class="btn" data-select-iso="2028-03-21">Leap Day · Mar 21, 2028</button>
          </div>
        </div>
      </div>
    </section>

    <!-- Year Navigation Toolbar -->
    <section class="year-toolbar" aria-label="Year Navigation">
      <div class="year-nav">
        <button id="btn-prev-year" type="button" class="btn" aria-label="Previous Perpetual Year">← Prev</button>
        <div>
          <h2 id="year-heading" class="year-heading">Perpetual Year 1</h2>
          <div id="year-span" class="year-span"></div>
        </div>
        <button id="btn-next-year" type="button" class="btn" aria-label="Next Perpetual Year">Next →</button>
      </div>
      <div id="season-pills" class="season-pills"></div>
    </section>

    <!-- View 1: Synchronized Calendar -->
    <section id="view-calendar" class="view-panel active">
      <div id="calendar-container"></div>
    </section>

    <!-- View 2: 4 Season Composite Posters -->
    <section id="view-posters" class="view-panel">
      <div id="posters-grid" class="posters-grid"></div>
    </section>

    <!-- View 3: 52-Week Icon Atlas -->
    <section id="view-atlas" class="view-panel">
      <div class="atlas-controls">
        <div class="filter-pills">
          <button type="button" class="btn btn-primary" data-atlas-filter="all">All (54)</button>
          <button type="button" class="btn" data-atlas-filter="spring">Spring (13)</button>
          <button type="button" class="btn" data-atlas-filter="summer">Summer (13)</button>
          <button type="button" class="btn" data-atlas-filter="autumn">Autumn (13)</button>
          <button type="button" class="btn" data-atlas-filter="winter">Winter (13)</button>
          <button type="button" class="btn" data-atlas-filter="balance">Balance Weeks (4)</button>
          <button type="button" class="btn" data-atlas-filter="festive">Festive Days (2)</button>
        </div>
        <input id="atlas-search" class="search-input" type="search" placeholder="Search weeks, motifs, or mottos…" />
      </div>
      <div id="atlas-grid" class="atlas-grid"></div>
    </section>

    <!-- View 4: Almanac Guide -->
    <section id="view-guide" class="view-panel">
      <div class="guide-grid">
        <article class="guide-card">
          <h3>Globally Synchronized Year</h3>
          <p>Both hemispheres share the <strong>exact same Perpetual Year, week numbers (1–52), 7-day cycle, and Festive Days</strong> on every date on Earth—while flipping the seasonal experience, motifs, and equinox/solstice labels by six months.</p>
          <ul>
            <li><strong>Global Epoch (Year 1, Day 1):</strong> Monday, September 21, 2026 — <em>Day of Light, Week 1 of 52</em> (Southern Spring / Northern Autumn).</li>
            <li><strong>Common Years (365 days):</strong> 52 weeks + <strong>Day of Time</strong> on September 20.</li>
            <li><strong>Leap Years (366 days):</strong> 52 weeks + <strong>Day of the Great Turning</strong> on March 21 (Mid-Year Equinox) + <strong>Day of Time</strong> on September 20.</li>
          </ul>
        </article>
        <article class="guide-card">
          <h3 id="guide-active-title">Seasonal Alignment</h3>
          <p>Placing the Leap Festive Day on March 21 absorbs February 29 cleanly so every quarter remains locked to fixed Western dates forever:</p>
          <ul id="guide-active-seasons"></ul>
        </article>
      </div>
      <article class="guide-card" style="margin-top:20px;">
        <h3>South vs. North Hemisphere Comparison</h3>
        <table class="guide-table">
          <thead>
            <tr>
              <th>Perpetual Quarter</th>
              <th>Western Dates</th>
              <th>Southern Hemisphere</th>
              <th>Northern Hemisphere</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Weeks 1–13</strong></td>
              <td>Sep 21 – Dec 20</td>
              <td>Spring (Spring Equinox → Summer Solstice)</td>
              <td>Autumn (Autumn Equinox → Winter Solstice)</td>
            </tr>
            <tr>
              <td><strong>Weeks 14–26</strong></td>
              <td>Dec 21 – Mar 21*</td>
              <td>Summer (Summer Solstice → Autumn Equinox)</td>
              <td>Winter (Winter Solstice → Spring Equinox)</td>
            </tr>
            <tr>
              <td><strong>Leap Festive Day</strong></td>
              <td>Mar 21 (Leap Years)</td>
              <td>Day of the Great Turning · Autumn Equinox</td>
              <td>Day of the Great Turning · Spring Equinox</td>
            </tr>
            <tr>
              <td><strong>Weeks 27–39</strong></td>
              <td>Mar 22 – Jun 20</td>
              <td>Autumn (Autumn Equinox → Winter Solstice)</td>
              <td>Spring (Spring Equinox → Summer Solstice)</td>
            </tr>
            <tr>
              <td><strong>Weeks 40–52</strong></td>
              <td>Jun 21 – Sep 19</td>
              <td>Winter (Winter Solstice → Spring Equinox)</td>
              <td>Summer (Summer Solstice → Autumn Equinox)</td>
            </tr>
            <tr>
              <td><strong>Year Festive Day</strong></td>
              <td>Sep 20 (Every Year)</td>
              <td>Day of Time · Eve of Spring</td>
              <td>Day of Time · Eve of Autumn</td>
            </tr>
          </tbody>
        </table>
      </article>
      <article class="guide-card" style="margin-top:20px;">
        <h3>The 12+1 Rhythm &amp; Week 13 Wheel of Balance</h3>
        <p>Within each 13-week season, Weeks 1–12 are dedicated to <strong>Action</strong> and Week 13 is reserved for <strong>Balance &amp; Rest</strong>—observing the season's fruits, adjusting habits, and preparing for the next turning.</p>
        <table class="guide-table">
          <thead>
            <tr>
              <th>Perpetual Day</th>
              <th>Element</th>
              <th>Balance Focus</th>
              <th>Week 13 Reflection</th>
            </tr>
          </thead>
          <tbody id="guide-balance-body"></tbody>
        </table>
      </article>
    </section>

    <footer class="footer">
      <span id="footer-hemi-note">Perpetual Calendar · {default_hemi_name} · Global Epoch: Monday, September 21, 2026</span>
      <span>Dual-Hemisphere Icons (South &amp; North) · 2 Festive Emblems · 8 Seasonal 12+1 Composite Wheels</span>
    </footer>
  </main>

  <!-- Modal / Lightbox -->
  <div id="modal-backdrop" class="modal-backdrop" role="dialog" aria-modal="true">
    <div id="modal-box" class="modal-box">
      <button id="modal-close" type="button" class="modal-close" aria-label="Close">✕</button>
      <div id="modal-content"></div>
    </div>
  </div>

  <script id="almanac-bootstrap" type="application/json">{embedded_json}</script>
  <script src="app.js"></script>
</body>
</html>
"""


def build_static_site(
    output_dir: Path,
    *,
    assets_dir: Path,
    site_title: str = "Perpetual Calendar · Solar Almanac",
    default_hemisphere: Hemisphere = DEFAULT_HEMISPHERE,
    default_year: int = 1,
    start_year: int = 1,
    end_year: int = 6,
    export_png: bool = True,
    icon_png_size: int = 512,
    season_png_size: int = 1600,
) -> BuiltSite:
    """Generate the self-contained dual-hemisphere static website synced with the Western calendar."""
    default_hemi = validate_hemisphere(default_hemisphere)
    resolved_output = output_dir.expanduser().resolve()
    resolved_assets = assets_dir.expanduser().resolve()

    if start_year > end_year:
        raise ValueError(
            f"start_year ({start_year}) must be less than or equal to end_year ({end_year})."
        )

    # Ensure visual assets exist for BOTH hemispheres so the live South/North toggle works offline
    for hemi in HEMISPHERES:
        hemi_root = hemisphere_assets_root(resolved_assets, hemi)
        if (
            not (hemi_root / "icons" / "week_01.svg").exists()
            or not (hemi_root / "seasons" / "spring.svg").exists()
        ):
            logger.info(
                "Assets for hemisphere=%s missing in %s; generating now.",
                hemi,
                hemi_root,
            )
            generate_all_assets(
                resolved_assets,
                hemisphere=hemi,
                export_png=export_png,
                icon_png_size=icon_png_size,
                season_png_size=season_png_size,
            )

    has_png = all(
        (
            hemisphere_assets_root(resolved_assets, hemi) / "icons" / "week_01.png"
        ).exists()
        and (
            hemisphere_assets_root(resolved_assets, hemi) / "seasons" / "spring.png"
        ).exists()
        for hemi in HEMISPHERES
    )

    resolved_output.mkdir(parents=True, exist_ok=True)
    site_assets_dir = resolved_output / "assets"
    if site_assets_dir.exists():
        shutil.rmtree(site_assets_dir)
    for hemi in HEMISPHERES:
        shutil.copytree(
            hemisphere_assets_root(resolved_assets, hemi),
            site_assets_dir / hemi,
        )

    payload = _build_catalog_payload(
        site_title=site_title,
        default_hemisphere=default_hemi,
        default_year=default_year,
        start_year=start_year,
        end_year=end_year,
        has_png=has_png,
    )

    data_dir = resolved_output / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    data_json = data_dir / "calendar_data.json"
    data_json.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    styles_css = resolved_output / "styles.css"
    styles_css.write_text(_render_css(), encoding="utf-8")

    app_js = resolved_output / "app.js"
    app_js.write_text(_render_js(), encoding="utf-8")

    index_html = resolved_output / "index.html"
    index_html.write_text(_render_html(payload), encoding="utf-8")

    logger.info(
        "Built dual-hemisphere static website in %s (default=%s, years %d..%d, png=%s)",
        resolved_output,
        default_hemi,
        start_year,
        end_year,
        has_png,
    )
    return BuiltSite(
        output_dir=resolved_output,
        default_hemisphere=default_hemi,
        index_html=index_html,
        styles_css=styles_css,
        app_js=app_js,
        data_json=data_json,
        assets_dir=site_assets_dir,
    )
