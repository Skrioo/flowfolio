# Implementation Plan

## Overview

Step-by-step plan for building the Personal Finance Tracker. Each phase builds on the previous one, with testing and documentation at every step.

## Current Status

- ✅ **Phase 1:** Foundation - COMPLETE (27 tests passing)
- ✅ **Phase 2:** Data Collection - COMPLETE (32 tests passing, OAuth working)
- ✅ **Phase 3:** Data Processing - COMPLETE (83 tests passing, 100% validation accuracy)
- ⏳ **Phase 4:** Pipeline Orchestration - IN PROGRESS (Smoke tests complete: 3/3 passing)
- ⏹️ **Phase 5:** Web Dashboard - NOT STARTED
- ⏹️ **Phase 6:** Polish & Testing - NOT STARTED

## Phase 1: Foundation

**Goal:** Set up project structure and database

### Tasks
1. Initialize project directory structure
2. Create `requirements.txt` with all dependencies
3. Set up virtual environment
4. Initialize git repository
5. Create `.gitignore` (include `config/`, `data/`, `logs/`, `*.pyc`, etc.)
6. Implement Database module
7. Write database unit tests
8. Document: `modules/database/README.md`, `modules/database/SCHEMA.md`

**Deliverables:**
- Working database with schema
- All tables created
- Unit tests passing (>80% coverage)
- Documentation complete

---

## Phase 2: Data Collection

**Goal:** Connect to Gmail and download PDFs

### Tasks
1. Implement Gmail Connector module
2. Set up OAuth credentials (Google Cloud Console)
3. Test authentication flow
4. Write Gmail Connector tests (mock API)
5. Document: `modules/gmail_connector/README.md`

6. Implement Email Filter module
7. Create `config/email_filters.json`
8. Write Email Filter tests
9. Document: `modules/email_filter/README.md`

10. Implement PDF Downloader module
11. Create `config/download_settings.json`
12. Write PDF Downloader tests (mock downloads)
13. Document: `modules/pdf_downloader/README.md`

**Deliverables:**
- Gmail authentication working
- Email filtering functional
- PDFs downloading and organized by month/year
- All tests passing
- Documentation complete

---

## Phase 3: Data Processing

**Goal:** Extract transaction data from PDFs

### Tasks
1. **Manually download one bank statement PDF** (user provides)
2. Place in `tests/fixtures/` as `sample_statement.pdf`
3. Sanitize sensitive data (account numbers, descriptions)

4. Implement PDF Parser module (iterative approach):
   - Start with `TextExtractor` using pdfplumber
   - Test with real PDF
   - Adjust parsing logic based on PDF structure
   - Create `config/parsing_rules.json` for your bank
   - Implement validation logic
   - Add OCR fallback (Tesseract)
   - Refine until >95% accuracy

5. Write PDF Parser tests
6. Document: `modules/pdf_parser/README.md`

**Deliverables:**
- PDF Parser extracts transactions accurately from your bank's format
- Validation catches errors
- OCR fallback functional
- Tests passing with sample PDF
- Documentation complete

---

## Phase 4: Pipeline Orchestration

**Goal:** Connect all modules into working pipeline

### Tasks
1. Create `pipeline.py` script:
   - Argument parsing (`--month`, `--all`)
   - Module orchestration
   - Error handling
   - State tracking (`processed_files.json`, `failed_files.json`)

2. Set up logging configuration:
   - Create `config/logging.json`
   - Configure rotating file handler
   - Test log output

3. Integration testing:
   - Run complete pipeline with one month
   - Verify data in database
   - Check logs for errors
   - Validate idempotency (re-run same month)

4. Document: Update `docs/data-flow.md` with actual usage

**Deliverables:**
- Working end-to-end pipeline
- Logging operational
- State tracking functional
- Integration test passing
- Documentation updated

---

## Phase 5: Web Dashboard

**Goal:** Build Flask web interface for viewing data

### Tasks
1. Implement Web App module:
   - Flask app setup
   - Database query methods
   - Route handlers (`/`, `/month/<YYYY-MM>`, `/categories`, `/transactions`)

2. Create HTML templates:
   - Base template with navigation
   - Dashboard (monthly summary)
   - Monthly view (transactions list)
   - Category breakdown (with charts)

3. Add Chart.js visualizations:
   - Pie chart for category spending
   - Bar chart for monthly trends

4. Implement CSS styling:
   - Responsive design
   - Clean, readable layout

5. Write Web App tests (Flask test client)
6. Document: `modules/web_app/README.md`

**Deliverables:**
- Functional web dashboard on localhost:5000
- All routes working
- Charts displaying correctly
- Tests passing
- Documentation complete

---

## Phase 6: Polish & Testing

**Goal:** Final refinements and complete testing

### Tasks
1. Complete all module documentation
2. Run full test suite: `pytest --cov=modules tests/`
3. Verify >80% coverage for all modules
4. User acceptance testing:
   - Process multiple months
   - Verify data accuracy
   - Test error scenarios
   - Check dashboard usability

5. Create README.md for project root:
   - Installation instructions
   - Quick start guide
   - Usage examples
   - Troubleshooting

6. Security checklist review (see `docs/security.md`)

**Deliverables:**
- All documentation complete
- All tests passing with >80% coverage
- Production-ready application
- User guide available

---

## Timeline Notes

- Each phase builds on previous phases
- Don't move to next phase until current tests pass
- Documentation must be updated before phase completion
- Iterate on PDF Parser until accurate (may take multiple attempts)

## Success Criteria

- [ ] All modules implemented and tested
- [ ] >80% test coverage across all modules
- [ ] Complete documentation for all modules
- [ ] Working end-to-end pipeline
- [ ] Functional web dashboard
- [ ] Security checklist complete
- [ ] No data loss or duplicates
- [ ] Errors logged and recoverable

## Post-Launch (Future Enhancements)

Not part of initial implementation, but ready for future:
- Manual transaction editing in UI
- Budget tracking
- Multi-account support
- Advanced categorization rules
- Data export (CSV, Excel)
- Email notifications
- Cloud deployment option
