"""
Gmail Connector Module Tests

Unit tests for GmailClient using mocked Gmail API.
"""

import pytest
import os
from unittest.mock import Mock, patch, MagicMock
from modules.gmail_connector import GmailClient


@pytest.fixture
def gmail_client(tmp_path):
    """Create GmailClient with temporary paths."""
    creds_path = str(tmp_path / 'gmail_credentials.json')
    token_path = str(tmp_path / 'gmail_token.pickle')

    # Create dummy credentials file
    with open(creds_path, 'w') as f:
        f.write('{}')

    return GmailClient(credentials_path=creds_path, token_path=token_path)


@pytest.fixture
def mock_credentials():
    """Mock OAuth credentials."""
    creds = Mock()
    creds.valid = True
    creds.expired = False
    creds.refresh_token = 'mock_refresh_token'
    return creds


class TestGmailClient:
    """Test GmailClient class."""

    @patch('modules.gmail_connector.gmail_client.pickle.load')
    @patch('builtins.open', create=True)
    @patch('os.path.exists')
    def test_authenticate_with_existing_token(self, mock_exists, mock_open, mock_pickle_load, gmail_client, mock_credentials):
        """Test authentication with existing valid token."""
        mock_exists.return_value = True
        mock_pickle_load.return_value = mock_credentials

        result = gmail_client.authenticate()

        assert result is True
        assert gmail_client.creds is not None
        assert gmail_client.creds.valid is True

    @patch('modules.gmail_connector.gmail_client.InstalledAppFlow')
    @patch('builtins.open', create=True)
    @patch('os.path.exists')
    def test_authenticate_new_user(self, mock_exists, mock_open, mock_flow_class, gmail_client, mock_credentials):
        """Test authentication for new user (no token file)."""
        # Token file doesn't exist, credentials file exists
        mock_exists.side_effect = [False, True]

        # Mock OAuth flow
        mock_flow = Mock()
        mock_flow.run_local_server.return_value = mock_credentials
        mock_flow_class.from_client_secrets_file.return_value = mock_flow

        result = gmail_client.authenticate()

        assert result is True
        assert gmail_client.creds is not None
        mock_flow.run_local_server.assert_called_once()

    @patch('os.path.exists')
    def test_authenticate_no_credentials_file(self, mock_exists, gmail_client):
        """Test authentication fails when credentials file missing."""
        # Token and credentials files don't exist
        mock_exists.return_value = False

        result = gmail_client.authenticate()

        assert result is False

    @patch('modules.gmail_connector.gmail_client.build')
    def test_get_service(self, mock_build, gmail_client, mock_credentials):
        """Test getting Gmail API service."""
        gmail_client.creds = mock_credentials
        mock_service = Mock()
        mock_build.return_value = mock_service

        service = gmail_client.get_service()

        assert service is not None
        mock_build.assert_called_once_with('gmail', 'v1', credentials=mock_credentials)

    def test_get_service_not_authenticated(self, gmail_client):
        """Test get_service raises error when not authenticated."""
        gmail_client.creds = None

        with pytest.raises(RuntimeError, match="Not authenticated"):
            gmail_client.get_service()

    @patch('modules.gmail_connector.gmail_client.build')
    def test_test_connection(self, mock_build, gmail_client, mock_credentials):
        """Test connection test succeeds."""
        gmail_client.creds = mock_credentials

        # Mock Gmail service
        mock_service = Mock()
        mock_users = Mock()
        mock_profile = Mock()
        mock_profile.execute.return_value = {'emailAddress': 'test@example.com'}
        mock_users.getProfile.return_value = mock_profile
        mock_service.users.return_value = mock_users
        mock_build.return_value = mock_service

        result = gmail_client.test_connection()

        assert result is True

    @patch('os.path.exists')
    @patch('os.remove')
    def test_revoke_token(self, mock_remove, mock_exists, gmail_client):
        """Test token revocation."""
        mock_exists.return_value = True

        gmail_client.revoke_token()

        mock_remove.assert_called_once_with(gmail_client.token_path)
        assert gmail_client.creds is None
        assert gmail_client.service is None
