"""Pytest configuration and shared fixtures."""

import os
import pytest
from pathlib import Path
from typing import Generator
import tempfile


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Provide a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_text_file(temp_dir: Path) -> Path:
    """Create a sample text file for testing."""
    file_path = temp_dir / "sample.txt"
    file_path.write_text("Hello, World!\nThis is a test file.\n")
    return file_path


@pytest.fixture
def sample_json_file(temp_dir: Path) -> Path:
    """Create a sample JSON file for testing."""
    import json
    file_path = temp_dir / "sample.json"
    data = {"name": "test", "value": 123}
    file_path.write_text(json.dumps(data))
    return file_path


@pytest.fixture(autouse=True)
def reset_env_vars():
    """Reset environment variables before each test."""
    original_env = os.environ.copy()
    yield
    os.environ.clear()
    os.environ.update(original_env)


@pytest.fixture
def mock_ai_settings():
    """Provide mock AI settings for testing."""
    os.environ["EDEN_AI_API_KEY"] = "test_api_key_12345"
    os.environ["EDEN_AI_DEFAULT_PROVIDER"] = "picsart"
    return {
        "api_key": "test_api_key_12345",
        "default_provider": "picsart",
        "timeout": 30,
        "max_retries": 3,
    }
