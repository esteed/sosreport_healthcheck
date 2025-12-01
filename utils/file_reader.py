"""
File Reader Utilities

Helper functions for safely reading files from SOS reports.
"""

from pathlib import Path
from typing import Optional, List


def read_file_safe(filepath: Path) -> Optional[str]:
    """
    Safely read a file with error handling.

    Args:
        filepath: Path to the file to read

    Returns:
        File contents as string, or None if file cannot be read
    """
    if not filepath.exists() or not filepath.is_file():
        return None

    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        print(f"Warning: Could not read {filepath}: {e}")
        return None


def read_file_lines(filepath: Path) -> List[str]:
    """
    Read a file and return lines as a list.

    Args:
        filepath: Path to the file to read

    Returns:
        List of lines (empty list if file cannot be read)
    """
    content = read_file_safe(filepath)
    if content:
        return content.split('\n')
    return []


def find_files_by_pattern(base_path: Path, pattern: str) -> List[Path]:
    """
    Find files matching a glob pattern.

    Args:
        base_path: Base directory to search in
        pattern: Glob pattern to match

    Returns:
        List of matching file paths
    """
    if not base_path.exists():
        return []

    try:
        return list(base_path.glob(pattern))
    except Exception as e:
        print(f"Warning: Error finding files with pattern {pattern}: {e}")
        return []
