"""
Smoke Test 2: Email Filter

Tests:
- Connect to Gmail
- Fetch recent emails
- Test email filter patterns
- Identify bank statement emails

Prerequisites:
- Smoke Test 1 passed (Gmail OAuth set up)
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.gmail_connector import GmailClient
from modules.email_filter import EmailFilter
import json


def test_email_filter():
    """Test email filtering with real emails"""
    print("=" * 80)
    print("SMOKE TEST 2: Email Filter")
    print("=" * 80)

    try:
        # Initialize Gmail client
        print("\n📧 Connecting to Gmail...")
        client = GmailClient(
            credentials_path='config/gmail_credentials.json',
            token_path='config/gmail_token.pickle'
        )
        client.authenticate()
        print("✅ Connected to Gmail")

        # Fetch last 50 emails to have better chance of finding bank emails
        print("\n📨 Fetching last 50 emails...")
        messages = client.list_messages(max_results=50)
        print(f"✅ Fetched {len(messages)} messages")

        # Initialize email filter (uses config file)
        filter_config_path = "config/email_filters.json"
        email_filter = EmailFilter(config_path=filter_config_path)

        print(f"\n🔍 Using email filter config: {filter_config_path}")

        # Test filtering using Gmail API search
        print("\n🔎 Searching for bank statement emails...")
        service = client.get_service()
        bank_emails = email_filter.search(service)

        print(f"\n✅ Found {len(bank_emails)} bank statement emails")

        if bank_emails:
            print("\nMatched bank statement emails:")
            print("-" * 80)
            for i, email in enumerate(bank_emails[:10], 1):
                print(f"{i}. From: {email.get('from', 'Unknown')[:50]}")
                print(f"   Subject: {email.get('subject', 'No Subject')[:60]}")
                print(f"   Date: {email.get('date', 'Unknown')[:25]}")
                print()
        else:
            print("\n⚠️  No bank emails found matching the filter")
            print("\n💡 TIP: Update config/email_filters.json with your bank's details")
            print("   Example:")
            print('   {')
            print('     "sender": "banka@yettelbank.rs",')
            print('     "subject_keywords": ["izvod", "statement"],')
            print('     "attachment_extension": ".pdf"')
            print('   }')

        print("\n" + "=" * 80)
        print("✅ SMOKE TEST 2: PASSED")
        print("=" * 80)
        return True

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = test_email_filter()
    sys.exit(0 if success else 1)
