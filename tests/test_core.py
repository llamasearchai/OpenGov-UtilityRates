"""Tests for OpenRates."""

import pytest

from opengovrates.core.config import Settings


def test_settings():
    """Test settings configuration."""
    settings = Settings()
    assert settings.app_name == "OpenRates"
    assert settings.version == "1.0.0"


def test_database_manager():
    """Test database manager."""
    from opengovrates.core.database import DatabaseManager
    dbm = DatabaseManager()
    assert dbm is not None

