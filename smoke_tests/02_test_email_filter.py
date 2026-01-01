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

        # Check if email filter config exists
        filter_config_path = Path("config/email_filters.json")

        if not filter_config_path.exists():
            print("\n⚠️  Email filter config not found, using template...")
            template_path = Path("config/email_filters.json.template")

            if template_path.exists():
                with open(template_path, 'r', encoding='utf-8') as f:
                    filter_config = json.load(f)
            else:
                # Default config
                filter_config = {
                    "sender_patterns": [
                        "*@intesasanpaolobanka.rs",
                        "*banka*"
                    ],
                    "subject_patterns": [
                        "*izvod*",
                        "*statement*",
                        "*račun*"
                    ]
                }
        else:
            with open(filter_config_path, 'r', encoding='utf-8') as f:
                filter_config = json.load(f)

        print(f"\n🔍 Filter patterns:")
        print(f"   Senders: {filter_config['sender_patterns']}")
        print(f"   Subjects: {filter_config['subject_patterns']}")

        # Initialize email filter
        email_filter = EmailFilter(
            sender_patterns=filter_config['sender_patterns'],
            subject_patterns=filter_config['subject_patterns']
        )

        # Test filtering
        print("\n🔎 Filtering emails...")
        bank_emails = []

        for msg in messages:
            msg_data = client.get_message(msg['id'])
            headers = {h['name']: h['value'] for h in msg_data.get('payload', {}).get('headers', [])}

            sender = headers.get('From', '')
            subject = headers.get('Subject', '')

            if email_filter.matches(sender, subject):
                bank_emails.append({
                    'id': msg['id'],
                    'sender': sender,
                    'subject': subject,
                    'date': headers.get('Date', 'Unknown')
                })

        print(f"\n✅ Found {len(bank_emails)} potential bank statement emails")

        if bank_emails:
            print("\nMatched emails:")
            print("-" * 80)
            for i, email in enumerate(bank_emails[:10], 1):
                print(f"{i}. From: {email['sender'][:50]}")
                print(f"   Subject: {email['subject'][:60]}")
                print(f"   Date: {email['date'][:25]}")
                print()
        else:
            print("\n⚠️  No bank emails matched the filter patterns")
            print("\nShowing all email senders for reference:")
            print("-" * 80)

            senders = set()
            for msg in messages[:20]:
                msg_data = client.get_message(msg['id'])
                headers = {h['name']: h['value'] for h in msg_data.get('payload', {}).get('headers', [])}
                sender = headers.get('From', 'Unknown')
                subject = headers.get('Subject', 'No Subject')

                if sender not in senders:
                    print(f"From: {sender[:60]}")
                    print(f"Subject: {subject[:60]}")
                    print()
                    senders.add(sender)

            print("\n💡 TIP: Update config/email_filters.json with your bank's email pattern")
            print("   Example for your bank:")
            print('   {')
            print('     "sender_patterns": ["*@yourbank.rs"],')
            print('     "subject_patterns": ["*izvod*", "*statement*"]')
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
