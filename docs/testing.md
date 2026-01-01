# Testing Strategy

## Overview

- **Framework:** pytest
- **Coverage Tool:** pytest-cov
- **Minimum Coverage:** 80% per module
- **Test Location:** `tests/` directory

## Test Structure

```
tests/
├── test_gmail_connector.py
├── test_email_filter.py
├── test_pdf_downloader.py
├── test_pdf_parser.py
├── test_database.py
├── test_web_app.py
├── fixtures/
│   ├── sample_email.json
│   ├── sample_statement.pdf
│   ├── sample_statement_scanned.pdf
│   └── sample_transactions.json
└── conftest.py              # Shared fixtures
```

## Running Tests

### All Tests
```bash
pytest tests/
```

### Specific Module
```bash
pytest tests/test_database.py
```

### With Coverage
```bash
pytest --cov=modules --cov-report=html tests/
```

### View Coverage Report
```bash
open htmlcov/index.html
```

## Test Coverage Requirements

Each module must have:
- **Happy path tests:** Expected behavior works correctly
- **Edge case tests:** Boundary conditions, empty inputs, large datasets
- **Error condition tests:** Failures, invalid inputs, network errors

**Minimum 80% code coverage per module**

## Module-Specific Testing

### Gmail Connector
**Mock:** Gmail API responses
```python
from unittest.mock import Mock, patch

@patch('google.oauth2.credentials.Credentials')
def test_authentication(mock_creds):
    # Test OAuth flow
    pass

def test_token_refresh():
    # Test auto-refresh logic
    pass

def test_connection_failure():
    # Test network error handling
    pass
```

### Email Filter
**Mock:** Email lists from Gmail
```python
def test_filter_by_sender():
    # Test sender filtering
    pass

def test_filter_by_subject():
    # Test subject keyword matching
    pass

def test_multiple_statements_per_month():
    # Test handling duplicates
    pass
```

### PDF Downloader
**Mock:** Gmail attachment API, file I/O
```python
@patch('builtins.open', create=True)
def test_download_pdf(mock_open):
    # Test PDF download
    pass

def test_filename_generation():
    # Test YYYY-MM naming
    pass

def test_skip_existing_file():
    # Test idempotent behavior
    pass
```

### PDF Parser
**Use:** Real sample PDFs in `tests/fixtures/`
```python
def test_parse_text_pdf():
    # Test text extraction
    with open('tests/fixtures/sample_statement.pdf', 'rb') as f:
        transactions = parser.parse(f)
    assert len(transactions) > 0
    pass

def test_parse_scanned_pdf():
    # Test OCR fallback
    pass

def test_validation_failure():
    # Test invalid data detection
    pass

def test_balance_calculation():
    # Test math validation
    pass
```

### Database
**Use:** In-memory SQLite (`:memory:`)
```python
import pytest
from modules.database import DatabaseManager

@pytest.fixture
def db():
    db = DatabaseManager(':memory:')
    db.initialize_schema()
    yield db
    db.close()

def test_insert_transaction(db):
    # Test CRUD operations
    pass

def test_prevent_duplicate(db):
    # Test duplicate detection
    pass

def test_query_monthly_summary(db):
    # Test query methods
    pass

def test_foreign_key_constraint(db):
    # Test referential integrity
    pass
```

### Web App
**Use:** Flask test client
```python
import pytest
from modules.web_app import create_app

@pytest.fixture
def client():
    app = create_app(testing=True)
    with app.test_client() as client:
        yield client

def test_dashboard_route(client):
    response = client.get('/')
    assert response.status_code == 200
    pass

def test_monthly_view(client):
    response = client.get('/month/2025-12')
    assert response.status_code == 200
    pass

def test_error_handling(client):
    response = client.get('/nonexistent')
    assert response.status_code == 404
    pass
```

## Integration Tests

### End-to-End Test
**Location:** `tests/test_integration.py`

**Purpose:** Test complete pipeline with one month

```python
def test_full_pipeline():
    # 1. Mock Gmail authentication
    # 2. Mock email search results
    # 3. Use real sample PDF
    # 4. Parse transactions
    # 5. Insert into test database
    # 6. Query via web app
    # 7. Verify results
    pass
```

## Test Fixtures

### Shared Fixtures (`conftest.py`)
```python
import pytest

@pytest.fixture
def sample_transaction():
    return {
        'date': '2025-12-01',
        'description': 'Grocery Store',
        'amount': -50.00,
        'balance': 1000.00
    }

@pytest.fixture
def mock_gmail_service():
    # Return mock Gmail API service
    pass
```

### Sample Data Files
- `fixtures/sample_email.json` - Mock Gmail API response
- `fixtures/sample_statement.pdf` - Real bank statement (sanitized)
- `fixtures/sample_statement_scanned.pdf` - Scanned PDF for OCR test
- `fixtures/sample_transactions.json` - Transaction fixture data

## Continuous Integration

### GitHub Actions (Future)
```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest --cov=modules tests/
      - name: Check coverage
        run: pytest --cov=modules --cov-fail-under=80 tests/
```

## Testing Best Practices

### Do's
- Write tests before or alongside code (TDD)
- Test one thing per test function
- Use descriptive test names: `test_parse_pdf_with_missing_dates`
- Mock external dependencies (APIs, file I/O)
- Use fixtures for common setup
- Test error conditions, not just success

### Don'ts
- Don't test external libraries (trust pytest, Flask, etc.)
- Don't write tests that depend on each other
- Don't use real Gmail API in tests (mock it)
- Don't commit sensitive data in test fixtures
- Don't skip tests (fix or remove them)

## Test Data Management

### Sanitizing Real Data
When using real bank statements for tests:
1. Replace account numbers with fake ones
2. Change transaction descriptions
3. Randomize amounts
4. Keep structure identical to real PDF

### Creating Mock Data
- Use realistic but fake data
- Cover edge cases: empty months, large amounts, special characters
- Include malformed data for error testing

## Performance Testing

### Not Required for v1.0
- Focus on functional correctness first
- Add performance tests if slowness observed
- Consider `pytest-benchmark` for future use
