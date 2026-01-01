"""
Database Module Tests

Unit tests for DatabaseManager and all models.
"""

import pytest
import sqlite3
from datetime import date
from decimal import Decimal
from modules.database import DatabaseManager, Transaction, Account, Category, MonthlySummary


@pytest.fixture
def db():
    """Create in-memory database for testing."""
    db_manager = DatabaseManager(':memory:')
    db_manager.initialize_schema()
    yield db_manager
    db_manager.close()


@pytest.fixture
def sample_account(db):
    """Create a sample account for testing."""
    conn = db.get_connection()
    account_data = {
        'account_number': '123-456-789',
        'account_name': 'Tekući račun',
        'bank_name': 'Test Bank'
    }
    account_id = Account.insert(conn, account_data)
    return account_id


@pytest.fixture
def sample_category(db):
    """Create a sample category for testing."""
    conn = db.get_connection()
    category_data = {
        'name': 'Test Category',
        'type': 'expense'
    }
    category_id = Category.insert(conn, category_data)
    return category_id


class TestDatabaseManager:
    """Test DatabaseManager class."""

    def test_connection(self, db):
        """Test database connection is established."""
        conn = db.get_connection()
        assert conn is not None
        assert isinstance(conn, sqlite3.Connection)

    def test_schema_initialization(self, db):
        """Test all tables are created."""
        conn = db.get_connection()
        cursor = conn.cursor()

        # Check all tables exist
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table'
            ORDER BY name
        """)
        tables = [row[0] for row in cursor.fetchall()]

        assert 'accounts' in tables
        assert 'categories' in tables
        assert 'transactions' in tables
        assert 'monthly_summaries' in tables
        assert 'schema_version' in tables

    def test_default_categories_populated(self, db):
        """Test default categories are created."""
        conn = db.get_connection()
        categories = Category.get_all(conn)

        assert len(categories) > 0
        # Check for Serbian categories
        category_names = [c['name'] for c in categories]
        assert 'Namirnice' in category_names
        assert 'Režije' in category_names
        assert 'Plata' in category_names

    def test_foreign_keys_enabled(self, db):
        """Test foreign key constraints are enabled."""
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("PRAGMA foreign_keys")
        result = cursor.fetchone()
        assert result[0] == 1  # Foreign keys enabled

    def test_schema_version(self, db):
        """Test schema version is tracked."""
        version = db.get_schema_version()
        assert version == 1


class TestAccount:
    """Test Account model."""

    def test_insert_account(self, db):
        """Test inserting a new account."""
        conn = db.get_connection()
        account_data = {
            'account_number': '111-222-333',
            'account_name': 'Devizni račun',
            'bank_name': 'Raiffeisen'
        }

        account_id = Account.insert(conn, account_data)
        assert account_id is not None
        assert isinstance(account_id, int)

    def test_insert_duplicate_account(self, db):
        """Test inserting duplicate account returns existing ID."""
        conn = db.get_connection()
        account_data = {
            'account_number': '999-888-777',
            'account_name': 'Test',
            'bank_name': 'Test Bank'
        }

        id1 = Account.insert(conn, account_data)
        id2 = Account.insert(conn, account_data)  # Same account number

        assert id1 == id2  # Should return same ID

    def test_get_account_by_id(self, db, sample_account):
        """Test retrieving account by ID."""
        conn = db.get_connection()
        account = Account.get_by_id(conn, sample_account)

        assert account is not None
        assert account['id'] == sample_account
        assert account['account_number'] == '123-456-789'

    def test_get_account_by_number(self, db, sample_account):
        """Test retrieving account by account number."""
        conn = db.get_connection()
        account = Account.get_by_number(conn, '123-456-789')

        assert account is not None
        assert account['id'] == sample_account

    def test_get_all_accounts(self, db, sample_account):
        """Test retrieving all accounts."""
        conn = db.get_connection()
        accounts = Account.get_all(conn)

        assert len(accounts) >= 1
        assert any(a['id'] == sample_account for a in accounts)


class TestCategory:
    """Test Category model."""

    def test_insert_category(self, db):
        """Test inserting a new category."""
        conn = db.get_connection()
        category_data = {
            'name': 'Custom Category',
            'type': 'expense'
        }

        category_id = Category.insert(conn, category_data)
        assert category_id is not None
        assert isinstance(category_id, int)

    def test_insert_duplicate_category(self, db):
        """Test inserting duplicate category returns existing ID."""
        conn = db.get_connection()
        category_data = {
            'name': 'Unique Category',
            'type': 'income'
        }

        id1 = Category.insert(conn, category_data)
        id2 = Category.insert(conn, category_data)  # Same name

        assert id1 == id2  # Should return same ID

    def test_get_category_by_id(self, db, sample_category):
        """Test retrieving category by ID."""
        conn = db.get_connection()
        category = Category.get_by_id(conn, sample_category)

        assert category is not None
        assert category['id'] == sample_category
        assert category['name'] == 'Test Category'

    def test_get_category_by_name(self, db, sample_category):
        """Test retrieving category by name."""
        conn = db.get_connection()
        category = Category.get_by_name(conn, 'Test Category')

        assert category is not None
        assert category['id'] == sample_category

    def test_get_all_categories(self, db):
        """Test retrieving all categories."""
        conn = db.get_connection()
        categories = Category.get_all(conn)

        assert len(categories) > 0

    def test_get_categories_by_type(self, db):
        """Test filtering categories by type."""
        conn = db.get_connection()
        expense_categories = Category.get_all(conn, category_type='expense')
        income_categories = Category.get_all(conn, category_type='income')

        assert len(expense_categories) > 0
        assert len(income_categories) > 0
        assert all(c['type'] == 'expense' for c in expense_categories)
        assert all(c['type'] == 'income' for c in income_categories)


class TestTransaction:
    """Test Transaction model."""

    def test_calculate_hash(self):
        """Test transaction hash calculation."""
        hash1 = Transaction.calculate_hash(
            date(2025, 12, 1),
            Decimal('-1234.56'),
            'Test Transaction'
        )
        hash2 = Transaction.calculate_hash(
            date(2025, 12, 1),
            Decimal('-1234.56'),
            'Test Transaction'
        )
        hash3 = Transaction.calculate_hash(
            date(2025, 12, 1),
            Decimal('-1234.57'),  # Different amount
            'Test Transaction'
        )

        # Same inputs produce same hash
        assert hash1 == hash2
        # Different inputs produce different hash
        assert hash1 != hash3

    def test_insert_transaction(self, db, sample_account, sample_category):
        """Test inserting a new transaction."""
        conn = db.get_connection()
        transaction_data = {
            'account_id': sample_account,
            'transaction_date': date(2025, 12, 1),
            'description': 'MAXI BEOGRAD',
            'amount': Decimal('-1234.56'),
            'balance': Decimal('50000.00'),
            'category_id': sample_category,
            'source_file': '2025-12-bank-statement.pdf'
        }

        transaction_id = Transaction.insert(conn, transaction_data)
        assert transaction_id is not None
        assert isinstance(transaction_id, int)

    def test_insert_duplicate_transaction(self, db, sample_account, sample_category):
        """Test inserting duplicate transaction is prevented."""
        conn = db.get_connection()
        transaction_data = {
            'account_id': sample_account,
            'transaction_date': date(2025, 12, 5),
            'description': 'DUPLICATE TEST',
            'amount': Decimal('-100.00'),
            'balance': Decimal('40000.00'),
            'category_id': sample_category,
            'source_file': 'test.pdf'
        }

        id1 = Transaction.insert(conn, transaction_data)
        id2 = Transaction.insert(conn, transaction_data)  # Same data

        assert id1 is not None
        assert id2 is None  # Duplicate should return None

    def test_get_transaction_by_id(self, db, sample_account, sample_category):
        """Test retrieving transaction by ID."""
        conn = db.get_connection()
        transaction_data = {
            'account_id': sample_account,
            'transaction_date': date(2025, 12, 10),
            'description': 'Test',
            'amount': Decimal('-50.00'),
            'balance': Decimal('10000.00'),
            'category_id': sample_category,
            'source_file': 'test.pdf'
        }

        transaction_id = Transaction.insert(conn, transaction_data)
        transaction = Transaction.get_by_id(conn, transaction_id)

        assert transaction is not None
        assert transaction['id'] == transaction_id
        assert transaction['description'] == 'Test'

    def test_get_transactions_by_month(self, db, sample_account, sample_category):
        """Test retrieving transactions by month."""
        conn = db.get_connection()

        # Insert transactions for different months
        Transaction.insert(conn, {
            'account_id': sample_account,
            'transaction_date': date(2025, 12, 1),
            'description': 'December Transaction 1',
            'amount': Decimal('-100.00'),
            'category_id': sample_category,
            'source_file': 'test.pdf'
        })
        Transaction.insert(conn, {
            'account_id': sample_account,
            'transaction_date': date(2025, 12, 15),
            'description': 'December Transaction 2',
            'amount': Decimal('-200.00'),
            'category_id': sample_category,
            'source_file': 'test.pdf'
        })
        Transaction.insert(conn, {
            'account_id': sample_account,
            'transaction_date': date(2025, 11, 1),
            'description': 'November Transaction',
            'amount': Decimal('-300.00'),
            'category_id': sample_category,
            'source_file': 'test.pdf'
        })

        december_transactions = Transaction.get_by_month(conn, sample_account, 2025, 12)
        november_transactions = Transaction.get_by_month(conn, sample_account, 2025, 11)

        assert len(december_transactions) == 2
        assert len(november_transactions) == 1

    def test_get_transactions_by_category(self, db, sample_account):
        """Test retrieving transactions by category."""
        conn = db.get_connection()

        # Create two categories
        cat1 = Category.insert(conn, {'name': 'Category 1', 'type': 'expense'})
        cat2 = Category.insert(conn, {'name': 'Category 2', 'type': 'expense'})

        # Insert transactions
        Transaction.insert(conn, {
            'account_id': sample_account,
            'transaction_date': date(2025, 12, 1),
            'description': 'Cat1 Trans1',
            'amount': Decimal('-100.00'),
            'category_id': cat1,
            'source_file': 'test.pdf'
        })
        Transaction.insert(conn, {
            'account_id': sample_account,
            'transaction_date': date(2025, 12, 2),
            'description': 'Cat1 Trans2',
            'amount': Decimal('-200.00'),
            'category_id': cat1,
            'source_file': 'test.pdf'
        })
        Transaction.insert(conn, {
            'account_id': sample_account,
            'transaction_date': date(2025, 12, 3),
            'description': 'Cat2 Trans',
            'amount': Decimal('-300.00'),
            'category_id': cat2,
            'source_file': 'test.pdf'
        })

        cat1_transactions = Transaction.get_by_category(conn, cat1)
        cat2_transactions = Transaction.get_by_category(conn, cat2)

        assert len(cat1_transactions) == 2
        assert len(cat2_transactions) == 1


class TestMonthlySummary:
    """Test MonthlySummary model."""

    def test_insert_summary(self, db, sample_account):
        """Test inserting a monthly summary."""
        conn = db.get_connection()
        summary_data = {
            'account_id': sample_account,
            'year': 2025,
            'month': 12,
            'starting_balance': Decimal('51234.56'),
            'ending_balance': Decimal('50000.00'),
            'total_income': Decimal('0.00'),
            'total_expenses': Decimal('1234.56'),
            'fees': Decimal('0.00'),
            'source_file': '2025-12-bank-statement.pdf'
        }

        summary_id = MonthlySummary.insert(conn, summary_data)
        assert summary_id is not None
        assert isinstance(summary_id, int)

    def test_insert_duplicate_summary(self, db, sample_account):
        """Test inserting duplicate summary is prevented."""
        conn = db.get_connection()
        summary_data = {
            'account_id': sample_account,
            'year': 2025,
            'month': 11,
            'starting_balance': Decimal('50000.00'),
            'ending_balance': Decimal('49000.00'),
            'total_income': Decimal('0.00'),
            'total_expenses': Decimal('1000.00'),
            'fees': Decimal('0.00'),
            'source_file': 'test.pdf'
        }

        id1 = MonthlySummary.insert(conn, summary_data)
        id2 = MonthlySummary.insert(conn, summary_data)  # Same month/year

        assert id1 is not None
        assert id2 is None  # Duplicate should return None

    def test_get_summary_by_month(self, db, sample_account):
        """Test retrieving summary by month."""
        conn = db.get_connection()
        summary_data = {
            'account_id': sample_account,
            'year': 2025,
            'month': 10,
            'starting_balance': Decimal('50000.00'),
            'ending_balance': Decimal('48000.00'),
            'total_income': Decimal('0.00'),
            'total_expenses': Decimal('2000.00'),
            'fees': Decimal('0.00'),
            'source_file': 'test.pdf'
        }

        MonthlySummary.insert(conn, summary_data)
        summary = MonthlySummary.get_by_month(conn, sample_account, 2025, 10)

        assert summary is not None
        assert summary['year'] == 2025
        assert summary['month'] == 10

    def test_get_all_summaries(self, db, sample_account):
        """Test retrieving all summaries."""
        conn = db.get_connection()

        # Insert multiple summaries
        for month in [1, 2, 3]:
            MonthlySummary.insert(conn, {
                'account_id': sample_account,
                'year': 2025,
                'month': month,
                'starting_balance': Decimal('50000.00'),
                'ending_balance': Decimal('49000.00'),
                'source_file': 'test.pdf'
            })

        summaries = MonthlySummary.get_all(conn, account_id=sample_account)
        assert len(summaries) >= 3

    def test_summaries_ordered_by_date(self, db, sample_account):
        """Test summaries are ordered by date (newest first)."""
        conn = db.get_connection()

        MonthlySummary.insert(conn, {
            'account_id': sample_account,
            'year': 2025,
            'month': 1,
            'starting_balance': Decimal('50000.00'),
            'ending_balance': Decimal('49000.00'),
            'source_file': 'test.pdf'
        })
        MonthlySummary.insert(conn, {
            'account_id': sample_account,
            'year': 2025,
            'month': 3,
            'starting_balance': Decimal('49000.00'),
            'ending_balance': Decimal('48000.00'),
            'source_file': 'test.pdf'
        })

        summaries = MonthlySummary.get_all(conn, account_id=sample_account)
        # Should be ordered newest first
        assert summaries[0]['month'] > summaries[-1]['month']
