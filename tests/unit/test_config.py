"""Tests for configuration module."""

import os
import pytest
from pathlib import Path
from eyn_python.config import (
    GlobalSettings,
    DownloadSettings,
    ConvertVideoSettings,
    ConvertSettings,
    AISettings,
)


class TestGlobalSettings:
    """Test GlobalSettings configuration."""

    def test_default_output_path(self):
        """Test default output path is current directory + out."""
        settings = GlobalSettings()
        assert settings.default_output.name == "out"
        assert not settings.overwrite

    def test_custom_overwrite(self):
        """Test custom overwrite setting."""
        settings = GlobalSettings(overwrite=True)
        assert settings.overwrite is True


class TestDownloadSettings:
    """Test DownloadSettings configuration."""

    def test_default_format(self):
        """Test default video format."""
        settings = DownloadSettings()
        assert settings.format == "bv*+ba/b"
        assert settings.playlist is False
        assert settings.metadata is True
        assert settings.embed_thumbnail is True
        assert settings.concurrent_fragments == 8

    def test_custom_settings(self):
        """Test custom download settings."""
        settings = DownloadSettings(
            format="best",
            playlist=True,
            metadata=False,
            concurrent_fragments=16
        )
        assert settings.format == "best"
        assert settings.playlist is True
        assert settings.metadata is False
        assert settings.concurrent_fragments == 16


class TestConvertVideoSettings:
    """Test ConvertVideoSettings configuration."""

    def test_defaults(self):
        """Test default video conversion settings."""
        settings = ConvertVideoSettings()
        assert settings.crf == 23
        assert settings.preset == "medium"
        assert settings.tune is None
        assert settings.video_codec == "libx264"
        assert settings.audio_codec == "aac"
        assert settings.audio_bitrate == "192k"

    def test_custom_settings(self):
        """Test custom video conversion settings."""
        settings = ConvertVideoSettings(
            crf=18,
            preset="fast",
            tune="film",
            video_codec="libx265",
            audio_bitrate="256k"
        )
        assert settings.crf == 18
        assert settings.preset == "fast"
        assert settings.tune == "film"
        assert settings.video_codec == "libx265"
        assert settings.audio_bitrate == "256k"


class TestConvertSettings:
    """Test ConvertSettings configuration."""

    def test_required_to_parameter(self):
        """Test that 'to' parameter is required."""
        settings = ConvertSettings(to="mp4")
        assert settings.to == "mp4"
        assert settings.recursive is False
        assert settings.output_dir is None

    def test_with_output_dir(self):
        """Test settings with custom output directory."""
        output_path = Path("/tmp/output")
        settings = ConvertSettings(to="mp3", output_dir=output_path, recursive=True)
        assert settings.to == "mp3"
        assert settings.output_dir == output_path
        assert settings.recursive is True


class TestAISettings:
    """Test AISettings configuration with environment variables."""

    def test_default_settings_without_env(self):
        """Test default AI settings when no env vars are set."""
        # Clear any existing env vars
        os.environ.pop("EDEN_AI_API_KEY", None)

        settings = AISettings()
        assert settings.api_key == ""
        assert settings.default_provider == "picsart"
        assert settings.timeout == 30
        assert settings.max_retries == 3
        assert settings.save_results_locally is True

    def test_settings_from_environment(self, mock_ai_settings):
        """Test AI settings loaded from environment variables."""
        settings = AISettings()
        assert settings.api_key == "test_api_key_12345"
        assert settings.default_provider == "picsart"

    def test_validate_api_key_raises_on_empty(self):
        """Test that validate_api_key raises ValueError when key is empty."""
        os.environ.pop("EDEN_AI_API_KEY", None)
        settings = AISettings()

        with pytest.raises(ValueError, match="Eden AI API key is not configured"):
            settings.validate_api_key()

    def test_validate_api_key_succeeds_with_key(self, mock_ai_settings):
        """Test that validate_api_key succeeds when key is set."""
        settings = AISettings()
        # Should not raise
        settings.validate_api_key()

    def test_custom_timeout_from_env(self):
        """Test custom timeout from environment."""
        os.environ["EDEN_AI_API_KEY"] = "test_key"
        os.environ["EDEN_AI_TIMEOUT"] = "60"

        settings = AISettings()
        assert settings.timeout == 60

    def test_custom_max_retries_from_env(self):
        """Test custom max retries from environment."""
        os.environ["EDEN_AI_API_KEY"] = "test_key"
        os.environ["EDEN_AI_MAX_RETRIES"] = "5"

        settings = AISettings()
        assert settings.max_retries == 5
