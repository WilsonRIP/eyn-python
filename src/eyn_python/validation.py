"""
Input validation utilities for CLI commands and user input.

This module provides validation functions for:
- File and directory paths
- URLs and email addresses
- Numeric ranges and constraints
- String formats (API keys, tokens, etc.)
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse


class ValidationError(ValueError):
    """Raised when input validation fails."""
    pass


def validate_file_exists(path: Path | str, *, name: str = "File") -> Path:
    """
    Validate that a file exists.

    Args:
        path: Path to check
        name: Name to use in error message

    Returns:
        Resolved Path object

    Raises:
        ValidationError: If file doesn't exist

    Examples:
        >>> validate_file_exists("config.json")
        PosixPath('config.json')
    """
    path = Path(path)
    if not path.exists():
        raise ValidationError(f"{name} not found: {path}")
    if not path.is_file():
        raise ValidationError(f"{name} is not a file: {path}")
    return path.resolve()


def validate_dir_exists(path: Path | str, *, name: str = "Directory") -> Path:
    """
    Validate that a directory exists.

    Args:
        path: Path to check
        name: Name to use in error message

    Returns:
        Resolved Path object

    Raises:
        ValidationError: If directory doesn't exist
    """
    path = Path(path)
    if not path.exists():
        raise ValidationError(f"{name} not found: {path}")
    if not path.is_dir():
        raise ValidationError(f"{name} is not a directory: {path}")
    return path.resolve()


def validate_url(url: str, *, schemes: Optional[list[str]] = None) -> str:
    """
    Validate URL format.

    Args:
        url: URL to validate
        schemes: Allowed URL schemes (default: ['http', 'https'])

    Returns:
        The validated URL

    Raises:
        ValidationError: If URL is invalid

    Examples:
        >>> validate_url("https://example.com")
        'https://example.com'
    """
    if schemes is None:
        schemes = ["http", "https"]

    try:
        result = urlparse(url)
        if not all([result.scheme, result.netloc]):
            raise ValidationError(f"Invalid URL format: {url}")
        if result.scheme not in schemes:
            raise ValidationError(
                f"URL scheme must be one of {schemes}, got: {result.scheme}"
            )
        return url
    except Exception as e:
        if isinstance(e, ValidationError):
            raise
        raise ValidationError(f"Invalid URL: {url}") from e


def validate_email(email: str) -> str:
    """
    Validate email address format.

    Args:
        email: Email address to validate

    Returns:
        The validated email

    Raises:
        ValidationError: If email format is invalid

    Examples:
        >>> validate_email("user@example.com")
        'user@example.com'
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValidationError(f"Invalid email format: {email}")
    return email


def validate_range(
    value: int | float,
    min_val: Optional[int | float] = None,
    max_val: Optional[int | float] = None,
    *,
    name: str = "Value"
) -> int | float:
    """
    Validate that a value is within a specified range.

    Args:
        value: Value to check
        min_val: Minimum allowed value (inclusive)
        max_val: Maximum allowed value (inclusive)
        name: Name to use in error message

    Returns:
        The validated value

    Raises:
        ValidationError: If value is out of range

    Examples:
        >>> validate_range(5, min_val=0, max_val=10)
        5
    """
    if min_val is not None and value < min_val:
        raise ValidationError(f"{name} must be >= {min_val}, got: {value}")
    if max_val is not None and value > max_val:
        raise ValidationError(f"{name} must be <= {max_val}, got: {value}")
    return value


def validate_positive(value: int | float, *, name: str = "Value") -> int | float:
    """
    Validate that a value is positive.

    Args:
        value: Value to check
        name: Name to use in error message

    Returns:
        The validated value

    Raises:
        ValidationError: If value is not positive
    """
    if value <= 0:
        raise ValidationError(f"{name} must be positive, got: {value}")
    return value


def validate_non_empty(value: str, *, name: str = "Value") -> str:
    """
    Validate that a string is not empty.

    Args:
        value: String to check
        name: Name to use in error message

    Returns:
        The validated string

    Raises:
        ValidationError: If string is empty or whitespace only
    """
    if not value or not value.strip():
        raise ValidationError(f"{name} cannot be empty")
    return value


def validate_api_key(key: str, *, min_length: int = 10) -> str:
    """
    Validate API key format.

    Args:
        key: API key to validate
        min_length: Minimum required length

    Returns:
        The validated API key

    Raises:
        ValidationError: If key is invalid
    """
    key = validate_non_empty(key, name="API key")
    if len(key) < min_length:
        raise ValidationError(
            f"API key must be at least {min_length} characters, got {len(key)}"
        )
    return key


def validate_file_extension(
    path: Path | str,
    allowed_extensions: list[str],
    *,
    name: str = "File"
) -> Path:
    """
    Validate that a file has an allowed extension.

    Args:
        path: Path to check
        allowed_extensions: List of allowed extensions (with or without dot)
        name: Name to use in error message

    Returns:
        Path object

    Raises:
        ValidationError: If extension is not allowed

    Examples:
        >>> validate_file_extension("image.jpg", [".jpg", ".png"])
        PosixPath('image.jpg')
    """
    path = Path(path)
    ext = path.suffix.lower()

    # Normalize extensions
    normalized = [e if e.startswith(".") else f".{e}" for e in allowed_extensions]

    if ext not in normalized:
        raise ValidationError(
            f"{name} must have one of these extensions: {', '.join(normalized)}, "
            f"got: {ext or '(no extension)'}"
        )
    return path


def validate_json_string(json_str: str) -> dict:
    """
    Validate and parse JSON string.

    Args:
        json_str: JSON string to validate

    Returns:
        Parsed JSON object

    Raises:
        ValidationError: If JSON is invalid
    """
    import json

    try:
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        raise ValidationError(f"Invalid JSON: {e}") from e
