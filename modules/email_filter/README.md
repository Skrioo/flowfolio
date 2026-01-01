# Email Filter Module

## Purpose

Search Gmail for monthly bank statement emails and filter based on configurable criteria.

## Key Classes

### `EmailFilter`
Searches and filters emails to find bank statements.

**Methods:**
- `search(service, date_range=None)` - Search for statement emails
- `filter_by_month(emails)` - Group emails by month, select one per month
- `get_email_metadata(email_id)` - Extract date, subject, attachment info

## Configuration

### `config/email_filters.json`

```json
{
  "sender": "noreply@yourbank.rs",
  "subject_keywords": [
    "mesečni izvod",
    "izvod računa",
    "monthly statement"
  ],
  "attachment_extension": ".pdf",
  "one_per_month": true
}
```

**Customize for your bank's email format**

## Usage

```python
from modules.email_filter import EmailFilter

# Initialize filter
filter = EmailFilter(config_path='config/email_filters.json')

# Search for statement emails
emails = filter.search(gmail_service, date_range=('2025-01-01', '2025-12-31'))

# Returns list of email IDs with metadata
# [
#   {'id': '123', 'date': '2025-12-01', 'subject': 'Mesečni izvod...', 'has_pdf': True},
#   ...
# ]
```

## Search Logic

### Gmail Query Construction
```
from:noreply@yourbank.rs subject:"mesečni izvod" has:attachment filename:pdf
```

### Filtering Rules
1. **Sender match:** Email from configured sender
2. **Subject match:** Contains one of the keywords
3. **Has attachment:** PDF attachment present
4. **One per month:** If multiple found, use most recent

## Multiple Statements Per Month

If multiple statements found for same month:
- **Default:** Use most recent email
- **Log warning:** "Multiple statements for YYYY-MM, using most recent"
- **Alternative:** Configure to skip month and flag for manual review

## Error Handling

### No Emails Found
```
Warning: No emails found matching criteria
Action: Return empty list (not fatal)
Solution: Check email_filters.json configuration
```

### Multiple Statements
```
Warning: Found 3 statements for 2025-12, using most recent
Action: Use email with latest date
```

### API Error
```
Error: Gmail API search failed
Action: Retry 3 times with backoff
Solution: Check network connection, API quotas
```

## Testing

```bash
pytest tests/test_email_filter.py
```

**Tests use mocked Gmail API responses**

### Test Cases
- Filter by sender
- Filter by subject keywords
- Handle multiple statements per month
- No attachments found
- Empty search results

## Dependencies

- Gmail API service (from `gmail_connector`)

## Logging

Logger name: `email_filter`

**Logged events:**
- Search queries (INFO)
- Emails found count (INFO)
- Multiple statements per month (WARNING)
- No emails found (WARNING)
- API errors (ERROR)

## Tips

### Finding Your Bank's Email Format

1. Open Gmail, search for bank statements
2. Note sender address: `From: noreply@yourbank.rs`
3. Note subject keywords: "Mesečni izvod" or "Izvod računa"
4. Update `config/email_filters.json` accordingly

### Testing Your Configuration

```python
# Quick test to see what emails match
from modules.email_filter import EmailFilter
from modules.gmail_connector import GmailClient

client = GmailClient()
service = client.get_service()
filter = EmailFilter()

emails = filter.search(service, date_range=('2025-01-01', '2025-01-31'))
print(f"Found {len(emails)} emails for January 2025")
```
