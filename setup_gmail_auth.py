"""
Manual Gmail OAuth Setup for WSL2

This script helps you manually complete OAuth when the automatic browser flow doesn't work.
"""

import os
import pickle
from pathlib import Path
from urllib.parse import urlparse

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def manual_oauth():
    """Run manual OAuth flow"""
    print("=" * 80)
    print("GMAIL OAUTH SETUP (Manual Flow for WSL2)")
    print("=" * 80)

    creds_file = "config/gmail_credentials.json"

    if not Path(creds_file).exists():
        print(f"\n❌ ERROR: Credentials file not found: {creds_file}")
        print("\nPlease download your OAuth credentials from Google Cloud Console")
        return False

    print(f"\n✅ Found credentials: {creds_file}")

    try:
        # Create OAuth flow
        flow = InstalledAppFlow.from_client_secrets_file(creds_file, SCOPES)

        # IMPORTANT: force exact redirect URI (must match the URL you expect to paste back)
        flow.redirect_uri = "http://localhost"  # keep exactly this if that's what you registered

        auth_url, _ = flow.authorization_url(
            access_type="offline",
            prompt="consent select_account",
        )

        print("\n" + "=" * 80)
        print("STEP 1: Authorize in Browser")
        print("=" * 80)
        print("\n📋 Copy this URL and open it in your browser:\n")
        print(auth_url)
        print()
        print("⚠️  IMPORTANT: If you see the wrong Google account:")
        print("   1. Open the URL in an INCOGNITO/PRIVATE browser window, OR")
        print("   2. First go to: https://accounts.google.com/Logout")
        print("      Then paste the authorization URL above")
        print()

        print("\n" + "=" * 80)
        print("STEP 2: Get Authorization Code")
        print("=" * 80)
        print("\nAfter authorizing:")
        print("1. You'll be redirected to a URL that starts with: http://localhost...")
        print("2. The browser will show an error (this is normal - the page doesn't exist)")
        print("3. Copy the ENTIRE URL from your browser's address bar\n")

        redirect_url = input("Paste the full redirect URL here: ").strip()

        # Allow HTTP only for loopback redirects (oauthlib otherwise requires HTTPS)
        parsed = urlparse(redirect_url)
        if parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1"}:
            os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

        # Exchange code for tokens
        flow.fetch_token(authorization_response=redirect_url)

        # Save credentials
        token_file = "config/gmail_token.pickle"
        Path("config").mkdir(exist_ok=True)

        with open(token_file, "wb") as token:
            pickle.dump(flow.credentials, token)

        print("\n" + "=" * 80)
        print("✅ SUCCESS!")
        print("=" * 80)
        print(f"\nOAuth token saved to: {token_file}")
        print("You can now run the smoke tests!")
        print("\nRun: python3 smoke_tests/00_run_all_tests.py")
        print("=" * 80)

        return True

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    import sys

    success = manual_oauth()
    sys.exit(0 if success else 1)
