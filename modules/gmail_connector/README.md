# Gmail Connector Module

## Purpose

Handles OAuth authentication with Gmail API and provides authenticated connection for email access.

## Key Classes

### `GmailClient`
Manages Gmail API authentication and connection.

**Methods:**
- `authenticate()` - Perform OAuth flow and save token
- `get_service()` - Return authenticated Gmail API service object
- `refresh_token()` - Refresh expired OAuth token

## Configuration

### `config/gmail_credentials.json`
OAuth client credentials from Google Cloud Console.

```json
{
  "installed": {
    "client_id": "your-client-id.apps.googleusercontent.com",
    "client_secret": "your-client-secret",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "redirect_uris": ["urn:ietf:wg:oauth:2.0:oob", "http://localhost"]
  }
}
```

### `config/gmail_token.json`
Automatically generated after first authentication. Contains:
- Access token
- Refresh token
- Token expiry

**Security:** Add to `.gitignore`, never commit!

## Usage

```python
from modules.gmail_connector import GmailClient

# Initialize client
client = GmailClient()

# Authenticate (first time only)
client.authenticate()

# Get service for API calls
service = client.get_service()
```

## OAuth Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project: "Finance Tracker"
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download credentials, save as `config/gmail_credentials.json`
6. Run `python modules/gmail_connector/authenticate.py`
7. Follow browser prompts to authorize
8. Token saved to `config/gmail_token.json`

## API Scopes

Required scopes:
- `gmail.readonly` - Read emails and attachments

**Minimal permissions for security**

## Error Handling

### Authentication Failure
```
Error: Failed to authenticate with Gmail
Solution: Delete config/gmail_token.json and re-run authenticate.py
```

### Token Expired
```
Warning: Token expired, refreshing...
Action: Automatic - token refreshes transparently
```

### Network Timeout
```
Error: Network timeout connecting to Gmail API
Action: Retry 3 times with exponential backoff
Solution: Check internet connection
```

## Testing

```bash
pytest tests/test_gmail_connector.py
```

**Tests use mocked Gmail API responses - no real Gmail connection needed**

## Dependencies

- `google-auth`
- `google-auth-oauthlib`
- `google-auth-httplib2`
- `google-api-python-client`

## Logging

Logger name: `gmail_connector`

**Logged events:**
- Authentication attempts (INFO)
- Token refresh (INFO)
- API errors (ERROR)
- Network timeouts (WARNING)

**Not logged:**
- OAuth tokens (security)
- Credentials (security)
