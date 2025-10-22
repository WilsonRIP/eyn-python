"""Tests for system hash utilities."""

import hashlib
import pytest
from pathlib import Path
from eyn_python.system.hash import (
    hash_string_md5,
    hash_string_sha256,
    hash_file_md5,
    hash_file_sha256,
)


class TestStringHashing:
    """Test string hashing functions."""

    def test_md5_hash_string(self):
        """Test MD5 hashing of strings."""
        text = "Hello, World!"
        expected = hashlib.md5(text.encode()).hexdigest()
        result = hash_string_md5(text)
        assert result == expected

    def test_sha256_hash_string(self):
        """Test SHA256 hashing of strings."""
        text = "Hello, World!"
        expected = hashlib.sha256(text.encode()).hexdigest()
        result = hash_string_sha256(text)
        assert result == expected

    def test_empty_string_md5(self):
        """Test MD5 hash of empty string."""
        result = hash_string_md5("")
        expected = hashlib.md5(b"").hexdigest()
        assert result == expected

    def test_unicode_string(self):
        """Test hashing Unicode strings."""
        text = "Hello 世界 🌍"
        md5_result = hash_string_md5(text)
        sha256_result = hash_string_sha256(text)

        assert len(md5_result) == 32  # MD5 hex length
        assert len(sha256_result) == 64  # SHA256 hex length


class TestFileHashing:
    """Test file hashing functions."""

    def test_md5_hash_file(self, sample_text_file: Path):
        """Test MD5 hashing of files."""
        content = sample_text_file.read_bytes()
        expected = hashlib.md5(content).hexdigest()
        result = hash_file_md5(sample_text_file)
        assert result == expected

    def test_sha256_hash_file(self, sample_text_file: Path):
        """Test SHA256 hashing of files."""
        content = sample_text_file.read_bytes()
        expected = hashlib.sha256(content).hexdigest()
        result = hash_file_sha256(sample_text_file)
        assert result == expected

    def test_hash_large_file(self, temp_dir: Path):
        """Test hashing larger files."""
        large_file = temp_dir / "large.txt"
        # Create a 1MB file
        large_file.write_text("x" * (1024 * 1024))

        md5_result = hash_file_md5(large_file)
        sha256_result = hash_file_sha256(large_file)

        assert len(md5_result) == 32
        assert len(sha256_result) == 64

    def test_hash_nonexistent_file(self, temp_dir: Path):
        """Test hashing non-existent file raises error."""
        nonexistent = temp_dir / "does_not_exist.txt"

        with pytest.raises(FileNotFoundError):
            hash_file_md5(nonexistent)
