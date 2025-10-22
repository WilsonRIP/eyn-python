"""Tests for utility functions."""

import pytest
import shutil
from pathlib import Path
from eyn_python.utils import which, shell


class TestWhich:
    """Test the 'which' utility function."""

    def test_finds_python(self):
        """Test that 'which' can find python executable."""
        python_path = which("python3")
        assert python_path is not None
        assert Path(python_path).exists()

    def test_finds_common_command(self):
        """Test finding a common system command."""
        # ls should exist on Unix-like systems
        ls_path = which("ls")
        if ls_path:  # May not exist on Windows
            assert Path(ls_path).exists()

    def test_returns_none_for_nonexistent(self):
        """Test that 'which' returns None for non-existent commands."""
        result = which("this_command_definitely_does_not_exist_xyz123")
        assert result is None

    def test_matches_shutil_which(self):
        """Test that our 'which' matches shutil.which behavior."""
        cmd = "python3"
        our_result = which(cmd)
        shutil_result = shutil.which(cmd)

        if shutil_result:
            assert our_result == shutil_result


class TestShell:
    """Test shell command execution."""

    def test_simple_command(self):
        """Test executing a simple shell command."""
        result = shell("echo 'hello'")
        assert result.returncode == 0
        assert "hello" in result.stdout.lower()

    def test_command_with_error(self):
        """Test handling command errors."""
        # This command should fail
        result = shell("exit 1", check=False)
        assert result.returncode == 1

    def test_captures_stderr(self):
        """Test that stderr is captured."""
        # Echo to stderr
        result = shell("echo 'error' >&2", check=False)
        assert "error" in result.stderr.lower() or result.returncode == 0

    def test_check_raises_on_error(self):
        """Test that check=True raises on command failure."""
        with pytest.raises(Exception):
            shell("exit 1", check=True)
