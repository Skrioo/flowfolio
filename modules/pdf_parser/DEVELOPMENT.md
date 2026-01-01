# PDF Parser Development Log

**Statement File:** `2025-07-bank-statement.pdf` (July 2025)
**Development Start:** 2026-01-01
**Statement Period:** July 2025

---

## Statement Structure

### Transaction Table Columns (Left to Right)

| # | Column Name | Serbian | Purpose | Action |
|---|-------------|---------|---------|--------|
| 1 | Index Number | Rb. | Row number | **Skip** |
| 2 | Description | Opis | Transaction description | **Parse** |
| 3 | Booking Date | Dat.Knjiženja | When transaction was booked | **Parse (PRIMARY)** |
| 4 | Value Date | Dat. valute | Transaction value date | **Skip** |
| 5 | Expense | Isplata | Money out (negative) | **Parse** |
| 6 | Income | Uplata | Money in (positive) | **Parse** |
| 7 | Balance | Stanje | Account balance after transaction | **Parse & Validate** |

### Table End Marker: "Novo stanje" Summary Row

**Detection Rules:**
1. Text contains "Novo stanje"
2. Date is last day of statement month (e.g., 31.07.2025)

**Final Row Structure:**
```
Novo stanje
[No Rb.] | [Empty] | 31.07.2025 | 31.07.2025 | 220.699,18 | 220.000,00 | 120,00
                     Last day      Last day     Total       Total       Final
                     of month      of month     Expenses    Income      Balance
```

**Parser Action:**
- Parse summary row → save to `monthly_summaries` table
- Stop parsing after this row
- Everything after is ignored (credit card, loans, etc.)

**If "Novo stanje" NOT found:**
- Flag for manual review
- Cannot validate totals
- May indicate PDF format change

---

## Validation Strategy

### Level 1: Row-by-Row Balance
```python
for each transaction:
    expected = previous_balance + income - expense
    assert transaction.balance == expected
```

### Level 2: Monthly Totals (from "Novo stanje")
```python
parsed_expenses = sum(abs(t.amount) for t in transactions if t.amount < 0)
parsed_income = sum(t.amount for t in transactions if t.amount > 0)

assert parsed_expenses == summary.total_expenses  # 220.699,18
assert parsed_income == summary.total_income      # 220.000,00
```

### Level 3: Final Balance
```python
assert last_transaction.balance == summary.ending_balance  # 120,00
```

---

## Finalized Decisions

### Q1: "Novo stanje" Detection
✅ **Two conditions:**
1. Text "Novo stanje" present
2. Date = last day of month

**NO** large value checks - month could have zero activity

### Q2: Summary Row Storage
✅ **Save to `monthly_summaries` table**
- NOT as a transaction
- Fields: year, month, starting_balance, ending_balance, total_income, total_expenses, fees
- Used for validation AND statistics

### Q3: Missing "Novo stanje"
✅ **Flag for manual review**
- Add to `failed_files.json`
- Log error with details
- Cannot proceed without validation totals

---

## Format Specifications

### Serbian Date Format
```
Format:  DD.MM.YYYY
Example: 31.07.2025
Python:  datetime.date(2025, 7, 31)
Pattern: \d{2}\.\d{2}\.\d{4}
```

### Serbian Number Format
```
Thousand separator: . (dot)
Decimal separator:  , (comma)

Examples:
  220.699,18  → Decimal('220699.18')
  220.000,00  → Decimal('220000.00')
  120,00      → Decimal('120.00')

Pattern: \d{1,3}(?:\.\d{3})*,\d{2}
```

### Amount Conversion
```python
# Isplata (expense) → negative
if expense > 0 and income == 0:
    amount = -Decimal(expense)

# Uplata (income) → positive
elif income > 0 and expense == 0:
    amount = +Decimal(income)
```

---

## Known Values (July 2025 Statement)

**From "Novo stanje" row:**
- Total Expenses (Isplata): 220.699,18
- Total Income (Uplata): 220.000,00
- Final Balance (Stanje): 120,00
- Summary Date: 31.07.2025

**Derived:**
- Starting Balance: 120,00 + 220.699,18 - 220.000,00 = **819,18**
- Net Change: 220.000,00 - 220.699,18 = **-699,18**
- Transaction Count: **48 transactions**

---

## Development Phases

### Phase 1: Text Extraction ✅
- [x] Install pdfplumber
- [x] Extract raw text
- [x] Find "Novo stanje" marker
- [x] Extract summary row values

### Phase 2: Format Parsers ✅
- [x] `parse_serbian_date()`
- [x] `parse_serbian_number()`
- [x] Test with known values

### Phase 3: Transaction Parsing ✅
- [x] Detect transaction rows
- [x] Parse all columns
- [x] Stop at "Novo stanje"
- [x] Extract summary data

### Phase 4: Validation ✅
- [x] Row-by-row balance check
- [x] Total expenses = 220.699,18
- [x] Total income = 220.000,00
- [x] Final balance = 120,00

---

## Database Integration

### Transactions Table
```python
for transaction in parsed_transactions:
    Transaction.insert(conn, {
        'account_id': account_id,
        'transaction_date': transaction.booking_date,
        'description': transaction.description,
        'amount': transaction.amount,  # negative or positive
        'balance': transaction.balance,
        'category_id': None,  # No categories in PDF
        'source_file': '2025-07-bank-statement.pdf'
    })
```

### Monthly Summary Table
```python
MonthlySummary.insert(conn, {
    'account_id': account_id,
    'year': 2025,
    'month': 7,
    'starting_balance': Decimal('819.18'),
    'ending_balance': Decimal('120.00'),
    'total_income': Decimal('220000.00'),
    'total_expenses': Decimal('220699.18'),
    'fees': Decimal('0.00'),  # Or parse if present
    'source_file': '2025-07-bank-statement.pdf'
})
```

---

## Iteration Log

### Iteration 0: Planning ✓
**Date:** 2026-01-01

**Completed:**
- Statement renamed and organized
- Guidelines finalized
- Validation strategy defined
- Known values documented

**Next:** Extract raw text

---

### Iteration 1: Implementation ✓
**Date:** 2026-01-01
**Goal:** Build complete PDF parser with validation

**Completed:**
1. **Serbian Format Parsers** (`serbian_formats.py`):
   - Date parser with DD.MM.YYYY format
   - Number parser with dot/comma separators
   - Format validators (date and number)
   - 24 unit tests (all passing)

2. **PDF Parser** (`pdf_parser.py`):
   - Table extraction with pdfplumber
   - Single-cell row splitting (regex-based)
   - Transaction row parsing
   - "Novo stanje" detection (table + text fallback)
   - Column identification using regex patterns
   - Business rule validation (expense/income exclusivity)

3. **Validation Results**:
   - ✅ 48 transactions parsed from July 2025 statement
   - ✅ Total Expenses: 220,699.18 RSD (100% accurate)
   - ✅ Total Income: 220,000.00 RSD (100% accurate)
   - ✅ Final Balance: 120.00 RSD (100% accurate)
   - ✅ All 83 tests passing (24 new + 59 existing)

**Challenges Solved:**
- PDF table extraction returns single-cell rows → solved with regex splitting
- Dates confused with numbers → solved with pattern-based filtering
- "Novo stanje" on separate lines → solved with multi-line text parsing
- Column detection without fixed positions → solved with regex patterns

**Files Created:**
- `modules/pdf_parser/serbian_formats.py`
- `modules/pdf_parser/pdf_parser.py`
- `tests/test_serbian_formats.py`

**Commit:** `0706ee1` - Phase 3 Complete

---

## Success Criteria

- [x] Guidelines finalized
- [x] Validation strategy defined
- [x] Parse all transactions (48 found)
- [x] Validate totals against "Novo stanje" (100% accurate)
- [ ] Save to database successfully (Phase 4)
- [x] All tests passing (83/83)
- [ ] Ready for pipeline integration (Phase 4)

---

## Notes

- "Novo stanje" = natural table end
- Summary data → monthly_summaries table
- Transactions → transactions table
- No categories (not in PDF)
- Simple detection: text + end-of-month date
