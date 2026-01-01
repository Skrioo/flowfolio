"""
Database Manager Module

Handles SQLite database connection, schema initialization, and migrations.
"""

import sqlite3
import logging
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages SQLite database connection and schema."""

    def __init__(self, database_path: str = 'data/finance_tracker.db'):
        """
        Initialize database manager.

        Args:
            database_path: Path to SQLite database file
        """
        self.database_path = database_path
        self.connection: Optional[sqlite3.Connection] = None

        # Create data directory if it doesn't exist
        Path(database_path).parent.mkdir(parents=True, exist_ok=True)

    def get_connection(self) -> sqlite3.Connection:
        """
        Get database connection. Creates connection if it doesn't exist.

        Returns:
            SQLite connection object
        """
        if self.connection is None:
            self.connection = sqlite3.connect(
                self.database_path,
                check_same_thread=False,
                timeout=10.0
            )
            # Enable foreign key constraints
            self.connection.execute("PRAGMA foreign_keys = ON")
            # Set UTF-8 encoding
            self.connection.execute("PRAGMA encoding = 'UTF-8'")
            # Use WAL mode for better concurrency
            self.connection.execute("PRAGMA journal_mode = WAL")

            # Return rows as dictionaries
            self.connection.row_factory = sqlite3.Row

            logger.info(f"Connected to database: {self.database_path}")

        return self.connection

    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
            logger.info("Database connection closed")

    def initialize_schema(self):
        """
        Create all tables and indexes if they don't exist.
        Also populates default categories.
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            # Create accounts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS accounts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    account_number TEXT UNIQUE NOT NULL,
                    account_name TEXT NOT NULL,
                    bank_name TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create categories table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    type TEXT CHECK(type IN ('income', 'expense')) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create transactions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    account_id INTEGER NOT NULL,
                    transaction_date DATE NOT NULL,
                    description TEXT NOT NULL,
                    amount DECIMAL(10, 2) NOT NULL,
                    balance DECIMAL(10, 2),
                    category_id INTEGER,
                    source_file TEXT NOT NULL,
                    transaction_hash TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (account_id) REFERENCES accounts(id),
                    FOREIGN KEY (category_id) REFERENCES categories(id)
                )
            """)

            # Create monthly_summaries table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS monthly_summaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    account_id INTEGER NOT NULL,
                    year INTEGER NOT NULL,
                    month INTEGER NOT NULL,
                    starting_balance DECIMAL(10, 2) NOT NULL,
                    ending_balance DECIMAL(10, 2) NOT NULL,
                    total_income DECIMAL(10, 2) DEFAULT 0,
                    total_expenses DECIMAL(10, 2) DEFAULT 0,
                    fees DECIMAL(10, 2) DEFAULT 0,
                    source_file TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(account_id, year, month),
                    FOREIGN KEY (account_id) REFERENCES accounts(id)
                )
            """)

            # Create indexes for performance
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_transactions_date
                ON transactions(transaction_date)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_transactions_category
                ON transactions(category_id)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_transactions_account
                ON transactions(account_id)
            """)

            # Create schema_version table for migrations
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS schema_version (
                    version INTEGER PRIMARY KEY,
                    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Check if schema version exists
            cursor.execute("SELECT version FROM schema_version")
            if cursor.fetchone() is None:
                cursor.execute("INSERT INTO schema_version (version) VALUES (1)")

            # Populate default categories if table is empty
            cursor.execute("SELECT COUNT(*) as count FROM categories")
            if cursor.fetchone()['count'] == 0:
                self._populate_default_categories(cursor)

            conn.commit()
            logger.info("Database schema initialized successfully")

        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Error initializing schema: {e}", exc_info=True)
            raise

    def _populate_default_categories(self, cursor: sqlite3.Cursor):
        """
        Populate database with default Serbian categories.

        Args:
            cursor: Database cursor
        """
        default_categories = [
            # Expense categories
            ('Namirnice', 'expense'),
            ('Režije', 'expense'),
            ('Transport', 'expense'),
            ('Restorani', 'expense'),
            ('Zabava', 'expense'),
            ('Odeća', 'expense'),
            ('Zdravstvo', 'expense'),
            ('Obrazovanje', 'expense'),
            ('Ostalo', 'expense'),
            ('Nekategorisano', 'expense'),
            # Income categories
            ('Plata', 'income'),
            ('Prihod', 'income'),
        ]

        cursor.executemany(
            "INSERT INTO categories (name, type) VALUES (?, ?)",
            default_categories
        )

        logger.info(f"Populated {len(default_categories)} default categories")

    def backup(self, backup_path: Optional[str] = None):
        """
        Create a backup of the database.

        Args:
            backup_path: Path for backup file. If None, creates in data/backups/
        """
        if backup_path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_dir = Path('data/backups')
            backup_dir.mkdir(parents=True, exist_ok=True)
            backup_path = str(backup_dir / f'finance_tracker_{timestamp}.db')

        try:
            shutil.copy2(self.database_path, backup_path)
            logger.info(f"Database backed up to: {backup_path}")
            return backup_path
        except Exception as e:
            logger.error(f"Backup failed: {e}", exc_info=True)
            raise

    def get_schema_version(self) -> int:
        """
        Get current schema version.

        Returns:
            Schema version number
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT version FROM schema_version")
        result = cursor.fetchone()
        return result['version'] if result else 0

    def __enter__(self):
        """Context manager entry."""
        self.get_connection()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if exc_type is not None:
            # Rollback on exception
            if self.connection:
                self.connection.rollback()
        else:
            # Commit on success
            if self.connection:
                self.connection.commit()
        self.close()
