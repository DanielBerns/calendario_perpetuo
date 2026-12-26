#!/usr/bin/env python3
"""Convenience script: look up --today or YYYYMMDD in the Perpetual Calendar."""

from __future__ import annotations

from perpetual_calendar.cli import main_lookup

if __name__ == "__main__":
    raise SystemExit(main_lookup())
