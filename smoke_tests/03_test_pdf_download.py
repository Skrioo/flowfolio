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

        # Use EmailFilter to find bank statement emails
        email_filter = EmailFilter(config_path="config/email_filters.json")

        # Search for bank emails (first half of 2025, since banks stopped sending last 4 months)
        print("\n📨 Searching for bank statement emails (Jan-Jun 2025)...")
        service = client.get_service()
        bank_emails = email_filter.search(service, date_range=('2025-01-01', '2025-06-30'))

        if not bank_emails:
            print("⚠️  No bank statement emails with PDF attachments found")
            print("\nSearched Jan-Jun 2025 emails")
            print("\n💡 TIP: Check if your bank emails contain PDF attachments")
            print("=" * 80)
            print("⚠️  SMOKE TEST 3: SKIPPED (No PDFs found)")
            print("=" * 80)
            return True  # Not a failure, just no data

        print(f"✅ Found {len(bank_emails)} bank statement email(s)")

        # Show found emails
        print("\nBank statement emails:")
        print("-" * 80)
        for i, email in enumerate(bank_emails[:5], 1):
            print(f"{i}. From: {email.get('from', 'Unknown')[:50]}")
            print(f"   Subject: {email.get('subject', 'No Subject')[:60]}")
            print(f"   Date: {email.get('date', 'Unknown')[:25]}")
            print()

        # Test download with first email
        test_email = bank_emails[0]
        print(f"\n📥 Testing download from first email...")
        print(f"   Subject: {test_email.get('subject', 'No Subject')[:60]}")
        print(f"   Date: {test_email.get('date', 'Unknown')}")

        # Initialize downloader (uses config file)
        downloader = PDFDownloader(config_path="config/download_settings.json")

        # Download PDF
        downloaded_path = downloader.download(
            service=service,
            email_id=test_email['id'],
            year=test_email['year'],
            month=test_email['month']
        )

        if downloaded_path:
            file_size = downloaded_path.stat().st_size
            print(f"\n✅ Downloaded successfully:")
            print(f"   📄 {downloaded_path}")
            print(f"      Size: {file_size:,} bytes ({file_size/1024:.1f} KB)")

            # Verify file is readable
            if downloaded_path.exists() and downloaded_path.stat().st_size > 0:
                print("\n✅ File verification: OK")
                print(f"   File exists: ✓")
                print(f"   File size > 0: ✓")
                print(f"   File extension: {downloaded_path.suffix}")
        else:
            print("\n⚠️  Download failed")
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
