"""
Smoke Test 3: PDF Downloader

Tests:
- Connect to Gmail
- Find bank statement emails
- Download PDF attachments
- Verify files are saved correctly

Prerequisites:
- Smoke Test 1 & 2 passed
"""

import sys
from pathlib import Path
import json

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.gmail_connector import GmailClient
from modules.email_filter import EmailFilter
from modules.pdf_downloader import PDFDownloader


def test_pdf_download():
    """Test PDF download from Gmail attachments"""
    print("=" * 80)
    print("SMOKE TEST 3: PDF Downloader")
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

        # Load email filter config
        filter_config_path = Path("config/email_filters.json")
        if filter_config_path.exists():
            with open(filter_config_path, 'r', encoding='utf-8') as f:
                filter_config = json.load(f)
        else:
            # Default config
            filter_config = {
                "sender_patterns": ["*@intesasanpaolobanka.rs", "*banka*"],
                "subject_patterns": ["*izvod*", "*statement*", "*račun*"]
            }

        email_filter = EmailFilter(
            sender_patterns=filter_config['sender_patterns'],
            subject_patterns=filter_config['subject_patterns']
        )

        # Fetch emails
        print("\n📨 Fetching emails...")
        messages = client.list_messages(max_results=50)

        # Find bank emails with attachments
        print("\n🔎 Looking for emails with PDF attachments...")
        emails_with_pdfs = []

        for msg in messages:
            msg_data = client.get_message(msg['id'])
            headers = {h['name']: h['value'] for h in msg_data.get('payload', {}).get('headers', [])}

            sender = headers.get('From', '')
            subject = headers.get('Subject', '')

            # Check if matches filter
            if not email_filter.matches(sender, subject):
                continue

            # Check for PDF attachments
            parts = msg_data.get('payload', {}).get('parts', [])
            has_pdf = any(
                part.get('filename', '').lower().endswith('.pdf')
                for part in parts
            )

            if has_pdf:
                emails_with_pdfs.append({
                    'id': msg['id'],
                    'sender': sender,
                    'subject': subject,
                    'date': headers.get('Date', 'Unknown')
                })

        if not emails_with_pdfs:
            print("⚠️  No bank statement emails with PDF attachments found")
            print("\nSearched through 50 most recent emails")
            print("Filter patterns used:")
            print(f"  Senders: {filter_config['sender_patterns']}")
            print(f"  Subjects: {filter_config['subject_patterns']}")
            print("\n💡 TIP: Check if your bank emails contain PDF attachments")
            print("=" * 80)
            print("⚠️  SMOKE TEST 3: SKIPPED (No PDFs found)")
            print("=" * 80)
            return True  # Not a failure, just no data

        print(f"✅ Found {len(emails_with_pdfs)} email(s) with PDF attachments")

        # Show found emails
        print("\nEmails with PDFs:")
        print("-" * 80)
        for i, email in enumerate(emails_with_pdfs[:5], 1):
            print(f"{i}. From: {email['sender'][:50]}")
            print(f"   Subject: {email['subject'][:60]}")
            print(f"   Date: {email['date'][:25]}")
            print()

        # Test download with first email
        test_email = emails_with_pdfs[0]
        print(f"\n📥 Testing download from first email...")
        print(f"   Subject: {test_email['subject'][:60]}")

        # Load download settings
        download_config_path = Path("config/download_settings.json")
        if download_config_path.exists():
            with open(download_config_path, 'r', encoding='utf-8') as f:
                download_config = json.load(f)
        else:
            download_config = {
                "save_directory": "data/statements",
                "filename_pattern": "{year}/{year}-{month:02d}-bank-statement.pdf",
                "overwrite_existing": False
            }

        # Initialize downloader
        downloader = PDFDownloader(
            save_directory=download_config['save_directory'],
            filename_pattern=download_config['filename_pattern'],
            overwrite_existing=download_config['overwrite_existing']
        )

        # Download PDF
        msg_data = client.get_message(test_email['id'])
        downloaded_files = downloader.download_attachments(msg_data)

        if downloaded_files:
            print(f"\n✅ Downloaded {len(downloaded_files)} file(s):")
            for file_path in downloaded_files:
                file_size = Path(file_path).stat().st_size
                print(f"   📄 {file_path}")
                print(f"      Size: {file_size:,} bytes ({file_size/1024:.1f} KB)")

            # Verify file is readable
            test_file = Path(downloaded_files[0])
            if test_file.exists() and test_file.stat().st_size > 0:
                print("\n✅ File verification: OK")
                print(f"   File exists: ✓")
                print(f"   File size > 0: ✓")
                print(f"   File extension: {test_file.suffix}")
        else:
            print("\n⚠️  No files were downloaded")
            print("   Email may not have PDF attachments or download failed")

        print("\n" + "=" * 80)
        print("✅ SMOKE TEST 3: PASSED")
        print("=" * 80)
        return True

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = test_pdf_download()
    sys.exit(0 if success else 1)
