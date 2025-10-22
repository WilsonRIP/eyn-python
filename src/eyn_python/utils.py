"""
Utility functions for shell operations and common helpers.

This module provides utilities for:
- Finding executables in PATH
- Running shell commands with error handling
- Flattening nested iterables
"""

from __future__ import annotations

import shutil
import subprocess
from typing import Iterable, List


class ShellError(RuntimeError):
    """Exception raised when a shell command fails."""
    pass


def which(binary: str) -> str | None:
    """
    Find the absolute path of a binary in the system PATH.

    Args:
        binary: Name of the binary to find

    Returns:
        Absolute path to the binary if found, None otherwise

    Examples:
        >>> which("python3")
        '/usr/bin/python3'
        >>> which("nonexistent") is None
        True
    """
    return shutil.which(binary)


def run(
    args: Iterable[str],
    check: bool = True,
    capture_output: bool = False,
) -> subprocess.CompletedProcess[str]:
    """
    Run a shell command with error handling.

    Args:
        args: Command and arguments to execute
        check: If True, raise ShellError on non-zero exit code
        capture_output: If True, capture stdout and stderr

    Returns:
        CompletedProcess instance with command results

    Raises:
        ShellError: If check=True and command returns non-zero exit code

    Examples:
        >>> result = run(["echo", "hello"], capture_output=True)
        >>> "hello" in result.stdout
        True
    """
    cp = subprocess.run(
        list(args),
        text=True,
        capture_output=capture_output,
        check=False,
    )
    if check and cp.returncode != 0:
        stdout = cp.stdout.strip() if cp.stdout else ""
        stderr = cp.stderr.strip() if cp.stderr else ""
        raise ShellError(f"Command failed ({cp.returncode}): {' '.join(args)}\n{stderr or stdout}")
    return cp


# Alias for compatibility
shell = run


def flatten(items: Iterable[Iterable[str]]) -> List[str]:
    """
    Flatten a nested iterable into a single list.

    Args:
        items: Nested iterable of strings

    Returns:
        Flattened list of strings

    Examples:
        >>> flatten([["a", "b"], ["c", "d"]])
        ['a', 'b', 'c', 'd']
    """
    return [x for sub in items for x in sub]


