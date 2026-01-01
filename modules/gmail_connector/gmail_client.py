"""
Gmail Connector Module

Handles OAuth authentication and Gmail API connection.
"""

import os
import logging
import pickle
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']


class GmailClient:
    """Gmail API client with OAuth authentication."""

    def __init__(self, credentials_path: str = 'config/gmail_credentials.json',
                 token_path: str = 'config/gmail_token.pickle'):
        """
        Initialize Gmail client.

        Args:
            credentials_path: Path to OAuth credentials JSON file
            token_path: Path to store/load OAuth token
        """
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.creds: Optional[Credentials] = None
        self.service = None

    def authenticate(self) -> bool:
        """
        Perform OAuth authentication flow.

        Returns:
            True if authentication successful, False otherwise
        """
        # Check if token file exists
        if os.path.exists(self.token_path):
            try:
                with open(self.token_path, 'rb') as token:
                    self.creds = pickle.load(token)
                logger.info("Loaded existing OAuth token")
            except Exception as e:
                logger.warning(f"Failed to load token: {e}")
                self.creds = None

        # If no valid credentials, authenticate
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                try:
                    logger.info("Refreshing expired OAuth token")
                    self.creds.refresh(Request())
                    logger.info("Token refreshed successfully")
                except Exception as e:
                    logger.error(f"Token refresh failed: {e}")
                    self.creds = None

            # If still no valid creds, run OAuth flow
            if not self.creds:
                if not os.path.exists(self.credentials_path):
                    logger.error(f"Credentials file not found: {self.credentials_path}")
                    return False

                try:
                    logger.info("Starting OAuth authentication flow")
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, SCOPES
                    )
                    self.creds = flow.run_local_server(port=0)
                    logger.info("OAuth authentication successful")
                except Exception as e:
                    logger.error(f"Authentication failed: {e}", exc_info=True)
                    return False

            # Save credentials for future use
            try:
                # Create config directory if it doesn't exist
                Path(self.token_path).parent.mkdir(parents=True, exist_ok=True)

                with open(self.token_path, 'wb') as token:
                    pickle.dump(self.creds, token)
                logger.info(f"Saved OAuth token to {self.token_path}")
            except Exception as e:
                logger.warning(f"Failed to save token: {e}")

        return True

    def get_service(self):
        """
        Get authenticated Gmail API service.

        Returns:
            Gmail API service object

        Raises:
            RuntimeError: If not authenticated
        """
        if not self.creds or not self.creds.valid:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        if self.service is None:
            try:
                self.service = build('gmail', 'v1', credentials=self.creds)
                logger.info("Gmail API service initialized")
            except HttpError as e:
                logger.error(f"Failed to build Gmail service: {e}", exc_info=True)
                raise

        return self.service

    def test_connection(self) -> bool:
        """
        Test Gmail API connection by fetching user profile.

        Returns:
            True if connection successful, False otherwise
        """
        try:
            service = self.get_service()
            profile = service.users().getProfile(userId='me').execute()
            logger.info(f"Connected to Gmail: {profile.get('emailAddress')}")
            return True
        except HttpError as e:
            logger.error(f"Connection test failed: {e}", exc_info=True)
            return False

    def revoke_token(self):
        """Revoke OAuth token and delete token file."""
        if os.path.exists(self.token_path):
            try:
                os.remove(self.token_path)
                logger.info(f"Deleted token file: {self.token_path}")
            except Exception as e:
                logger.error(f"Failed to delete token: {e}")

        self.creds = None
        self.service = None
        logger.info("Token revoked")
