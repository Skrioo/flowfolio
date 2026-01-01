# Web App Module

## Purpose

Flask-based local web dashboard for visualizing financial data.

## Key Components

### `FlaskApp`
Main Flask application setup.

**Methods:**
- `create_app(config)` - Initialize Flask app with configuration
- `register_routes()` - Register all URL routes
- `run(host, port)` - Start development server

### `DashboardController`
Handles route logic and data queries.

**Routes:**
- `/` - Dashboard home (current month summary)
- `/month/<YYYY-MM>` - Specific month view
- `/categories` - Category breakdown
- `/transactions` - Transaction list with filters

## Configuration

### `config/webapp_config.json`

```json
{
  "host": "127.0.0.1",
  "port": 5000,
  "debug": true,
  "secret_key": "generate-random-secret-key",
  "database_path": "data/finance_tracker.db"
}
```

**Security:** Generate random secret key:
```python
import secrets
print(secrets.token_hex(32))
```

## Usage

### Start Server
```bash
python -m modules.web_app.app
```

or

```python
from modules.web_app import create_app

app = create_app()
app.run(host='127.0.0.1', port=5000)
```

**Access:** Open browser to `http://127.0.0.1:5000`

## Routes & Views

### Dashboard Home (`/`)
**Purpose:** Overview of current month

**Displays:**
- Current month name and year (in Serbian)
- Starting balance
- Ending balance
- Total income (green)
- Total expenses (red)
- Top 5 spending categories (pie chart)

**Template:** `templates/dashboard.html`

---

### Monthly View (`/month/<YYYY-MM>`)
**Purpose:** Detailed view of specific month

**Displays:**
- Month navigation (previous/next buttons)
- Monthly summary (income, expenses, balance)
- Full transaction list (table)
  - Date (DD.MM.YYYY format)
  - Description
  - Amount (formatted with Serbian number format)
  - Category
- Category breakdown (bar chart)

**Template:** `templates/monthly_view.html`

---

### Category Breakdown (`/categories`)
**Purpose:** Spending analysis by category

**Displays:**
- All categories with total spending
- Percentage of total expenses
- Bar chart visualization
- Filter by date range (optional)

**Template:** `templates/category_breakdown.html`

---

### Transaction List (`/transactions`)
**Purpose:** Searchable, filterable transaction list

**Features:**
- Filter by:
  - Date range
  - Category
  - Amount range
  - Description search (Serbian text)
- Sort by date, amount, category
- Pagination (50 transactions per page)

**Template:** `templates/transactions.html`

## Templates

### Base Template (`templates/base.html`)
- Navigation menu
- Serbian language labels
- Responsive layout (Bootstrap or custom CSS)
- Chart.js library included

### Serbian Labels
```python
MONTH_NAMES = {
    1: 'Januar', 2: 'Februar', 3: 'Mart', 4: 'April',
    5: 'Maj', 6: 'Jun', 7: 'Jul', 8: 'Avgust',
    9: 'Septembar', 10: 'Oktobar', 11: 'Novembar', 12: 'Decembar'
}
```

### Number Formatting
Display amounts in Serbian format:
```python
def format_amount(amount):
    # Convert Decimal to Serbian format: 1.234,56
    return f"{amount:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
```

## Charts & Visualizations

### Chart.js Integration
```html
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
```

### Pie Chart (Category Spending)
```javascript
new Chart(ctx, {
    type: 'pie',
    data: {
        labels: ['Namirnice', 'Režije', 'Transport', ...],
        datasets: [{
            data: [1234.56, 890.00, 456.78, ...],
            backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', ...]
        }]
    }
});
```

### Bar Chart (Monthly Trends)
```javascript
new Chart(ctx, {
    type: 'bar',
    data: {
        labels: ['Jan', 'Feb', 'Mar', ...],
        datasets: [{
            label: 'Troškovi',
            data: [12345, 13456, 11234, ...],
            backgroundColor: '#FF6384'
        }]
    }
});
```

## Error Handling

### Database Query Error
```python
@app.errorhandler(Exception)
def handle_error(error):
    logger.error(f"Unhandled error: {error}", exc_info=True)
    return render_template('error.html', message="Došlo je do greške"), 500
```

### 404 Not Found
```python
@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404
```

### No Data Available
```python
if not transactions:
    return render_template('monthly_view.html',
                         message="Nema podataka za ovaj mesec")
```

## Testing

```bash
pytest tests/test_web_app.py
```

### Flask Test Client
```python
import pytest
from modules.web_app import create_app

@pytest.fixture
def client():
    app = create_app(testing=True)
    with app.test_client() as client:
        yield client

def test_dashboard_route(client):
    response = client.get('/')
    assert response.status_code == 200
    assert 'Dashboard' in response.data.decode('utf-8')
```

### Test Cases
- All routes return 200 status
- Templates render correctly
- Query parameters work (filters, date ranges)
- Error pages display properly
- Serbian text displays correctly (UTF-8)

## Dependencies

- `Flask` - Web framework
- `Jinja2` - Template engine (included with Flask)
- SQLite database (from `database` module)

## Logging

Logger name: `web_app`

**Logged events:**
- HTTP requests (INFO)
- Database queries (DEBUG)
- Errors (ERROR with stack trace)
- User actions (INFO)

## Security

### Local Access Only
```python
app.run(host='127.0.0.1', port=5000)  # Not 0.0.0.0!
```

**Only accessible from your computer - not exposed to internet**

### Input Validation
- Validate all query parameters (dates, amounts, IDs)
- Sanitize user input before SQL queries (use parameterized queries)
- Flask auto-escapes HTML in templates (prevents XSS)

### Secret Key
- Generate random secret key for session security
- Don't commit to git (add to `.gitignore`)

## Styling

### CSS Framework Options
- **Bootstrap:** Responsive, pre-built components
- **Custom CSS:** Lightweight, fully customized
- **Recommendation:** Bootstrap for v1.0 (faster development)

### Serbian UI Text
All labels in Serbian:
- "Kontrolna tabla" (Dashboard)
- "Mesečni pregled" (Monthly View)
- "Kategorije" (Categories)
- "Transakcije" (Transactions)
- "Prihodi" (Income)
- "Rashodi" (Expenses)
- "Stanje" (Balance)

## Development

### Debug Mode
```python
app.run(debug=True)
```
- Auto-reload on code changes
- Detailed error pages
- **Disable in production!**

### Hot Reload
Flask automatically reloads when you edit:
- Python files (`*.py`)
- Templates (`*.html`)
- CSS/JS files

### Development Workflow
1. Start Flask server: `python -m modules.web_app.app`
2. Open browser: `http://127.0.0.1:5000`
3. Edit templates/routes
4. Refresh browser to see changes

## Performance

### Query Optimization
- Use `monthly_summaries` table for dashboard (pre-computed)
- Add indexes for filtered queries
- Paginate long transaction lists

### Caching (Future Enhancement)
```python
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@cache.cached(timeout=300)  # Cache for 5 minutes
def get_category_totals():
    # Expensive query
    pass
```

## Future Enhancements (Not v1.0)

- Transaction editing (update category, add notes)
- Budget tracking with progress bars
- Export data (CSV, Excel, PDF reports)
- Dark mode toggle
- Multi-account switching
- Custom date range selection
- Email notifications for new statements processed
