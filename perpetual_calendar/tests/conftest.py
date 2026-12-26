"""Shared pytest fixtures for perpetual_calendar tests."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def tmp_assets_dir(tmp_path: Path) -> Path:
    """Provide an isolated temporary directory for asset generation tests."""
    return tmp_path / "assets"


@pytest.fixture
def tmp_site_dir(tmp_path: Path) -> Path:
    """Provide an isolated temporary directory for static site build tests."""
    return tmp_path / "site"
