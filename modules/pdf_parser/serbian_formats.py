"""
Serbian Format Parsers

Handles parsing of Serbian-specific formats:
- Dates: DD.MM.YYYY
- Numbers: 1.000,50 (dot for thousands, comma for decimal)
"""

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Optional


def parse_serbian_date(date_str: str) -> Optional[datetime]:
    """
    Parse Serbian date format DD.MM.YYYY

    Args:
        date_str: Date string in format "DD.MM.YYYY"

    Returns:
        datetime object or None if parsing fails

    Examples:
        >>> parse_serbian_date("31.07.2025")
        datetime(2025, 7, 31)
        >>> parse_serbian_date("01.12.2025")
        datetime(2025, 12, 1)
    """
    if not date_str:
        return None

    # Pattern: DD.MM.YYYY
    pattern = r'^(\d{2})\.(\d{2})\.(\d{4})$'
    match = re.match(pattern, date_str.strip())

    if not match:
        return None

    try:
        day, month, year = match.groups()
        return datetime(int(year), int(month), int(day))
    except ValueError:
        # Invalid date (e.g., 32.13.2025)
        return None


def parse_serbian_number(num_str: str) -> Optional[Decimal]:
    """
    Parse Serbian number format with dot for thousands and comma for decimal

    Args:
        num_str: Number string in format "1.000,50" or "0,00"

    Returns:
        Decimal object or None if parsing fails

    Examples:
        >>> parse_serbian_number("220.699,18")
        Decimal('220699.18')
        >>> parse_serbian_number("1.000,00")
        Decimal('1000.00')
        >>> parse_serbian_number("0,00")
        Decimal('0.00')
        >>> parse_serbian_number("120,50")
        Decimal('120.50')
    """
    if not num_str:
        return None

    # Remove whitespace
    num_str = num_str.strip()

    if not num_str:
        return None

    # Replace Serbian format with standard decimal format:
    # 1. Remove dots (thousand separators)
    # 2. Replace comma with dot (decimal separator)
    try:
        # Remove all dots (thousand separators)
        normalized = num_str.replace('.', '')
        # Replace comma with dot (decimal separator)
        normalized = normalized.replace(',', '.')

        return Decimal(normalized)
    except (InvalidOperation, ValueError):
        return None


def format_serbian_date(dt: datetime) -> str:
    """
    Format datetime as Serbian date DD.MM.YYYY

    Args:
        dt: datetime object

    Returns:
        Date string in format "DD.MM.YYYY"

    Examples:
        >>> format_serbian_date(datetime(2025, 7, 31))
        '31.07.2025'
    """
    return dt.strftime('%d.%m.%Y')


def format_serbian_number(num: Decimal) -> str:
    """
    Format Decimal as Serbian number with dot for thousands and comma for decimal

    Args:
        num: Decimal number

    Returns:
        Number string in format "1.000,50"

    Examples:
        >>> format_serbian_number(Decimal('220699.18'))
        '220.699,18'
        >>> format_serbian_number(Decimal('1000.00'))
        '1.000,00'
    """
    # Format with 2 decimal places
    num_str = f"{num:.2f}"

    # Split into integer and decimal parts
    parts = num_str.split('.')
    integer_part = parts[0]
    decimal_part = parts[1] if len(parts) > 1 else '00'

    # Add thousand separators (dots)
    # Work backwards, adding a dot every 3 digits
    formatted_integer = ''
    for i, digit in enumerate(reversed(integer_part)):
        if i > 0 and i % 3 == 0:
            formatted_integer = '.' + formatted_integer
        formatted_integer = digit + formatted_integer

    # Combine with comma as decimal separator
    return f"{formatted_integer},{decimal_part}"
