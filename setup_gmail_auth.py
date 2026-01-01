"""
Manual Gmail OAuth Setup for WSL2

This script helps you manually complete OAuth when the automatic browser flow doesn't work.
"""

import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from pathlib import Path

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def manual_oauth():
    """Run manual OAuth flow"""
    print("=" * 80)
    print("GMAIL OAUTH SETUP (Manual Flow for WSL2)")
    print("=" * 80)

    creds_file = 'config/gmail_credentials.json'

    if not Path(creds_file).exists():
        print(f"\n❌ ERROR: Credentials file not found: {creds_file}")
        print("\nPlease download your OAuth credentials from Google Cloud Console")
        return False

    print(f"\n✅ Found credentials: {creds_file}")

    try:
        # Create OAuth flow
        flow = InstalledAppFlow.from_client_secrets_file(creds_file, SCOPES)

        # Get authorization URL - force account selection
        auth_url, _ = flow.authorization_url(
            prompt='consent',
            access_type='offline',
            include_granted_scopes='true',
            # Force account chooser instead of using cached account
            login_hint=None
        )

        # Add select_account parameter to URL to force account picker
        if 'prompt=consent' in auth_url:
            auth_url = auth_url.replace('prompt=consent', 'prompt=select_account')

        print("\n" + "=" * 80)
        print("STEP 1: Authorize in Browser")
        print("=" * 80)
        print(f"\n📋 Copy this URL and open it in your browser:\n")
        print(auth_url)
        print()
        print("⚠️  IMPORTANT: If you see the wrong Google account:")
        print("   1. Open the URL in an INCOGNITO/PRIVATE browser window, OR")
        print("   2. First go to: https://accounts.google.com/Logout")
        print("      Then paste the authorization URL above")
        print()

        # Wait for user to authorize and get code
        print("\n" + "=" * 80)
        print("STEP 2: Get Authorization Code")
        print("=" * 80)
        print("\nAfter authorizing:")
        print("1. You'll be redirected to a URL that starts with: http://localhost...")
        print("2. The browser will show an error (this is normal - the page doesn't exist)")
        print("3. Copy the ENTIRE URL from your browser's address bar")
        print()

        redirect_url = input("Paste the full redirect URL here: ").strip()

        # Extract code from URL
        flow.fetch_token(authorization_response=redirect_url)

        # Save credentials
        token_file = 'config/gmail_token.pickle'
        Path('config').mkdir(exist_ok=True)

        with open(token_file, 'wb') as token:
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


if __name__ == '__main__':
    import sys
    success = manual_oauth()
    sys.exit(0 if success else 1)
