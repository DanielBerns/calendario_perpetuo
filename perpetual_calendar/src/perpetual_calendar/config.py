"""Validated application configuration for Perpetual Calendar."""

from __future__ import annotations

import logging
from os import environ
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field

from perpetual_calendar.weeks_catalog import Hemisphere

logger = logging.getLogger(__name__)


class CalendarSettings(BaseModel):
    """Default calendar hemisphere configuration."""

    hemisphere: Hemisphere = Field(default="south")


class AssetsSettings(BaseModel):
    """Configuration for generated weekly icons and seasonal posters."""

    output_dir: Path = Field(default=Path("assets"))
    icon_png_size: int = Field(default=512, ge=64, le=2048)
    season_png_size: int = Field(default=1600, ge=400, le=4096)
    export_png: bool = Field(default=True)


class SiteSettings(BaseModel):
    """Configuration for the static synchronized website."""

    output_dir: Path = Field(default=Path("site"))
    title: str = Field(default="Perpetual Calendar · Solar Almanac")
    default_hemisphere: Hemisphere = Field(default="south")
    default_year: int = Field(default=1, ge=-1000, le=3000)
    precomputed_start_year: int = Field(default=1, ge=-1000, le=3000)
    precomputed_end_year: int = Field(default=6, ge=-1000, le=3000)


class LoggingSettings(BaseModel):
    """Logging configuration."""

    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"


class AppConfig(BaseModel):
    """Central validated configuration model."""

    calendar: CalendarSettings = Field(default_factory=CalendarSettings)
    assets: AssetsSettings = Field(default_factory=AssetsSettings)
    site: SiteSettings = Field(default_factory=SiteSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)


def resolve_config_path(
    config_path: Path | None = None,
    workdir: Path | None = None,
) -> Path | None:
    """Resolve an optional YAML config file path by standard precedence."""
    if config_path is not None:
        return config_path.expanduser().resolve()

    raw_workdir = workdir or (
        Path(environ["WORKING_DIRECTORY"]) if "WORKING_DIRECTORY" in environ else None
    )
    if raw_workdir is not None:
        candidate = raw_workdir.expanduser().resolve() / "config.yaml"
        if candidate.exists():
            return candidate

    if "CONFIG_FILE" in environ:
        return Path(environ["CONFIG_FILE"]).expanduser().resolve()

    local_default = Path("config/settings.yaml").resolve()
    if local_default.exists():
        return local_default

    home_default = Path("~/Info/perpetual_calendar/config.yaml").expanduser().resolve()
    if home_default.exists():
        return home_default

    return None


def load_config(
    config_path: Path | None = None,
    workdir: Path | None = None,
) -> AppConfig:
    """Load and validate application configuration, falling back to defaults."""
    resolved = resolve_config_path(config_path=config_path, workdir=workdir)
    if resolved is None:
        return AppConfig()

    if not resolved.exists():
        raise FileNotFoundError(f"Configuration file not found: {resolved}")

    with resolved.open("r", encoding="utf-8") as handle:
        raw_data = yaml.safe_load(handle) or {}

    logger.debug("Loaded configuration from %s", resolved)
    return AppConfig.model_validate(raw_data)
