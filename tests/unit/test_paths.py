"""Tests for path utilities."""

import os
import pytest
from pathlib import Path
from eyn_python.paths import ensure_dir, user_downloads_dir


class TestEnsureDir:
    """Test ensure_dir function."""

    def test_creates_directory(self, temp_dir: Path):
        """Test that ensure_dir creates a directory."""
        new_dir = temp_dir / "new_folder"
        assert not new_dir.exists()

        ensure_dir(new_dir)

        assert new_dir.exists()
        assert new_dir.is_dir()

    def test_idempotent(self, temp_dir: Path):
        """Test that ensure_dir can be called multiple times."""
        new_dir = temp_dir / "new_folder"

        ensure_dir(new_dir)
        ensure_dir(new_dir)  # Should not raise

        assert new_dir.exists()

    def test_creates_nested_directories(self, temp_dir: Path):
        """Test that ensure_dir creates nested directories."""
        nested_dir = temp_dir / "level1" / "level2" / "level3"
        assert not nested_dir.exists()

        ensure_dir(nested_dir)

        assert nested_dir.exists()
        assert nested_dir.is_dir()

    def test_with_string_path(self, temp_dir: Path):
        """Test that ensure_dir works with string paths."""
        new_dir = temp_dir / "string_path"
        ensure_dir(str(new_dir))

        assert new_dir.exists()


class TestUserDownloadsDir:
    """Test user_downloads_dir function."""

    def test_returns_path(self):
        """Test that user_downloads_dir returns a Path object."""
        downloads = user_downloads_dir()
        assert isinstance(downloads, Path)

    def test_path_exists_or_creatable(self):
        """Test that the downloads directory exists or is creatable."""
        downloads = user_downloads_dir()
        # Either exists or we can create it
        assert downloads.exists() or downloads.parent.exists()

    def test_is_absolute_path(self):
        """Test that user_downloads_dir returns an absolute path."""
        downloads = user_downloads_dir()
        assert downloads.is_absolute()
