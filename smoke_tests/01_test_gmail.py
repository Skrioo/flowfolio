"""
Smoke Test 1: Gmail Connection

Tests:
- OAuth credential setup
- Gmail API connection
- Fetch last 10 emails
- Verify API access

Prerequisites:
- Google Cloud project created
- Gmail API enabled
- OAuth credentials downloaded to config/gmail_credentials.json
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.gmail_connector import GmailClient


def test_gmail_connection():
    """Test Gmail API connection"""
    print("=" * 80)
    print("SMOKE TEST 1: Gmail Connection")
    print("=" * 80)

    # Check if credentials exist
    creds_path = Path("config/gmail_credentials.json")
    if not creds_path.exists():
        print("\n❌ ERROR: Gmail credentials not found!")
        print(f"\nExpected location: {creds_path.absolute()}")
        print("\nSetup Instructions:")
        print("1. Go to Google Cloud Console: https://console.cloud.google.com")
        print("2. Select your project")
        print("3. Go to 'APIs & Services' > 'Credentials'")
        print("4. Click 'Create Credentials' > 'OAuth client ID'")
        print("5. Choose 'Desktop app'")
        print("6. Download the JSON file")
        print("7. Save it as: config/gmail_credentials.json")
        return False

    print(f"\n✅ Credentials file found: {creds_path}")

    try:
        # Initialize Gmail client
        print("\n📧 Initializing Gmail client...")
        client = GmailClient(
            credentials_path='config/gmail_credentials.json',
            token_path='config/gmail_token.pickle'
        )

        print("✅ Gmail client initialized")
        print("\n🔐 Starting OAuth authentication...")
        print("   (Browser window will open for authorization)")

        # Authenticate
        client.authenticate()
        print("✅ Authentication successful!")

        # Test: Fetch last 10 emails
        print("\n📨 Fetching last 10 emails...")
        messages = client.list_messages(max_results=10)

        if not messages:
            print("⚠️  No messages found in inbox")
        else:
            print(f"✅ Found {len(messages)} messages\n")

            # Display first 5
            print("Recent emails:")
            print("-" * 80)
            for i, msg in enumerate(messages[:5], 1):
                msg_data = client.get_message(msg['id'])
                headers = {h['name']: h['value'] for h in msg_data.get('payload', {}).get('headers', [])}

                subject = headers.get('Subject', 'No Subject')[:60]
                sender = headers.get('From', 'Unknown')[:40]
                date = headers.get('Date', 'Unknown')[:25]

                print(f"{i}. From: {sender}")
                print(f"   Subject: {subject}")
                print(f"   Date: {date}")
                print()

        print("=" * 80)
        print("✅ SMOKE TEST 1: PASSED")
        print("=" * 80)
        return True

    except FileNotFoundError as e:
        print(f"\n❌ ERROR: {e}")
        print("Make sure gmail_credentials.json is in the config/ directory")
        return False

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = test_gmail_connection()
    sys.exit(0 if success else 1)
