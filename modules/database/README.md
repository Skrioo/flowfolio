# Database Module

## Purpose

SQLite database for storing and querying financial data with ORM-style models.

## Key Classes

### `DatabaseManager`
Handles database connection, schema, and migrations.

**Methods:**
- `initialize_schema()` - Create all tables and indexes
- `get_connection()` - Return database connection
- `close()` - Close database connection
- `backup(backup_path)` - Create database backup

### `Transaction` (Model)
ORM-style class for transaction data.

**Methods:**
- `insert(conn, data)` - Insert new transaction
- `get_by_id(conn, id)` - Retrieve transaction by ID
- `get_by_month(conn, year, month)` - Get all transactions for a month
- `get_by_category(conn, category_id)` - Get transactions by category
- `calculate_hash(date, amount, description)` - Generate unique hash

### `Account` (Model)
Bank account information.

**Methods:**
- `insert(conn, data)` - Insert new account
- `get_by_id(conn, id)` - Retrieve account
- `get_all(conn)` - List all accounts

### `Category` (Model)
Transaction categories.

**Methods:**
- `insert(conn, data)` - Insert new category
- `get_by_name(conn, name)` - Get category by name
- `get_all(conn, type=None)` - List categories (optional filter by type)

### `MonthlySummary` (Model)
Monthly account summaries.

**Methods:**
- `insert(conn, data)` - Insert summary
- `get_by_month(conn, year, month)` - Get summary for specific month
- `get_all(conn)` - Get all summaries

## Configuration

### `config/database.json`

```json
{
  "database_path": "data/finance_tracker.db",
  "enable_foreign_keys": true,
  "timeout": 10,
  "check_same_thread": false
}
```

## Usage

```python
from modules.database import DatabaseManager, Transaction, Account

# Initialize database
db = DatabaseManager('data/finance_tracker.db')
db.initialize_schema()

# Insert account
account_data = {
    'account_number': '123-456-789',
    'account_name': 'Tekući račun',
    'bank_name': 'Your Bank'
}
account_id = Account.insert(db.get_connection(), account_data)

# Insert transaction
transaction_data = {
    'account_id': account_id,
    'transaction_date': date(2025, 12, 1),
    'description': 'MAXI BEOGRAD',
    'amount': Decimal('-1234.56'),
    'balance': Decimal('50000.00'),
    'category_id': 1,
    'source_file': '2025-12-bank-statement.pdf'
}
Transaction.insert(db.get_connection(), transaction_data)

# Query transactions for a month
transactions = Transaction.get_by_month(db.get_connection(), 2025, 12)

# Close connection
db.close()
```

## Database Schema

See `modules/database/SCHEMA.md` for complete schema documentation.

## Duplicate Prevention

### Transaction Hash
Unique hash prevents duplicate entries:

```python
hash_input = f"{date}|{amount}|{description}"
transaction_hash = hashlib.sha256(hash_input.encode('utf-8')).hexdigest()
```

**Hash is unique constraint in database - duplicate inserts fail gracefully**

### Handling Duplicates
```python
try:
    Transaction.insert(conn, transaction_data)
except sqlite3.IntegrityError:
    logger.info(f"Skipping duplicate transaction: {hash}")
```

## Query Methods

### Monthly Summary
```python
summary = MonthlySummary.get_by_month(conn, 2025, 12)
# Returns: {starting_balance, ending_balance, total_income, total_expenses, fees}
```

### Category Totals
```python
transactions = Transaction.get_by_category(conn, category_id)
total = sum(t['amount'] for t in transactions)
```

### Spending Trends
```python
# Get last 6 months of summaries
summaries = MonthlySummary.get_all(conn)
recent = sorted(summaries, key=lambda s: (s['year'], s['month']))[-6:]
```

## Data Types

### Decimal Precision
- All amounts stored as `DECIMAL(10, 2)`
- Python `Decimal` type for accuracy
- Avoid float (precision issues with money)

### UTF-8 Encoding
- All text fields: UTF-8
- Supports Serbian characters: č, ć, š, ž, đ
- Database encoding: `PRAGMA encoding = 'UTF-8'`

### Date Storage
- Store as DATE type: `YYYY-MM-DD`
- Python `datetime.date` object
- SQLite stores as ISO format string

## Migrations

### Initial Schema
Created by `initialize_schema()` on first run.

### Future Migrations
Add migration methods for schema changes:

```python
def migrate_v1_to_v2(conn):
    # Add new column, modify table, etc.
    conn.execute("ALTER TABLE transactions ADD COLUMN notes TEXT")
    conn.commit()
```

Track version in `schema_version` table.

## Error Handling

### Duplicate Transaction
```
IntegrityError: UNIQUE constraint failed: transactions.transaction_hash
Action: Skip insertion, log info (expected behavior)
```

### Foreign Key Violation
```
IntegrityError: FOREIGN KEY constraint failed
Action: Log error, reject transaction
Solution: Ensure account_id and category_id exist
```

### Connection Error
```
Error: Unable to open database file
Action: Retry with backoff
Solution: Check file permissions, disk space
```

## Testing

```bash
pytest tests/test_database.py
```

**Tests use in-memory SQLite (`:memory:`) - no file created**

### Test Cases
- Schema initialization
- Insert/retrieve transactions
- Duplicate prevention
- Foreign key constraints
- Query methods (monthly summary, category totals)
- UTF-8 character handling
- Decimal precision

## Dependencies

- `sqlite3` (Python built-in)

## Logging

Logger name: `database`

**Logged events:**
- Schema initialization (INFO)
- Insert operations (DEBUG)
- Duplicate skipped (INFO)
- Foreign key violations (ERROR)
- Connection errors (ERROR)

## Backup & Restore

### Create Backup
```python
db = DatabaseManager('data/finance_tracker.db')
db.backup('data/backups/finance_tracker_2026-01-01.db')
```

### Restore from Backup
```bash
cp data/backups/finance_tracker_2026-01-01.db data/finance_tracker.db
```

## Performance

### Indexes
Indexes on frequently queried columns:
- `transactions.transaction_date`
- `transactions.category_id`
- `transactions.account_id`

### Query Optimization
- Use parameterized queries (prevents SQL injection, allows caching)
- Fetch only needed columns: `SELECT id, date FROM ...` instead of `SELECT *`
- Use LIMIT when appropriate

### Database Size
Expected growth:
- ~50 transactions/month = 600/year
- ~1 KB per transaction
- Database size: ~1 MB per year

**SQLite handles millions of rows efficiently**

## Security

### SQL Injection Prevention
**ALWAYS use parameterized queries:**

```python
# Good
cursor.execute("SELECT * FROM transactions WHERE date = ?", (date,))

# Bad - NEVER DO THIS
cursor.execute(f"SELECT * FROM transactions WHERE date = '{date}'")
```

### File Permissions
```bash
chmod 600 data/finance_tracker.db
```
Owner read/write only.

### Sensitive Data
- No passwords stored
- Account numbers stored (needed for tracking)
- Transaction descriptions may contain personal info
- Keep backups secure
