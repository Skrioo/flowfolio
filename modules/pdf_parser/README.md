# PDF Parser Module

## Purpose

Extract transaction data from Serbian bank statement PDFs with validation.

## Key Classes

### `PDFParser`
Orchestrates extraction process.

**Methods:**
- `parse(pdf_path)` - Extract transactions and summary from PDF
- `validate(data)` - Validate extracted data quality

### `TextExtractor`
Text-based extraction using pdfplumber.

**Methods:**
- `extract_text(pdf_path)` - Get text content from PDF
- `parse_transactions(text)` - Extract transaction table
- `parse_summary(text)` - Extract account summary

### `OCRExtractor`
OCR fallback for scanned PDFs using Tesseract.

**Methods:**
- `extract_text_ocr(pdf_path)` - OCR text from PDF images
- `parse_transactions(text)` - Same parsing as TextExtractor

### `TransactionValidator`
Data quality and accuracy checks.

**Methods:**
- `validate_transactions(transactions)` - Check transaction data
- `validate_balance_math(transactions)` - Verify balance calculations
- `validate_dates(transactions)` - Check date format and order

## Configuration

### `config/parsing_rules.json`

```json
{
  "bank_name": "Your Bank Name",
  "language": "sr-Latn",
  "date_format": "DD.MM.YYYY",
  "number_format": {
    "thousand_separator": ".",
    "decimal_separator": ","
  },
  "patterns": {
    "date": "\\d{2}\\.\\d{2}\\.\\d{4}",
    "amount": "-?\\d{1,3}(?:\\.\\d{3})*,\\d{2}",
    "transaction_row": "^(\\d{2}\\.\\d{2}\\.\\d{4})\\s+(.+?)\\s+(-?[\\d.,]+)\\s+([\\d.,]+)$"
  },
  "table_columns": {
    "date": 0,
    "description": 1,
    "amount": 2,
    "balance": 3
  },
  "summary_patterns": {
    "starting_balance": "Početno stanje:\\s*([\\d.,]+)",
    "ending_balance": "Završno stanje:\\s*([\\d.,]+)",
    "fees": "Naknada:\\s*([\\d.,]+)"
  },
  "category_keywords": {
    "groceries": ["maxi", "idea", "mercator", "shopping"],
    "utilities": ["eps", "beogradske", "telekom", "mts"],
    "transport": ["parking", "gorivo", "autoput"],
    "dining": ["restoran", "kafić", "picerija"]
  }
}
```

**Note:** Adapt patterns based on your specific bank's PDF format

## Serbian Language Support

### Date Format
- **Serbian standard:** DD.MM.YYYY
- **Example:** 15.12.2025
- **Parsing:** `datetime.strptime(date_str, '%d.%m.%Y')`

### Number Format
- **Format:** 1.000,50 (thousand: dot, decimal: comma)
- **Example:** -1.234,56
- **Conversion:**
```python
def parse_serbian_number(num_str):
    # Remove thousand separators, replace decimal comma
    num_str = num_str.replace('.', '').replace(',', '.')
    return Decimal(num_str)
```

### Character Encoding
- **Encoding:** UTF-8
- **Characters:** č, ć, š, ž, đ, Č, Ć, Š, Ž, Đ
- **Ensure:** `pdfplumber` uses UTF-8 encoding

### Month Names
```python
SERBIAN_MONTHS = {
    'januar': 1, 'februar': 2, 'mart': 3, 'april': 4,
    'maj': 5, 'jun': 6, 'jul': 7, 'avgust': 8,
    'septembar': 9, 'oktobar': 10, 'novembar': 11, 'decembar': 12
}
```

## Usage

```python
from modules.pdf_parser import PDFParser

# Initialize parser
parser = PDFParser()

# Parse PDF
pdf_path = 'data/statements/2025/2025-12-bank-statement.pdf'
result = parser.parse(pdf_path)

# Result structure:
# {
#   'transactions': [
#     {
#       'date': date(2025, 12, 1),
#       'description': 'MAXI BEOGRAD',
#       'amount': Decimal('-1234.56'),
#       'balance': Decimal('50000.00'),
#       'category': 'groceries'
#     },
#     ...
#   ],
#   'summary': {
#     'starting_balance': Decimal('51234.56'),
#     'ending_balance': Decimal('50000.00'),
#     'total_income': Decimal('0.00'),
#     'total_expenses': Decimal('1234.56'),
#     'fees': Decimal('0.00')
#   }
# }
```

## Validation Rules

### Transaction Validation
- **Count:** At least 1 transaction
- **Required fields:** date, description, amount
- **Date format:** DD.MM.YYYY
- **Date order:** Chronological (earliest to latest)
- **Amount format:** Valid decimal number
- **Balance math:** previous_balance + amount = new_balance (±0.01 tolerance)

### Summary Validation
- **Starting balance:** Matches first transaction's previous balance
- **Ending balance:** Matches last transaction's balance
- **Math check:** starting + income - expenses - fees = ending (±0.01 tolerance)

### Validation Failure Actions
- Log specific error with line/transaction number
- Add PDF to `data/failed_files.json`
- Return None (skip this month)

## Extraction Strategy

### 1. Try Text Extraction (pdfplumber)
```python
with pdfplumber.open(pdf_path) as pdf:
    text = ''.join(page.extract_text() for page in pdf.pages)
```

### 2. Fallback to OCR (Tesseract)
```python
if not transactions or len(transactions) == 0:
    logger.warning(f"Text extraction failed, trying OCR for {pdf_path}")
    text = extract_with_ocr(pdf_path)
```

### 3. Parse Table Structure
- Identify transaction table boundaries
- Extract rows using regex
- Parse each column

### 4. Extract Summary
- Search for keywords: "Početno stanje", "Završno stanje"
- Extract amounts using regex

## Error Handling

### Text Extraction Failure
```
Warning: No text extracted from PDF
Action: Attempt OCR
```

### OCR Failure
```
Error: OCR failed for 2025-12-bank-statement.pdf
Action: Add to failed_files.json
Solution: Manual review, possibly improve OCR settings
```

### Validation Failure
```
Error: Balance validation failed - expected 50000.00, got 49999.50
Action: Log details, add to failed_files.json
Solution: Check PDF format, adjust parsing rules
```

### Unsupported Format
```
Error: PDF format not recognized
Action: Add to failed_files.json
Solution: Create new parsing rules for this bank's format
```

## Testing

```bash
pytest tests/test_pdf_parser.py
```

### Test PDFs Required
- `tests/fixtures/sample_statement.pdf` - Text-based PDF
- `tests/fixtures/sample_statement_scanned.pdf` - Image PDF for OCR
- `tests/fixtures/sample_statement_malformed.pdf` - Error testing

**Sanitize test PDFs:** Remove real account numbers and names!

### Test Cases
- Parse text-based PDF
- Parse scanned PDF with OCR
- Validate transaction count
- Validate date format and order
- Validate balance calculations
- Handle missing data
- Serbian number format conversion
- UTF-8 character handling

## Dependencies

- `pdfplumber` - Text extraction
- `pytesseract` - OCR
- `Pillow` - Image processing for OCR
- `pdf2image` - Convert PDF pages to images for OCR

## Logging

Logger name: `pdf_parser`

**Logged events:**
- Parsing start (INFO)
- Extraction method used (INFO: text or OCR)
- Transaction count extracted (INFO)
- Validation success (INFO)
- Validation failures (ERROR with details)
- OCR fallback attempts (WARNING)

## Iterative Development

### Initial Setup with Real PDF
1. Manually download one bank statement PDF
2. Place in `tests/fixtures/sample_statement.pdf`
3. Sanitize sensitive data
4. Run parser, observe output
5. Adjust regex patterns in `parsing_rules.json`
6. Repeat until >95% accuracy

### Debugging Tips
```python
# Enable debug logging to see extracted text
import logging
logging.basicConfig(level=logging.DEBUG)

# Print raw extracted text
parser = PDFParser()
text = parser.text_extractor.extract_text('path/to/pdf')
print(text)

# Test regex patterns
import re
pattern = r'\d{2}\.\d{2}\.\d{4}'
matches = re.findall(pattern, text)
print(matches)
```

## Performance

- **Text extraction:** ~1-2 seconds per PDF
- **OCR extraction:** ~10-30 seconds per PDF (slower)
- **Validation:** <1 second

**Tip:** Use text extraction when possible for speed.
