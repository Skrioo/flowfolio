# Smoke Tests

Quick integration tests to verify each module works with real data before building the full pipeline.

## Prerequisites

1. **Google Cloud Project Setup**
   - Gmail API enabled ✓ (confirmed by user)
   - OAuth credentials downloaded

2. **OAuth Credentials**
   - Download OAuth client credentials from Google Cloud Console
   - Save as: `config/gmail_credentials.json`

## Running Tests

### Option 1: Run All Tests
```bash
cd /mnt/f/Flowfolio
python3 smoke_tests/00_run_all_tests.py
```

### Option 2: Run Individual Tests
```bash
# Test 1: Gmail Connection
python3 smoke_tests/01_test_gmail.py

# Test 2: Email Filter
python3 smoke_tests/02_test_email_filter.py

# Test 3: PDF Downloader
python3 smoke_tests/03_test_pdf_download.py
```

## What Each Test Does

### Test 1: Gmail Connection
- Verifies OAuth credentials are set up correctly
- Tests Gmail API connection
- Fetches last 10 emails to confirm access
- **First-time run will open browser for OAuth authorization**

### Test 2: Email Filter
- Connects to Gmail
- Fetches recent emails
- Tests email filter patterns
- Shows matched bank statement emails
- Helps you adjust filter patterns if needed

### Test 3: PDF Downloader
- Finds bank statement emails with PDF attachments
- Downloads one test PDF
- Verifies file is saved correctly
- Confirms file is readable

## Expected Results

✅ **All tests pass**: Ready to build pipeline
⚠️ **Test failures**: Fix configuration issues first

## Configuration Files

### config/gmail_credentials.json
Download from Google Cloud Console:
1. Go to https://console.cloud.google.com
2. Select your project
3. APIs & Services > Credentials
4. Create OAuth 2.0 Client ID (Desktop app)
5. Download JSON and save as `config/gmail_credentials.json`

### config/email_filters.json (optional)
Customize email filter patterns:
```json
{
  "sender_patterns": ["*@yourbank.rs"],
  "subject_patterns": ["*izvod*", "*statement*"]
}
```

### config/download_settings.json (optional)
Customize download settings:
```json
{
  "save_directory": "data/statements",
  "filename_pattern": "{year}/{year}-{month:02d}-bank-statement.pdf",
  "overwrite_existing": false
}
```

## Next Steps

After all smoke tests pass:
1. Build `pipeline.py` for full orchestration
2. Add database integration
3. Run end-to-end integration tests
