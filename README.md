# Personal Finance Tracker

Automated personal finance tracking application that extracts transaction data from Serbian bank statement PDFs received via Gmail, stores data locally, and provides a web dashboard for insights.

## Features

- Automatic Gmail integration for monthly bank statements
- PDF parsing with Serbian language support (Latinic)
- Transaction categorization and spending analysis
- Local SQLite database storage
- Web dashboard with visualizations
- Privacy-focused (all data stored locally)

## Requirements

- Python 3.10+
- Tesseract OCR (for scanned PDFs)
- Gmail API credentials

## Installation

1. Clone the repository:
```bash
git clone git@github.com:Skrioo/flowfolio.git
cd flowfolio
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up Gmail API:
   - Follow instructions in `modules/gmail_connector/README.md`
   - Place credentials in `config/gmail_credentials.json`

5. Initialize database:
```bash
python -c "from modules.database import DatabaseManager; DatabaseManager('data/finance_tracker.db').initialize_schema()"
```

## Usage

### Process Monthly Statements

```bash
# Process specific month
python pipeline.py --month 2025-12

# Process all unprocessed statements
python pipeline.py --all
```

### Start Web Dashboard

```bash
python -m modules.web_app.app
```

Open browser to: `http://127.0.0.1:5000`

## Project Structure

```
flowfolio/
├── modules/            # Application modules
├── tests/              # Unit tests
├── docs/               # Documentation
├── config/             # Configuration files
├── data/               # Database and PDFs
├── logs/               # Application logs
└── pipeline.py         # Main orchestration script
```

## Documentation

- [Architecture](docs/architecture.md) - Project overview and design
- [Implementation Plan](docs/implementation-plan.md) - Development phases
- [Data Flow](docs/data-flow.md) - Pipeline and data processing
- [Error Handling](docs/error-handling.md) - Error management strategy
- [Security](docs/security.md) - Security considerations
- [Testing](docs/testing.md) - Testing strategy

## Development

### Run Tests

```bash
pytest tests/
```

### Run Tests with Coverage

```bash
pytest --cov=modules --cov-report=html tests/
```

### View Coverage Report

```bash
open htmlcov/index.html
```

## Serbian Language Support

This application is designed for Serbian bank statements with:
- Date format: DD.MM.YYYY
- Number format: 1.000,50 (dot for thousands, comma for decimal)
- UTF-8 encoding for Serbian characters (č, ć, š, ž, đ)
- Serbian month names (januar, februar, mart, etc.)

## License

Personal use project

## Version

Current: Phase 3 Complete - Ready for Phase 4 (Pipeline Integration)
