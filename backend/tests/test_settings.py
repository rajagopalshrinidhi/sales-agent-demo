"""Tests for settings module."""
import os
from unittest.mock import patch

import pytest

from backend.settings import Settings, get_settings


def test_get_settings_returns_settings():
    with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "k", "SUPABASE_PROJECT_ID": "p", "SUPABASE_API_KEY": "s"}):
        get_settings.cache_clear()
        settings = get_settings()
        assert isinstance(settings, Settings)
        assert settings.anthropic_api_key == "k"
        assert settings.supabase_project_id == "p"


def test_supabase_url_property():
    with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "k", "SUPABASE_PROJECT_ID": "my-proj", "SUPABASE_API_KEY": "s"}):
        get_settings.cache_clear()
        settings = get_settings()
        assert settings.supabase_url == "https://my-proj.supabase.co"
