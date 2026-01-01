"""
PDF Parser Module

Parses Serbian bank statement PDFs to extract transaction data.
Handles table extraction, "Novo stanje" detection, and monthly summaries.
"""

import pdfplumber
from pathlib import Path
from decimal import Decimal
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import re

from .serbian_formats import parse_serbian_date, parse_serbian_number


class BankStatementParser:
    """Parser for Serbian bank statement PDFs"""

    def __init__(self, pdf_path: str):
        """
        Initialize parser with PDF path

        Args:
            pdf_path: Path to the bank statement PDF file
        """
        self.pdf_path = Path(pdf_path)
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    def parse(self) -> Dict:
        """
        Parse the bank statement PDF

        Returns:
            Dictionary containing:
                - transactions: List of transaction dictionaries
                - summary: Monthly summary dictionary
                - metadata: Parsing metadata

        Raises:
            ValueError: If PDF cannot be parsed or required data is missing
        """
        with pdfplumber.open(self.pdf_path) as pdf:
            all_transactions = []
            summary = None

            for page_num, page in enumerate(pdf.pages, 1):
                # Extract table from page
                table = page.extract_table()

                if table:
                    # Parse transactions from table
                    transactions, page_summary = self._parse_table(table, page_num)
                    all_transactions.extend(transactions)

                    # If we found "Novo stanje", we're done
                    if page_summary:
                        summary = page_summary
                        break

                # If no summary found in table, try text extraction
                if not summary:
                    text = page.extract_text()
                    if text and 'novo stanje' in text.lower():
                        summary = self._parse_novo_stanje_from_text(text)
                        if summary:
                            break

            if not summary:
                raise ValueError("Could not find 'Novo stanje' (monthly summary) in PDF")

            return {
                'transactions': all_transactions,
                'summary': summary,
                'metadata': {
                    'pdf_path': str(self.pdf_path),
                    'total_transactions': len(all_transactions),
                    'pages_parsed': page_num
                }
            }

    def _parse_table(self, table: List[List[str]], page_num: int) -> Tuple[List[Dict], Optional[Dict]]:
        """
        Parse table rows into transactions

        Args:
            table: List of table rows from pdfplumber
            page_num: Current page number for debugging

        Returns:
            Tuple of (transactions list, summary dict or None)
        """
        transactions = []
        summary = None

        for row_idx, row in enumerate(table):
            if not row:
                continue

            # Clean row data (remove None, strip whitespace)
            row = [str(cell).strip() if cell else '' for cell in row]

            # If the table has only 1 cell, it means pdfplumber couldn't detect columns
            # We need to split it manually
            if len(row) == 1 and row[0]:
                # Split by whitespace, but be careful with descriptions
                # The row is formatted like: "1 Description 01.07.2025 01.07.2025 1.000,00 0,00 500,00"
                row = self._split_row(row[0])

            if not row or len(row) < 3:
                continue

            # Check for "Novo stanje" row (end marker)
            if self._is_novo_stanje_row(row):
                summary = self._parse_novo_stanje(row)
                break  # Stop parsing after "Novo stanje"

            # Skip header rows
            if self._is_header_row(row):
                continue

            # Parse transaction row
            transaction = self._parse_transaction_row(row, page_num, row_idx)
            if transaction:
                transactions.append(transaction)

        return transactions, summary

    def _is_header_row(self, row: List[str]) -> bool:
        """Check if row is a header row"""
        # Header typically contains "Opis", "Dat.", "Isplata", "Uplata", "Stanje"
        row_text = ' '.join(row).lower()
        return any(header in row_text for header in ['opis', 'dat.knjiženja', 'isplata', 'uplata', 'stanje'])

    def _is_novo_stanje_row(self, row: List[str]) -> bool:
        """Check if row is the 'Novo stanje' (new balance) summary row"""
        row_text = ' '.join(row).lower()
        return 'novo stanje' in row_text

    def _parse_transaction_row(self, row: List[str], page_num: int, row_idx: int) -> Optional[Dict]:
        """
        Parse a single transaction row

        Expected columns:
        - Opis (Description)
        - Dat. Knjiženja (Booking Date)
        - Isplata (Expense)
        - Uplata (Income)
        - Stanje (Balance)

        Args:
            row: Table row data
            page_num: Page number for debugging
            row_idx: Row index for debugging

        Returns:
            Transaction dictionary or None if row cannot be parsed
        """
        try:
            # Patterns for matching
            date_pattern = r'^\d{2}\.\d{2}\.\d{4}$'
            number_pattern = r'^\d{1,3}(?:\.\d{3})*,\d{2}$'

            # Find date column (DD.MM.YYYY pattern)
            date_col = None
            booking_date = None
            for idx, cell in enumerate(row):
                if re.match(date_pattern, cell.strip()):
                    parsed_date = parse_serbian_date(cell)
                    if parsed_date:
                        date_col = idx
                        booking_date = parsed_date
                        break

            if date_col is None or booking_date is None:
                # No valid date found, skip this row
                return None

            # Description is usually before the date or first non-empty column
            description = None
            for idx in range(len(row)):
                if idx != date_col and row[idx]:
                    cell = row[idx].strip()
                    # Make sure it's not a date or number
                    if not re.match(date_pattern, cell) and not re.match(number_pattern, cell):
                        description = cell
                        break

            if not description:
                # No description, skip
                return None

            # Find expense, income, and balance columns (numbers with comma decimal)
            number_cols = []
            for idx in range(len(row)):
                if idx != date_col:  # Skip date column
                    cell = row[idx].strip()
                    if re.match(number_pattern, cell):
                        parsed_num = parse_serbian_number(cell)
                        if parsed_num is not None:
                            number_cols.append((idx, parsed_num))

            # We expect 3 numbers: Expense, Income, Balance
            # Usually: Expense (0,00 or amount), Income (0,00 or amount), Balance (always has value)
            # Business rule: Exactly one of Expense/Income must be > 0
            if len(number_cols) >= 3:
                expense = number_cols[0][1]
                income = number_cols[1][1]
                balance = number_cols[2][1]
            else:
                # Not enough numbers found
                return None

            # Validate business rule: exactly one of expense/income should be > 0
            if (expense > 0 and income > 0) or (expense == 0 and income == 0):
                # Skip rows that violate business rule (might be subtotals)
                return None

            # Determine amount and type
            if expense > 0:
                amount = -expense  # Expense is negative
                transaction_type = 'expense'
            else:
                amount = income  # Income is positive
                transaction_type = 'income'

            return {
                'date': booking_date,
                'description': description,
                'amount': amount,
                'type': transaction_type,
                'balance': balance,
                'expense': expense,
                'income': income,
                'metadata': {
                    'page': page_num,
                    'row': row_idx,
                    'raw_row': row
                }
            }

        except Exception as e:
            # Log error but continue parsing
            # print(f"Warning: Could not parse row {row_idx} on page {page_num}: {e}")
            return None

    def _split_row(self, row_text: str) -> List[str]:
        """
        Split a single-cell row into components using regex

        Args:
            row_text: Text from a single table cell

        Returns:
            List of extracted components
        """
        # First, find and extract all dates (DD.MM.YYYY pattern)
        # to avoid confusing them with numbers
        date_pattern = r'\b\d{2}\.\d{2}\.\d{4}\b'
        dates = re.findall(date_pattern, row_text)

        # Remove dates from text temporarily to avoid matching them as numbers
        text_without_dates = row_text
        for date in dates:
            text_without_dates = text_without_dates.replace(date, '', 1)

        # Find all numbers in Serbian format (must have comma for decimals)
        # Pattern: optional digits with dots as thousand separators, then comma and 2 decimals
        # Examples: 220.699,18 or 1.000,00 or 120,50 or 0,00
        number_pattern = r'\b\d{1,3}(?:\.\d{3})*,\d{2}\b'
        numbers = re.findall(number_pattern, text_without_dates)

        # Extract description (everything before the first date)
        if dates:
            first_date_pos = row_text.find(dates[0])
            description = row_text[:first_date_pos].strip()
            # Remove leading number (row index) if present
            description = re.sub(r'^\d+\s+', '', description)
            # Remove "Ref." line if present
            if 'Ref.' in description:
                description = description.split('Ref.')[0].strip()
        else:
            description = row_text.strip()

        # Build row: [description, date1, date2, num1, num2, num3]
        result = [description]
        result.extend(dates)
        result.extend(numbers)

        return result

    def _parse_novo_stanje_from_text(self, text: str) -> Optional[Dict]:
        """
        Parse 'Novo stanje' from extracted text

        Args:
            text: Extracted page text

        Returns:
            Summary dictionary or None if parsing fails
        """
        try:
            lines = text.split('\n')
            # Find the line containing "Novo stanje"
            for i, line in enumerate(lines):
                if 'novo stanje' in line.lower():
                    # Check if data is on the same line
                    parts = self._split_row(line)

                    # If no numbers on the same line, check the next line
                    if len(parts) < 3 and i + 1 < len(lines):
                        next_line = lines[i + 1]
                        parts = self._split_row(next_line)

                    if len(parts) >= 1:
                        return self._parse_novo_stanje(parts)

            return None
        except Exception as e:
            print(f"Warning: Could not parse Novo stanje from text: {e}")
            return None

    def _parse_novo_stanje(self, row: List[str]) -> Dict:
        """
        Parse 'Novo stanje' (new balance) summary row

        Expected format:
        - Text: "Novo stanje"
        - Date: Last day of month
        - Total Expense
        - Total Income
        - Final Balance

        Args:
            row: Table row containing "Novo stanje"

        Returns:
            Summary dictionary
        """
        try:
            # Find date (only check cells that match DD.MM.YYYY pattern)
            date = None
            date_pattern = r'^\d{2}\.\d{2}\.\d{4}$'
            for cell in row:
                if re.match(date_pattern, cell.strip()):
                    parsed_date = parse_serbian_date(cell)
                    if parsed_date:
                        date = parsed_date
                        break

            # Find numbers (only check cells that match Serbian number pattern with comma)
            # This ensures we don't accidentally parse dates as numbers
            numbers = []
            number_pattern = r'^\d{1,3}(?:\.\d{3})*,\d{2}$'
            for cell in row:
                if re.match(number_pattern, cell.strip()):
                    parsed_num = parse_serbian_number(cell)
                    if parsed_num is not None:
                        numbers.append(parsed_num)

            # We expect 3 numbers
            if len(numbers) >= 3:
                total_expense = numbers[0]
                total_income = numbers[1]
                final_balance = numbers[2]
            else:
                raise ValueError(f"Expected 3 numbers in Novo stanje row, found {len(numbers)}")

            return {
                'date': date,
                'total_expense': total_expense,
                'total_income': total_income,
                'final_balance': final_balance,
                'raw_row': row
            }

        except Exception as e:
            raise ValueError(f"Could not parse Novo stanje row: {e}")


def parse_bank_statement(pdf_path: str) -> Dict:
    """
    Convenience function to parse a bank statement PDF

    Args:
        pdf_path: Path to the PDF file

    Returns:
        Dictionary with transactions, summary, and metadata
    """
    parser = BankStatementParser(pdf_path)
    return parser.parse()
