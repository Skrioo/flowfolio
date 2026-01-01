# Error Handling Strategy

## Module-Level Error Handling

### Gmail Connector
- **Auth Failure:** Log error, exit gracefully, prompt user to re-authenticate
- **Network Timeout:** Retry 3 times with exponential backoff
- **Token Refresh Failure:** Log error, require manual re-authentication

### Email Filter
- **No Emails Found:** Log warning, return empty list (not fatal)
- **Multiple Statements Per Month:** Log warning, use most recent
- **API Error:** Retry with backoff, log if all retries fail

### PDF Downloader
- **Download Failure:** Log error, continue with next file
- **Disk Space Issues:** Check available space before download
- **File Already Exists:** Skip download, log info (expected behavior)
- **Network Error:** Retry 3 times with backoff

### PDF Parser
- **Text Extraction Failure:** Attempt OCR fallback, log attempt
- **OCR Failure:** Log error, add to `failed_files.json`
- **Validation Failure:** Log specific issues, skip file, add to `failed_files.json`
- **Malformed PDF:** Log error, add to `failed_files.json`

### Database
- **Duplicate Transaction:** Skip insertion, log info (expected behavior)
- **Foreign Key Violation:** Log error, reject transaction
- **Connection Error:** Retry with backoff, log failure
- **Constraint Violation:** Log error with details, reject operation

### Web App
- **Database Query Error:** Display user-friendly error page, log details
- **Missing Data:** Show "no data available" message
- **Server Error:** Log stack trace, show generic error page to user
- **Template Rendering Error:** Log error, fallback to basic error page

## Validation & Data Quality

### Input Validation
- Each module validates inputs before processing
- Type checking for all parameters
- Range validation for dates and amounts

### Parser Validation
- Transaction count > 0
- Dates in chronological order
- Balance calculations correct
- Required fields present (date, description, amount)
- Amounts in valid decimal format

### Database Validation
- Required fields not null
- Foreign keys exist
- No SQL injection (use parameterized queries)
- Data types match schema

### Failed Validations
- Log with specific error message
- Include filename, line number, field name
- Add to `failed_files.json` for manual review

## Recovery Mechanisms

### Retry Logic
- Network operations: 3 retries with exponential backoff (1s, 2s, 4s)
- Database operations: 2 retries with 1s delay
- File I/O: No retry (fail fast)

### Partial Success
- Pipeline continues even if one month/file fails
- Failed files logged separately
- Successful files proceed normally

### State Tracking
- `data/processed_files.json`: Successfully processed files
- `data/failed_files.json`: Files requiring manual intervention
- Check state before processing to avoid duplicates

### Manual Intervention
- Failed files logged with:
  - Filename
  - Error message
  - Timestamp
  - Suggested action
- User can manually fix and re-run specific files

## Error Recovery Examples

### Gmail Authentication Expired
```
Error: Token expired
Action: Run 'python modules/gmail_connector/authenticate.py'
Result: New token saved, retry pipeline
```

### PDF Parsing Failed
```
Error: Could not extract transactions from 2025-12-bank-statement.pdf
Action: Check data/failed_files.json for details
Result: Manually review PDF, adjust parsing rules if needed
```

### Duplicate Transaction
```
Warning: Transaction already exists (hash: abc123...)
Action: None (expected behavior)
Result: Skip insertion, continue processing
```
