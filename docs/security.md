# Security Considerations

## Credentials & Authentication

### Gmail OAuth
- **Storage:** OAuth tokens stored in `config/gmail_token.json`
- **Protection:** Add `config/` to `.gitignore` (never commit credentials)
- **Permissions:** Restrict file permissions: `chmod 600 config/gmail_token.json`
- **Rotation:** Tokens auto-refresh; manual revoke via Google Account settings
- **Scope:** Request minimal Gmail API scopes needed (read-only for emails)

### No Passwords
- **Never store passwords:** Use OAuth exclusively
- **No plaintext credentials:** All auth via OAuth flow
- **Token expiry:** Tokens expire and refresh automatically

## Database Security

### SQL Injection Prevention
- **Always use parameterized queries**
- **Never concatenate user input into SQL**

**Good:**
```python
cursor.execute("SELECT * FROM transactions WHERE date = ?", (date,))
```

**Bad:**
```python
cursor.execute(f"SELECT * FROM transactions WHERE date = '{date}'")
```

### Data Integrity
- **Foreign key constraints:** Enabled to prevent orphaned records
- **Transaction hashing:** SHA256 hash prevents duplicate detection tampering
- **Backup:** Regular database backups to `data/backups/`

## File System Security

### Path Validation
- **Prevent directory traversal:** Validate all file paths
- **Whitelist directories:** Only allow reads/writes to `data/` and `logs/`
- **Sanitize filenames:** Remove special characters from PDF filenames

**Example:**
```python
import os
safe_path = os.path.abspath(os.path.join("data/statements", filename))
if not safe_path.startswith(os.path.abspath("data/statements")):
    raise SecurityError("Invalid path")
```

### File Permissions
- **Config files:** `chmod 600` (owner read/write only)
- **Database:** `chmod 600`
- **Logs:** `chmod 640` (owner read/write, group read)
- **PDFs:** `chmod 644` (world-readable, owner write)

## Web Application Security

### Local-Only Access
- **Bind to localhost:** `host='127.0.0.1'` (not `0.0.0.0`)
- **No external access:** Not exposed to internet
- **Development mode:** `debug=True` only for development

### Input Validation
- **Validate all form inputs:** Check dates, amounts, categories
- **Sanitize output:** Escape HTML in templates (Flask auto-escapes)
- **CSRF protection:** Add Flask-WTF for form protection (future enhancement)

### Session Security
- **Secret key:** Generate random secret for Flask sessions
- **Session timeout:** Auto-logout after inactivity (future enhancement)
- **No user auth needed:** Single-user local app (v1.0)

## Sensitive Data

### What to Protect
- OAuth tokens (`config/gmail_token.json`)
- OAuth credentials (`config/gmail_credentials.json`)
- Database file (`data/finance_tracker.db`)
- Transaction data in PDFs

### What NOT to Log
- Full OAuth tokens
- Account numbers
- Full transaction descriptions (may contain personal info)
- Passwords (not used, but general principle)

### Data at Rest
- **Database encryption:** Not implemented in v1.0 (local use only)
- **PDF encryption:** Not implemented (bank provides encrypted if needed)
- **Disk encryption:** Recommend OS-level full disk encryption

### Data in Transit
- **Gmail API:** Always uses HTTPS
- **Web app:** Local only, no network transit

## Access Control

### File System
- Run application with regular user account (not root)
- Limit file permissions as described above
- Use virtual environment for Python packages

### Database
- No authentication required (SQLite file-based)
- File permissions protect database access
- Consider SQLCipher for encryption (future enhancement)

## Backups & Recovery

### Backup Strategy
- **Database:** Copy `finance_tracker.db` regularly
- **Config:** Backup `config/` (excluding tokens)
- **PDFs:** Stored in `data/statements/` (originals in Gmail)

### Secure Deletion
- **Revoke OAuth tokens:** Via Google Account settings when done
- **Delete database:** Use `shred` or `srm` for secure deletion
- **Wipe PDFs:** Secure delete if no longer needed

## Third-Party Dependencies

### Package Security
- **Use virtual environment:** Isolate dependencies
- **Regular updates:** `pip list --outdated` to check
- **Audit dependencies:** `pip-audit` to scan for vulnerabilities
- **Minimal dependencies:** Only install what's needed

### Trusted Sources
- **PyPI packages:** Verify package names before installing
- **Google libraries:** Use official `google-*` packages
- **Pin versions:** Use `requirements.txt` with specific versions

## Compliance

### Personal Data
- **Your own data:** No compliance issues for personal use
- **GDPR considerations:** If sharing app, consider data protection
- **Financial data:** Treat as highly sensitive

### Logging Compliance
- **No PII in logs:** Avoid logging personal information
- **Log retention:** Rotate and delete old logs
- **Audit trail:** Keep logs for troubleshooting

## Security Checklist

- [ ] Add `config/` to `.gitignore`
- [ ] Set restrictive file permissions on credentials
- [ ] Use parameterized SQL queries everywhere
- [ ] Validate all file paths
- [ ] Bind web app to localhost only
- [ ] Generate random Flask secret key
- [ ] Never log OAuth tokens or account numbers
- [ ] Use virtual environment for Python packages
- [ ] Regular backups of database
- [ ] Keep dependencies updated
