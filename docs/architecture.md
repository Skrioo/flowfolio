# Architecture Overview

**Date:** 2026-01-01
**Version:** 1.0

## Project Goals

- Automate monthly bank statement processing from Gmail
- Track spending by category
- Provide visual insights into financial habits
- Build scalable foundation for future enhancements
- Maintain data accuracy and integrity

## Technology Stack

- **Language:** Python 3.10+
- **Database:** SQLite
- **Web Framework:** Flask
- **PDF Processing:** pdfplumber (primary), Tesseract OCR (fallback)
- **Gmail Integration:** Google Gmail API
- **Testing:** pytest, pytest-cov
- **Charts:** Chart.js

## Project Structure

```
finance-tracker/
├── modules/
│   ├── gmail_connector/      # Gmail API integration
│   ├── email_filter/          # Filter monthly statements
│   ├── pdf_downloader/        # Download & organize PDFs
│   ├── pdf_parser/            # Extract transaction data
│   ├── database/              # Data storage layer
│   └── web_app/               # Flask web interface
├── tests/                     # Unit tests for each module
├── docs/                      # Cross-cutting documentation
├── config/                    # Configuration files
├── data/                      # PDFs, database, cache
│   ├── statements/            # Downloaded PDFs by year
│   ├── processed_files.json   # Tracking processed files
│   └── failed_files.json      # Files needing manual review
├── logs/                      # Application logs
├── pipeline.py                # Main orchestration script
└── requirements.txt           # Python dependencies
```

## Design Principles

1. **Modularity:** Each component is independent with clear inputs/outputs
2. **OOP Where Appropriate:** Data models as classes, utilities as functions
3. **Configuration-Driven:** Bank-specific rules in config files, not code
4. **Fail-Safe:** Validation at each step before proceeding
5. **Testability:** Unit tests with mock data for each module
6. **Scalability:** Room for multi-account, multi-user features later

## Module Overview

### 1. Gmail Connector
- Handles OAuth authentication
- Provides authenticated Gmail API connection
- Auto-refreshes expired tokens

### 2. Email Filter
- Searches for monthly bank statement emails
- Filters by sender, subject, date
- Returns email IDs with metadata

### 3. PDF Downloader
- Downloads PDF attachments
- Organizes by year/month
- Idempotent (skips existing files)

### 4. PDF Parser
- Extracts transaction data from PDFs
- Text extraction with OCR fallback
- Validates data accuracy

### 5. Database
- SQLite storage for transactions
- Prevents duplicates
- Provides query methods for reporting

### 6. Web App
- Flask-based local dashboard
- Monthly summaries and category breakdowns
- Chart visualizations

## Configuration Files

- `config/gmail_credentials.json` - OAuth client credentials
- `config/gmail_token.json` - Stored OAuth token
- `config/email_filters.json` - Email search criteria
- `config/download_settings.json` - PDF download settings
- `config/parsing_rules.json` - Bank-specific parsing rules
- `config/database.json` - Database configuration
- `config/webapp_config.json` - Flask app settings

## Key Dependencies

```
google-auth
google-auth-oauthlib
google-auth-httplib2
google-api-python-client
pdfplumber
pytesseract
Pillow
Flask
pytest
pytest-cov
```
