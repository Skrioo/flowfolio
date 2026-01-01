#!/usr/bin/env python3
"""
Gmail Authentication Script

Run this script to authenticate with Gmail API and save OAuth token.

Usage:
    python modules/gmail_connector/authenticate.py
"""

import sys
import logging
from gmail_client import GmailClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logger = logging.getLogger(__name__)


def main():
    """Main authentication flow."""
    print("=" * 60)
    print("Gmail API Authentication")
    print("=" * 60)
    print()
    print("This script will authenticate with Gmail API and save")
    print("your OAuth token for future use.")
    print()
    print("Prerequisites:")
    print("  1. Gmail API enabled in Google Cloud Console")
    print("  2. OAuth credentials downloaded to config/gmail_credentials.json")
    print()
    print("A browser window will open for authentication.")
    print("=" * 60)
    print()

    # Initialize client
    client = GmailClient()

    # Check if credentials file exists
    import os
    if not os.path.exists(client.credentials_path):
        print(f"❌ ERROR: Credentials file not found!")
        print(f"   Expected location: {client.credentials_path}")
        print()
        print("Please follow these steps:")
        print("  1. Go to https://console.cloud.google.com/")
        print("  2. Create a new project (or select existing)")
        print("  3. Enable Gmail API")
        print("  4. Create OAuth 2.0 credentials (Desktop app)")
        print("  5. Download credentials JSON")
        print(f"  6. Save to: {client.credentials_path}")
        print()
        sys.exit(1)

    # Authenticate
    print("Starting authentication...")
    print()

    if client.authenticate():
        print("✅ Authentication successful!")
        print()

        # Test connection
        print("Testing Gmail API connection...")
        if client.test_connection():
            print("✅ Connection test successful!")
            print()
            print(f"OAuth token saved to: {client.token_path}")
            print()
            print("You can now use the Gmail Connector module.")
            print("=" * 60)
            sys.exit(0)
        else:
            print("❌ Connection test failed!")
            print("   Check logs for details.")
            sys.exit(1)
    else:
        print("❌ Authentication failed!")
        print("   Check that your credentials file is correct.")
        sys.exit(1)


if __name__ == '__main__':
    main()
