# Data Flow & Pipeline

## End-to-End Process

```
1. Gmail Connector → Authenticate with Gmail API
2. Email Filter → Find monthly statement emails
3. PDF Downloader → Download attachments to data/statements/YYYY/
4. PDF Parser → Extract transactions + summary → Validate data
5. Database → Store transactions (skip duplicates)
6. Web App → Query database → Display dashboard
```

## Pipeline Execution

### Manual Trigger
```bash
python pipeline.py --month 2025-12
```
Processes a specific month

### Batch Mode
```bash
python pipeline.py --all
```
Processes all unprocessed emails

### Pipeline Features

- **Logging:** Each step logs success/failure, records processed, errors
- **Idempotent:** Re-running won't create duplicates or break data
- **Partial Failure Handling:** Failed steps logged but don't stop pipeline
- **State Tracking:** `data/processed_files.json` tracks what's been processed

## Module Communication

- Modules return standardized Python objects (e.g., `List[Transaction]`)
- No direct dependencies between modules
- Orchestrated by `pipeline.py` script
- Failed steps logged; pipeline continues with next file

## Language & Format Considerations

### Serbian Latinic Support
- **Transaction descriptions:** UTF-8 encoding for Serbian characters (č, ć, š, ž, đ)
- **Date format:** DD.MM.YYYY (Serbian standard)
- **Number format:** 1.000,50 (thousand separator: dot, decimal separator: comma)
- **Month names:** januar, februar, mart, april, maj, jun, jul, avgust, septembar, oktobar, novembar, decembar

### Parsing Adaptations
- Configure regex patterns for Serbian date formats
- Convert Serbian number format to Python Decimal
- Handle Serbian month names in date parsing
- Store all text in UTF-8 in database

## Data Validation Points

### 1. Email Filter
- Verify attachment exists
- Confirm file is PDF format

### 2. PDF Parser
- Transaction count > 0
- Dates in valid Serbian format (DD.MM.YYYY) and chronological order
- Balance calculations correct (previous balance + amount = new balance)
- Required fields present (date, description, amount)
- Serbian characters properly decoded (UTF-8)

### 3. Database
- Prevent duplicate transactions (using hash)
- Enforce foreign key constraints
- Validate data types
- UTF-8 encoding for Serbian text

### 4. Logging
- Each validation failure logged with specific details
- Failed files added to `data/failed_files.json` for manual review

## Data Objects

### Transaction
```python
class Transaction:
    id: int
    account_id: int
    transaction_date: date
    description: str  # UTF-8 encoded, supports Serbian characters
    amount: Decimal
    balance: Decimal
    category_id: int
    source_file: str
    transaction_hash: str
```

### Account
```python
class Account:
    id: int
    account_number: str
    account_name: str  # UTF-8 encoded
    bank_name: str  # UTF-8 encoded
```

### Category
```python
class Category:
    id: int
    name: str  # UTF-8 encoded (can be in Serbian)
    type: str  # 'income' or 'expense'
```

### MonthlySummary
```python
class MonthlySummary:
    id: int
    account_id: int
    year: int
    month: int
    starting_balance: Decimal
    ending_balance: Decimal
    total_income: Decimal
    total_expenses: Decimal
    fees: Decimal
    source_file: str
```
