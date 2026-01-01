"""
Tests for Serbian Format Parsers
"""

import pytest
from datetime import datetime
from decimal import Decimal

from modules.pdf_parser.serbian_formats import (
    parse_serbian_date,
    parse_serbian_number,
    format_serbian_date,
    format_serbian_number
)


class TestParseSerbianDate:
    """Tests for parse_serbian_date function"""

    def test_valid_date(self):
        """Test parsing valid Serbian date"""
        result = parse_serbian_date("31.07.2025")
        assert result == datetime(2025, 7, 31)

    def test_valid_date_january(self):
        """Test parsing date in January"""
        result = parse_serbian_date("01.01.2025")
        assert result == datetime(2025, 1, 1)

    def test_valid_date_december(self):
        """Test parsing date in December"""
        result = parse_serbian_date("31.12.2025")
        assert result == datetime(2025, 12, 31)

    def test_invalid_date_format(self):
        """Test parsing invalid date format"""
        assert parse_serbian_date("2025-07-31") is None
        assert parse_serbian_date("31/07/2025") is None
        assert parse_serbian_date("31-07-2025") is None

    def test_invalid_date_values(self):
        """Test parsing invalid date values"""
        assert parse_serbian_date("32.07.2025") is None  # Invalid day
        assert parse_serbian_date("31.13.2025") is None  # Invalid month
        assert parse_serbian_date("00.01.2025") is None  # Invalid day

    def test_empty_string(self):
        """Test parsing empty string"""
        assert parse_serbian_date("") is None
        assert parse_serbian_date("   ") is None

    def test_none_input(self):
        """Test parsing None input"""
        assert parse_serbian_date(None) is None


class TestParseSerbianNumber:
    """Tests for parse_serbian_number function"""

    def test_large_number_with_thousands(self):
        """Test parsing large number with thousand separators"""
        result = parse_serbian_number("220.699,18")
        assert result == Decimal("220699.18")

    def test_number_with_single_thousand(self):
        """Test parsing number with one thousand separator"""
        result = parse_serbian_number("1.000,00")
        assert result == Decimal("1000.00")

    def test_number_without_thousands(self):
        """Test parsing number without thousand separator"""
        result = parse_serbian_number("120,50")
        assert result == Decimal("120.50")

    def test_zero(self):
        """Test parsing zero"""
        result = parse_serbian_number("0,00")
        assert result == Decimal("0.00")

    def test_small_decimal(self):
        """Test parsing small decimal number"""
        result = parse_serbian_number("5,99")
        assert result == Decimal("5.99")

    def test_invalid_format(self):
        """Test parsing invalid number format"""
        assert parse_serbian_number("abc") is None

    def test_empty_string(self):
        """Test parsing empty string"""
        assert parse_serbian_number("") is None
        assert parse_serbian_number("   ") is None

    def test_none_input(self):
        """Test parsing None input"""
        assert parse_serbian_number(None) is None


class TestFormatSerbianDate:
    """Tests for format_serbian_date function"""

    def test_format_date(self):
        """Test formatting datetime to Serbian date"""
        dt = datetime(2025, 7, 31)
        assert format_serbian_date(dt) == "31.07.2025"

    def test_format_date_january(self):
        """Test formatting date in January"""
        dt = datetime(2025, 1, 1)
        assert format_serbian_date(dt) == "01.01.2025"

    def test_format_date_december(self):
        """Test formatting date in December"""
        dt = datetime(2025, 12, 31)
        assert format_serbian_date(dt) == "31.12.2025"


class TestFormatSerbianNumber:
    """Tests for format_serbian_number function"""

    def test_format_large_number(self):
        """Test formatting large number with thousands"""
        num = Decimal("220699.18")
        assert format_serbian_number(num) == "220.699,18"

    def test_format_thousand(self):
        """Test formatting thousand"""
        num = Decimal("1000.00")
        assert format_serbian_number(num) == "1.000,00"

    def test_format_small_number(self):
        """Test formatting small number"""
        num = Decimal("120.50")
        assert format_serbian_number(num) == "120,50"

    def test_format_zero(self):
        """Test formatting zero"""
        num = Decimal("0.00")
        assert format_serbian_number(num) == "0,00"


class TestRoundTrip:
    """Tests for round-trip conversion (parse then format)"""

    def test_date_round_trip(self):
        """Test parsing and formatting date"""
        original = "31.07.2025"
        parsed = parse_serbian_date(original)
        formatted = format_serbian_date(parsed)
        assert formatted == original

    def test_number_round_trip(self):
        """Test parsing and formatting number"""
        original = "220.699,18"
        parsed = parse_serbian_number(original)
        formatted = format_serbian_number(parsed)
        assert formatted == original
