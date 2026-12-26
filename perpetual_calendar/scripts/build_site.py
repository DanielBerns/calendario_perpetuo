#!/usr/bin/env python3
"""Convenience script: build the synchronized Perpetual Calendar static website."""

from __future__ import annotations

from perpetual_calendar.cli import main_site

if __name__ == "__main__":
    raise SystemExit(main_site())
