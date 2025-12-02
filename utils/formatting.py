"""
Formatting Utilities Module

Provides formatting utilities for human-readable output including
timestamp conversion and storage size formatting.
"""

import re
from datetime import datetime, timedelta
from typing import Optional, Tuple


def format_bytes_human_readable(bytes_value: int, binary: bool = True) -> str:
    """
    Convert bytes to human-readable format (KB, MB, GB, TB).

    Args:
        bytes_value: Number of bytes
        binary: Use binary units (1024) vs decimal units (1000)

    Returns:
        Human-readable string (e.g., "1.5 GB")
    """
    if not isinstance(bytes_value, (int, float)):
        try:
            bytes_value = int(bytes_value)
        except (ValueError, TypeError):
            return str(bytes_value)

    divisor = 1024 if binary else 1000
    suffix = 'iB' if binary else 'B'

    units = ['B', f'K{suffix}', f'M{suffix}', f'G{suffix}', f'T{suffix}', f'P{suffix}']

    value = float(bytes_value)
    unit_index = 0

    while value >= divisor and unit_index < len(units) - 1:
        value /= divisor
        unit_index += 1

    # Format with appropriate precision
    if unit_index == 0:
        return f"{int(value)} {units[unit_index]}"
    else:
        return f"{value:.2f} {units[unit_index]}"


def format_kb_human_readable(kb_value: int) -> str:
    """
    Convert KB to human-readable format (MB, GB, TB).

    Args:
        kb_value: Number of kilobytes

    Returns:
        Human-readable string (e.g., "1.5 GB")
    """
    try:
        kb_value = int(kb_value)
        bytes_value = kb_value * 1024
        return format_bytes_human_readable(bytes_value)
    except (ValueError, TypeError):
        return str(kb_value)


def parse_kernel_timestamp(timestamp_str: str, boot_time: Optional[datetime] = None) -> Optional[str]:
    """
    Convert kernel timestamp (seconds since boot) to human-readable date/time.

    Args:
        timestamp_str: Kernel timestamp string (e.g., "[12345.678]")
        boot_time: System boot time as datetime object

    Returns:
        Formatted date/time string, or None if conversion fails
    """
    # Extract timestamp from brackets [12345.678]
    match = re.search(r'\[?\s*(\d+\.\d+)\s*\]?', timestamp_str)
    if not match:
        return None

    try:
        seconds_since_boot = float(match.group(1))
    except ValueError:
        return None

    if boot_time is None:
        # If no boot time provided, just show relative time
        hours = int(seconds_since_boot // 3600)
        minutes = int((seconds_since_boot % 3600) // 60)
        seconds = int(seconds_since_boot % 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d} after boot"

    # Calculate absolute time
    event_time = boot_time + timedelta(seconds=seconds_since_boot)
    return event_time.strftime("%Y-%m-%d %H:%M:%S")


def calculate_boot_time_from_uptime(uptime_seconds: float) -> datetime:
    """
    Calculate system boot time from uptime in seconds.

    Args:
        uptime_seconds: System uptime in seconds

    Returns:
        Boot time as datetime object
    """
    now = datetime.now()
    boot_time = now - timedelta(seconds=uptime_seconds)
    return boot_time


def parse_storage_size(size_str: str) -> Tuple[Optional[float], Optional[str]]:
    """
    Parse storage size string to value and unit.

    Args:
        size_str: Size string (e.g., "100G", "1.5T", "512M")

    Returns:
        Tuple of (value, unit) or (None, None) if parsing fails
    """
    match = re.match(r'^\s*([\d.]+)\s*([KMGT]i?B?|B)\s*$', str(size_str), re.IGNORECASE)
    if match:
        value = float(match.group(1))
        unit = match.group(2).upper()
        return value, unit
    return None, None


def normalize_storage_to_bytes(size_str: str) -> Optional[int]:
    """
    Normalize storage size string to bytes.

    Args:
        size_str: Size string (e.g., "100G", "1.5T", "512M")

    Returns:
        Size in bytes, or None if parsing fails
    """
    value, unit = parse_storage_size(size_str)
    if value is None:
        return None

    # Determine if binary or decimal
    binary = 'I' in unit.upper()
    divisor = 1024 if binary else 1000

    # Get base unit
    base_unit = unit[0].upper()

    multipliers = {
        'B': 1,
        'K': divisor,
        'M': divisor ** 2,
        'G': divisor ** 3,
        'T': divisor ** 4,
        'P': divisor ** 5
    }

    multiplier = multipliers.get(base_unit, 1)
    return int(value * multiplier)
