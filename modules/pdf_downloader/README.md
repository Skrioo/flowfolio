# PDF Downloader Module

## Purpose

Download PDF attachments from Gmail emails and organize them by year/month.

## Key Classes

### `PDFDownloader`
Handles downloading and file organization.

**Methods:**
- `download(service, email_id, output_path)` - Download PDF from email
- `generate_filename(date)` - Create YYYY-MM-bank-statement.pdf filename
- `is_already_downloaded(filepath)` - Check if file exists (idempotency)
- `organize_by_year(filepath)` - Move to data/statements/YYYY/ directory

## Configuration

### `config/download_settings.json`

```json
{
  "output_directory": "data/statements",
  "naming_pattern": "{year}-{month:02d}-bank-statement.pdf",
  "organize_by_year": true,
  "skip_existing": true
}
```

## Usage

```python
from modules.pdf_downloader import PDFDownloader

# Initialize downloader
downloader = PDFDownloader()

# Download single email's PDF
email_id = '12345'
email_date = '2025-12-01'

filepath = downloader.download(gmail_service, email_id, email_date)
# Returns: 'data/statements/2025/2025-12-bank-statement.pdf'
```

## File Organization

### Directory Structure
```
data/
└── statements/
    ├── 2024/
    │   ├── 2024-01-bank-statement.pdf
    │   ├── 2024-02-bank-statement.pdf
    │   └── ...
    └── 2025/
        ├── 2025-01-bank-statement.pdf
        ├── 2025-02-bank-statement.pdf
        └── ...
```

### Filename Format
- Pattern: `YYYY-MM-bank-statement.pdf`
- Example: `2025-12-bank-statement.pdf`
- Based on email date, not download date

## Idempotency

**Skip existing files:**
```python
if downloader.is_already_downloaded(filepath):
    logger.info(f"Skipping {filepath} - already exists")
    return filepath
```

Re-running pipeline won't re-download existing PDFs.

## Error Handling

### Download Failure
```
Error: Failed to download attachment from email 12345
Action: Log error, continue with next email
Solution: Check Gmail API quotas, network connection
```

### Disk Space
```
Error: Insufficient disk space
Action: Check available space before download
Solution: Free up disk space or change output_directory
```

### File Already Exists
```
Info: Skipping 2025-12-bank-statement.pdf - already downloaded
Action: Return existing filepath
```

## Testing

```bash
pytest tests/test_pdf_downloader.py
```

**Tests mock Gmail API and file I/O - no real downloads**

### Test Cases
- Download PDF successfully
- Generate correct filename
- Skip existing files
- Handle download failure
- Organize by year directory

## Dependencies

- Gmail API service (from `gmail_connector`)

## Logging

Logger name: `pdf_downloader`

**Logged events:**
- Download start (INFO)
- Download complete with filepath (INFO)
- Skipped existing file (INFO)
- Download failure (ERROR)
- Disk space warning (WARNING)

## File Permissions

Downloaded PDFs:
- Permissions: `644` (owner read/write, others read)
- Owner: Current user
- Location: `data/statements/YYYY/`

## Manual Downloads

If automatic download fails, manually download PDFs:

1. Open Gmail
2. Find bank statement email
3. Download PDF attachment
4. Rename to: `YYYY-MM-bank-statement.pdf`
5. Place in: `data/statements/YYYY/`
6. Pipeline will skip re-downloading and process the file

## Tips

### Batch Download All Months
```python
from modules.email_filter import EmailFilter
from modules.pdf_downloader import PDFDownloader

filter = EmailFilter()
downloader = PDFDownloader()

emails = filter.search(gmail_service)
for email in emails:
    downloader.download(gmail_service, email['id'], email['date'])
```

### Verify Downloads
```bash
ls -lh data/statements/2025/
# Should show one PDF per month
```
