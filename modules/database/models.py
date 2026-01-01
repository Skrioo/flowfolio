"""
Database Models

ORM-style classes for database operations.
"""

import sqlite3
import hashlib
import logging
from datetime import date
from decimal import Decimal
from typing import List, Optional, Dict, Any

logger = logging.getLogger(__name__)


class Transaction:
    """Transaction model for database operations."""

    @staticmethod
    def calculate_hash(transaction_date: date, amount: Decimal, description: str) -> str:
        """
        Calculate unique hash for duplicate detection.

        Args:
            transaction_date: Transaction date
            amount: Transaction amount
            description: Transaction description

        Returns:
            SHA256 hash string
        """
        hash_input = f"{transaction_date}|{amount}|{description}"
        return hashlib.sha256(hash_input.encode('utf-8')).hexdigest()

    @staticmethod
    def insert(conn: sqlite3.Connection, data: Dict[str, Any]) -> Optional[int]:
        """
        Insert new transaction.

        Args:
            conn: Database connection
            data: Transaction data dictionary with keys:
                  account_id, transaction_date, description, amount,
                  balance, category_id, source_file

        Returns:
            Transaction ID if successful, None if duplicate
        """
        cursor = conn.cursor()

        # Calculate hash
        transaction_hash = Transaction.calculate_hash(
            data['transaction_date'],
            data['amount'],
            data['description']
        )

        try:
            cursor.execute("""
                INSERT INTO transactions (
                    account_id, transaction_date, description, amount,
                    balance, category_id, source_file, transaction_hash
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data['account_id'],
                data['transaction_date'],
                data['description'],
                str(data['amount']),  # Convert Decimal to string for SQLite
                str(data.get('balance', 0)),
                data.get('category_id'),
                data['source_file'],
                transaction_hash
            ))

            conn.commit()
            transaction_id = cursor.lastrowid
            logger.debug(f"Inserted transaction ID: {transaction_id}")
            return transaction_id

        except sqlite3.IntegrityError as e:
            if 'UNIQUE constraint failed: transactions.transaction_hash' in str(e):
                logger.info(f"Skipping duplicate transaction: {transaction_hash[:8]}...")
                return None
            else:
                logger.error(f"Foreign key or constraint error: {e}", exc_info=True)
                raise

    @staticmethod
    def get_by_id(conn: sqlite3.Connection, transaction_id: int) -> Optional[Dict[str, Any]]:
        """
        Retrieve transaction by ID.

        Args:
            conn: Database connection
            transaction_id: Transaction ID

        Returns:
            Transaction data as dictionary, or None if not found
        """
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM transactions WHERE id = ?", (transaction_id,))
        row = cursor.fetchone()

        if row:
            return dict(row)
        return None

    @staticmethod
    def get_by_month(conn: sqlite3.Connection, account_id: int, year: int, month: int) -> List[Dict[str, Any]]:
        """
        Get all transactions for a specific month.

        Args:
            conn: Database connection
            account_id: Account ID
            year: Year (e.g., 2025)
            month: Month (1-12)

        Returns:
            List of transaction dictionaries
        """
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM transactions
            WHERE account_id = ?
              AND strftime('%Y', transaction_date) = ?
              AND strftime('%m', transaction_date) = ?
            ORDER BY transaction_date ASC
        """, (account_id, str(year), f'{month:02d}'))

        return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_by_category(conn: sqlite3.Connection, category_id: int) -> List[Dict[str, Any]]:
        """
        Get all transactions for a specific category.

        Args:
            conn: Database connection
            category_id: Category ID

        Returns:
            List of transaction dictionaries
        """
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM transactions
            WHERE category_id = ?
            ORDER BY transaction_date DESC
        """, (category_id,))

        return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_all(conn: sqlite3.Connection, account_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get all transactions, optionally filtered by account.

        Args:
            conn: Database connection
            account_id: Optional account ID filter

        Returns:
            List of transaction dictionaries
        """
        cursor = conn.cursor()

        if account_id:
            cursor.execute("""
                SELECT * FROM transactions
                WHERE account_id = ?
                ORDER BY transaction_date DESC
            """, (account_id,))
        else:
            cursor.execute("""
                SELECT * FROM transactions
                ORDER BY transaction_date DESC
            """)

        return [dict(row) for row in cursor.fetchall()]


class Account:
    """Account model for database operations."""

    @staticmethod
    def insert(conn: sqlite3.Connection, data: Dict[str, Any]) -> int:
        """
        Insert new account.

        Args:
            conn: Database connection
            data: Account data dictionary with keys:
                  account_number, account_name, bank_name

        Returns:
            Account ID
        """
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO accounts (account_number, account_name, bank_name)
                VALUES (?, ?, ?)
            """, (
                data['account_number'],
                data['account_name'],
                data['bank_name']
            ))

            conn.commit()
            account_id = cursor.lastrowid
            logger.info(f"Created account ID: {account_id} ({data['account_name']})")
            return account_id

        except sqlite3.IntegrityError as e:
            if 'UNIQUE constraint failed: accounts.account_number' in str(e):
                logger.warning(f"Account already exists: {data['account_number']}")
                # Return existing account ID
                cursor.execute(
                    "SELECT id FROM accounts WHERE account_number = ?",
                    (data['account_number'],)
                )
                return cursor.fetchone()['id']
            raise

    @staticmethod
    def get_by_id(conn: sqlite3.Connection, account_id: int) -> Optional[Dict[str, Any]]:
        """
        Retrieve account by ID.

        Args:
            conn: Database connection
            account_id: Account ID

        Returns:
            Account data as dictionary, or None if not found
        """
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM accounts WHERE id = ?", (account_id,))
        row = cursor.fetchone()

        if row:
            return dict(row)
        return None

    @staticmethod
    def get_by_number(conn: sqlite3.Connection, account_number: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve account by account number.

        Args:
            conn: Database connection
            account_number: Account number

        Returns:
            Account data as dictionary, or None if not found
        """
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM accounts WHERE account_number = ?", (account_number,))
        row = cursor.fetchone()

        if row:
            return dict(row)
        return None

    @staticmethod
    def get_all(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
        """
        Get all accounts.

        Args:
            conn: Database connection

        Returns:
            List of account dictionaries
        """
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM accounts ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]


class Category:
    """Category model for database operations."""

    @staticmethod
    def insert(conn: sqlite3.Connection, data: Dict[str, Any]) -> int:
        """
        Insert new category.

        Args:
            conn: Database connection
            data: Category data dictionary with keys: name, type

        Returns:
            Category ID
        """
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO categories (name, type)
                VALUES (?, ?)
            """, (data['name'], data['type']))

            conn.commit()
            category_id = cursor.lastrowid
            logger.info(f"Created category ID: {category_id} ({data['name']})")
            return category_id

        except sqlite3.IntegrityError as e:
            if 'UNIQUE constraint failed: categories.name' in str(e):
                logger.warning(f"Category already exists: {data['name']}")
                # Return existing category ID
                cursor.execute("SELECT id FROM categories WHERE name = ?", (data['name'],))
                return cursor.fetchone()['id']
            raise

    @staticmethod
    def get_by_id(conn: sqlite3.Connection, category_id: int) -> Optional[Dict[str, Any]]:
        """
        Retrieve category by ID.

        Args:
            conn: Database connection
            category_id: Category ID

        Returns:
            Category data as dictionary, or None if not found
        """
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
        row = cursor.fetchone()

        if row:
            return dict(row)
        return None

    @staticmethod
    def get_by_name(conn: sqlite3.Connection, name: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve category by name.

        Args:
            conn: Database connection
            name: Category name

        Returns:
            Category data as dictionary, or None if not found
        """
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE name = ?", (name,))
        row = cursor.fetchone()

        if row:
            return dict(row)
        return None

    @staticmethod
    def get_all(conn: sqlite3.Connection, category_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get all categories, optionally filtered by type.

        Args:
            conn: Database connection
            category_type: Optional filter ('income' or 'expense')

        Returns:
            List of category dictionaries
        """
        cursor = conn.cursor()

        if category_type:
            cursor.execute("""
                SELECT * FROM categories
                WHERE type = ?
                ORDER BY name ASC
            """, (category_type,))
        else:
            cursor.execute("SELECT * FROM categories ORDER BY name ASC")

        return [dict(row) for row in cursor.fetchall()]


class MonthlySummary:
    """Monthly Summary model for database operations."""

    @staticmethod
    def insert(conn: sqlite3.Connection, data: Dict[str, Any]) -> Optional[int]:
        """
        Insert new monthly summary.

        Args:
            conn: Database connection
            data: Summary data dictionary with keys:
                  account_id, year, month, starting_balance, ending_balance,
                  total_income, total_expenses, fees, source_file

        Returns:
            Summary ID if successful, None if duplicate
        """
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO monthly_summaries (
                    account_id, year, month, starting_balance, ending_balance,
                    total_income, total_expenses, fees, source_file
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data['account_id'],
                data['year'],
                data['month'],
                str(data['starting_balance']),
                str(data['ending_balance']),
                str(data.get('total_income', 0)),
                str(data.get('total_expenses', 0)),
                str(data.get('fees', 0)),
                data['source_file']
            ))

            conn.commit()
            summary_id = cursor.lastrowid
            logger.info(f"Created monthly summary ID: {summary_id} ({data['year']}-{data['month']:02d})")
            return summary_id

        except sqlite3.IntegrityError as e:
            if 'UNIQUE constraint failed' in str(e):
                logger.info(f"Monthly summary already exists: {data['year']}-{data['month']:02d}")
                return None
            raise

    @staticmethod
    def get_by_month(conn: sqlite3.Connection, account_id: int, year: int, month: int) -> Optional[Dict[str, Any]]:
        """
        Get summary for specific month.

        Args:
            conn: Database connection
            account_id: Account ID
            year: Year (e.g., 2025)
            month: Month (1-12)

        Returns:
            Summary data as dictionary, or None if not found
        """
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM monthly_summaries
            WHERE account_id = ? AND year = ? AND month = ?
        """, (account_id, year, month))

        row = cursor.fetchone()
        if row:
            return dict(row)
        return None

    @staticmethod
    def get_all(conn: sqlite3.Connection, account_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get all monthly summaries, optionally filtered by account.

        Args:
            conn: Database connection
            account_id: Optional account ID filter

        Returns:
            List of summary dictionaries ordered by date (newest first)
        """
        cursor = conn.cursor()

        if account_id:
            cursor.execute("""
                SELECT * FROM monthly_summaries
                WHERE account_id = ?
                ORDER BY year DESC, month DESC
            """, (account_id,))
        else:
            cursor.execute("""
                SELECT * FROM monthly_summaries
                ORDER BY year DESC, month DESC
            """)

        return [dict(row) for row in cursor.fetchall()]
