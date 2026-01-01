# Database Schema

## Overview

SQLite database with 4 main tables for storing financial data.

**Encoding:** UTF-8 (supports Serbian characters)
**File:** `data/finance_tracker.db`

## Tables

### accounts

Stores bank account information.

```sql
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_number TEXT UNIQUE NOT NULL,
    account_name TEXT NOT NULL,
    bank_name TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Columns:**
- `id` - Auto-incrementing primary key
- `account_number` - Bank account number (unique identifier)
- `account_name` - Account name (e.g., "Tekući račun", "Devizni račun")
- `bank_name` - Bank name (e.g., "Raiffeisen", "UniCredit")
- `created_at` - Timestamp when account was added

**Example:**
```sql
INSERT INTO accounts (account_number, account_name, bank_name)
VALUES ('123-456-789', 'Tekući račun', 'Raiffeisen Bank');
```

---

### categories

Transaction categories for spending analysis.

```sql
CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    type TEXT CHECK(type IN ('income', 'expense')) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Columns:**
- `id` - Auto-incrementing primary key
- `name` - Category name (e.g., "Namirnice", "Režije", "Transport")
- `type` - Category type: 'income' or 'expense'
- `created_at` - Timestamp when category was created

**Pre-populated Categories:**
```sql
-- Expenses
INSERT INTO categories (name, type) VALUES ('Namirnice', 'expense');
INSERT INTO categories (name, type) VALUES ('Režije', 'expense');
INSERT INTO categories (name, type) VALUES ('Transport', 'expense');
INSERT INTO categories (name, type) VALUES ('Restorani', 'expense');
INSERT INTO categories (name, type) VALUES ('Zabava', 'expense');
INSERT INTO categories (name, type) VALUES ('Odeća', 'expense');
INSERT INTO categories (name, type) VALUES ('Zdravstvo', 'expense');
INSERT INTO categories (name, type) VALUES ('Obrazovanje', 'expense');
INSERT INTO categories (name, type) VALUES ('Ostalo', 'expense');
INSERT INTO categories (name, type) VALUES ('Nekategorisano', 'expense');

-- Income
INSERT INTO categories (name, type) VALUES ('Plata', 'income');
INSERT INTO categories (name, type) VALUES ('Prihod', 'income');
```

---

### transactions

Core transaction data from bank statements.

```sql
CREATE TABLE transactions (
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
);
```

**Columns:**
- `id` - Auto-incrementing primary key
- `account_id` - Foreign key to accounts table
- `transaction_date` - Date of transaction (YYYY-MM-DD)
- `description` - Transaction description from bank (UTF-8, supports Serbian)
- `amount` - Transaction amount (negative for expenses, positive for income)
- `balance` - Account balance after transaction
- `category_id` - Foreign key to categories table (nullable)
- `source_file` - PDF filename this transaction came from
- `transaction_hash` - SHA256 hash for duplicate detection (unique)
- `created_at` - Timestamp when record was inserted

**Indexes:**
```sql
CREATE INDEX idx_transactions_date ON transactions(transaction_date);
CREATE INDEX idx_transactions_category ON transactions(category_id);
CREATE INDEX idx_transactions_account ON transactions(account_id);
```

**Transaction Hash:**
```python
# SHA256 of: date|amount|description
hash_input = f"{date}|{amount}|{description}"
transaction_hash = hashlib.sha256(hash_input.encode('utf-8')).hexdigest()
```

**Example:**
```sql
INSERT INTO transactions (
    account_id, transaction_date, description, amount, balance,
    category_id, source_file, transaction_hash
) VALUES (
    1, '2025-12-01', 'MAXI BEOGRAD', -1234.56, 50000.00,
    1, '2025-12-bank-statement.pdf', 'abc123...'
);
```

---

### monthly_summaries

Pre-computed monthly summaries for dashboard performance.

```sql
CREATE TABLE monthly_summaries (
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
);
```

**Columns:**
- `id` - Auto-incrementing primary key
- `account_id` - Foreign key to accounts table
- `year` - Year (e.g., 2025)
- `month` - Month (1-12)
- `starting_balance` - Balance at beginning of month
- `ending_balance` - Balance at end of month
- `total_income` - Sum of positive transactions
- `total_expenses` - Sum of negative transactions (absolute value)
- `fees` - Bank fees for the month
- `source_file` - PDF filename this summary came from
- `created_at` - Timestamp when record was inserted

**Unique Constraint:** One summary per account per month

**Example:**
```sql
INSERT INTO monthly_summaries (
    account_id, year, month, starting_balance, ending_balance,
    total_income, total_expenses, fees, source_file
) VALUES (
    1, 2025, 12, 51234.56, 50000.00,
    0.00, 1234.56, 0.00, '2025-12-bank-statement.pdf'
);
```

## Relationships

```
accounts (1) ──< (N) transactions
accounts (1) ──< (N) monthly_summaries
categories (1) ──< (N) transactions
```

- One account has many transactions
- One account has many monthly summaries
- One category has many transactions
- Foreign keys enforced with `PRAGMA foreign_keys = ON`

## Data Types

### TEXT
- Account names, bank names, descriptions
- UTF-8 encoding for Serbian characters
- No length limit (SQLite stores efficiently)

### INTEGER
- IDs (primary keys, foreign keys)
- Year, month

### DECIMAL(10, 2)
- Amounts, balances
- Stored as TEXT in SQLite, converted to Python Decimal
- Format: Up to 10 digits total, 2 after decimal
- Example: 12345678.90

### DATE
- Transaction dates
- Stored as TEXT in ISO format: YYYY-MM-DD
- SQLite has date functions that work with this format

### TIMESTAMP
- Created timestamps
- Stored as TEXT in ISO format: YYYY-MM-DD HH:MM:SS
- Default: CURRENT_TIMESTAMP

## Constraints

### Primary Keys
- All tables have auto-incrementing integer primary keys

### Unique Constraints
- `accounts.account_number` - No duplicate account numbers
- `categories.name` - No duplicate category names
- `transactions.transaction_hash` - No duplicate transactions
- `monthly_summaries (account_id, year, month)` - One summary per account per month

### Foreign Keys
- `transactions.account_id` → `accounts.id`
- `transactions.category_id` → `categories.id`
- `monthly_summaries.account_id` → `accounts.id`

**Enforcement:**
```sql
PRAGMA foreign_keys = ON;
```

### Check Constraints
- `categories.type IN ('income', 'expense')` - Only valid types

## Initialization

### Schema Creation
```python
from modules.database import DatabaseManager

db = DatabaseManager('data/finance_tracker.db')
db.initialize_schema()
```

Creates all tables, indexes, and populates default categories.

### Database Pragmas
```sql
PRAGMA encoding = 'UTF-8';
PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;  -- Write-Ahead Logging for better concurrency
```

## Queries

### Get Monthly Transactions
```sql
SELECT * FROM transactions
WHERE account_id = ? AND strftime('%Y', transaction_date) = ? AND strftime('%m', transaction_date) = ?
ORDER BY transaction_date ASC;
```

### Get Category Spending
```sql
SELECT c.name, SUM(t.amount) AS total
FROM transactions t
JOIN categories c ON t.category_id = c.id
WHERE c.type = 'expense'
GROUP BY c.name
ORDER BY total DESC;
```

### Get Monthly Summary
```sql
SELECT * FROM monthly_summaries
WHERE account_id = ? AND year = ? AND month = ?;
```

### Get Spending Trend (Last 6 Months)
```sql
SELECT year, month, total_expenses
FROM monthly_summaries
WHERE account_id = ?
ORDER BY year DESC, month DESC
LIMIT 6;
```

## Migrations

### Version Tracking
Create `schema_version` table:

```sql
CREATE TABLE schema_version (
    version INTEGER PRIMARY KEY,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO schema_version (version) VALUES (1);
```

### Future Migrations
When schema changes needed:

```python
def migrate_v1_to_v2(conn):
    conn.execute("ALTER TABLE transactions ADD COLUMN notes TEXT")
    conn.execute("UPDATE schema_version SET version = 2")
    conn.commit()
```

## Backup

### Manual Backup
```bash
cp data/finance_tracker.db data/backups/finance_tracker_$(date +%Y%m%d).db
```

### Programmatic Backup
```python
db = DatabaseManager('data/finance_tracker.db')
db.backup(f'data/backups/finance_tracker_{date.today()}.db')
```

## Performance Considerations

### Indexes
- Queries by date, category, account are indexed (fast)
- Avoid SELECT * when possible (fetch only needed columns)

### Expected Size
- ~600 transactions/year
- ~12 summaries/year
- Database size: ~1 MB/year

**SQLite efficient for this scale**

### Optimization Tips
- Use prepared statements (parameterized queries)
- Batch inserts in transactions for speed
- VACUUM database periodically to reclaim space
