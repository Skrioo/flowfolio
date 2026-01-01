# Logging Configuration

## Logging Framework

- **Library:** Python `logging` module
- **Handler:** RotatingFileHandler
- **Output File:** `logs/finance_tracker.log`
- **Rotation:** 10MB max file size, 5 backup files
- **Console Output:** Interactive runs show INFO and above
- **File Output:** All levels (DEBUG and above)

## Log Levels

### DEBUG
- Used during development
- Detailed information for diagnosing problems
- Example: "Parsing row 15: date=2025-12-01, amount=-50.00"

### INFO
- Pipeline step completion
- Successful operations
- Example: "Downloaded 2025-12-bank-statement.pdf"

### WARNING
- Recoverable errors
- Unexpected but handled situations
- Example: "Multiple statements found for 2025-12, using most recent"

### ERROR
- Operation failures
- Unhandled exceptions
- Example: "Failed to parse 2025-12-bank-statement.pdf: Invalid date format"

## Log Format

```
[%(asctime)s] %(levelname)s [%(name)s] %(message)s
```

**Example:**
```
[2026-01-01 10:30:15] INFO [pdf_downloader] Downloaded 2025-12-bank-statement.pdf
[2026-01-01 10:30:20] ERROR [pdf_parser] Failed to extract text from 2025-11-bank-statement.pdf
[2026-01-01 10:30:20] WARNING [pdf_parser] Attempting OCR fallback for 2025-11-bank-statement.pdf
```

## Module Loggers

Each module creates its own logger:

```python
import logging

logger = logging.getLogger(__name__)
```

### Gmail Connector
- `gmail_connector.authentication` - Auth events
- `gmail_connector.client` - API calls

### Email Filter
- `email_filter.search` - Search operations
- `email_filter.filter` - Filtering logic

### PDF Downloader
- `pdf_downloader.download` - Download operations
- `pdf_downloader.storage` - File management

### PDF Parser
- `pdf_parser.extractor` - Text/OCR extraction
- `pdf_parser.validator` - Data validation

### Database
- `database.manager` - Connection management
- `database.operations` - CRUD operations
- `database.queries` - Query execution

### Web App
- `web_app.routes` - HTTP requests
- `web_app.errors` - Error handling

## Configuration

Create `config/logging.json`:

```json
{
  "version": 1,
  "disable_existing_loggers": false,
  "formatters": {
    "standard": {
      "format": "[%(asctime)s] %(levelname)s [%(name)s] %(message)s",
      "datefmt": "%Y-%m-%d %H:%M:%S"
    }
  },
  "handlers": {
    "file": {
      "class": "logging.handlers.RotatingFileHandler",
      "filename": "logs/finance_tracker.log",
      "maxBytes": 10485760,
      "backupCount": 5,
      "formatter": "standard"
    },
    "console": {
      "class": "logging.StreamHandler",
      "level": "INFO",
      "formatter": "standard"
    }
  },
  "root": {
    "level": "DEBUG",
    "handlers": ["file", "console"]
  }
}
```

## Logging Best Practices

### What to Log

**Always Log:**
- Pipeline step start/completion
- File processing (success/failure)
- Data validation failures
- Authentication events
- Database operations (inserts, updates)
- Errors with stack traces

**Never Log:**
- Sensitive credentials
- OAuth tokens
- Full transaction descriptions (may contain personal info)
- Account numbers

### How to Log

**Good:**
```python
logger.info(f"Downloaded {filename}")
logger.error(f"Failed to parse {filename}: {error}", exc_info=True)
```

**Bad:**
```python
print("Download complete")  # Use logger instead
logger.info("Error")  # Not descriptive enough
```

## Log Rotation

- Files rotate at 10MB
- Keep 5 backup files: `.log.1`, `.log.2`, etc.
- Oldest backup deleted when limit reached
- Manual cleanup not required

## Viewing Logs

**Tail logs in real-time:**
```bash
tail -f logs/finance_tracker.log
```

**View recent errors:**
```bash
grep ERROR logs/finance_tracker.log | tail -20
```

**Search for specific file:**
```bash
grep "2025-12-bank-statement.pdf" logs/finance_tracker.log
```
