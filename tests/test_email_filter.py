"""
Email Filter Module Tests

Unit tests for EmailFilter using mocked Gmail responses.
"""

import pytest
import json
from unittest.mock import Mock, MagicMock
from modules.email_filter import EmailFilter


@pytest.fixture
def email_filter(tmp_path):
    """Create EmailFilter with temporary config."""
    config_path = tmp_path / 'email_filters.json'
    config = {
        'sender': 'test@bank.com',
        'subject_keywords': ['izvod', 'statement'],
        'attachment_extension': '.pdf',
        'one_per_month': True
    }
    with open(config_path, 'w') as f:
        json.dump(config, f)

    return EmailFilter(config_path=str(config_path))


@pytest.fixture
def mock_gmail_service():
    """Mock Gmail API service."""
    service = Mock()
    return service


@pytest.fixture
def sample_gmail_messages():
    """Sample Gmail API messages response."""
    return {
        'messages': [
            {'id': 'msg1'},
            {'id': 'msg2'},
            {'id': 'msg3'}
        ]
    }


@pytest.fixture
def sample_message_details():
    """Sample message details from Gmail API."""
    return {
        'id': 'msg1',
        'payload': {
            'headers': [
                {'name': 'From', 'value': 'test@bank.com'},
                {'name': 'Subject', 'value': 'Mesečni izvod'},
                {'name': 'Date', 'value': 'Mon, 1 Dec 2025 10:00:00 +0000'}
            ],
            'parts': [
                {
                    'filename': 'statement.pdf',
                    'mimeType': 'application/pdf'
                }
            ]
        }
    }


class TestEmailFilter:
    """Test EmailFilter class."""

    def test_load_config(self, email_filter):
        """Test configuration loading."""
        assert email_filter.config['sender'] == 'test@bank.com'
        assert 'izvod' in email_filter.config['subject_keywords']
        assert email_filter.config['attachment_extension'] == '.pdf'

    def test_load_config_missing_file(self, tmp_path):
        """Test loading config when file doesn't exist."""
        config_path = tmp_path / 'nonexistent.json'
        filter = EmailFilter(config_path=str(config_path))

        # Should use defaults
        assert filter.config is not None
        assert 'sender' in filter.config

    def test_build_query(self, email_filter):
        """Test Gmail query construction."""
        query = email_filter.build_query()

        assert 'from:test@bank.com' in query
        assert 'izvod' in query
        assert 'statement' in query
        assert 'filename:pdf' in query
        assert 'has:attachment' in query

    def test_build_query_with_date_range(self, email_filter):
        """Test query with date range."""
        query = email_filter.build_query(date_range=('2025-01-01', '2025-12-31'))

        assert 'after:2025-01-01' in query
        assert 'before:2025-12-31' in query

    def test_search_emails(self, email_filter, mock_gmail_service, sample_gmail_messages, sample_message_details):
        """Test searching for emails."""
        # Mock list() call
        mock_list = Mock()
        mock_list.execute.return_value = sample_gmail_messages

        # Mock get() call for message details
        mock_get = Mock()
        mock_get.execute.return_value = sample_message_details

        # Set up service mock
        mock_users = Mock()
        mock_messages = Mock()
        mock_messages.list.return_value = mock_list
        mock_messages.get.return_value = mock_get
        mock_users.messages.return_value = mock_messages
        mock_gmail_service.users.return_value = mock_users

        emails = email_filter.search(mock_gmail_service)

        assert len(emails) > 0
        assert emails[0]['id'] == 'msg1'

    def test_search_no_results(self, email_filter, mock_gmail_service):
        """Test search with no matching emails."""
        # Mock empty response
        mock_list = Mock()
        mock_list.execute.return_value = {'messages': []}

        mock_users = Mock()
        mock_messages = Mock()
        mock_messages.list.return_value = mock_list
        mock_users.messages.return_value = mock_messages
        mock_gmail_service.users.return_value = mock_users

        emails = email_filter.search(mock_gmail_service)

        assert len(emails) == 0

    def test_extract_metadata(self, email_filter, sample_message_details):
        """Test metadata extraction from message."""
        metadata = email_filter._extract_metadata(sample_message_details)

        assert metadata is not None
        assert metadata['id'] == 'msg1'
        assert metadata['subject'] == 'Mesečni izvod'
        assert metadata['has_pdf'] is True

    def test_has_pdf_attachment(self, email_filter, sample_message_details):
        """Test PDF attachment detection."""
        has_pdf = email_filter._has_pdf_attachment(sample_message_details)
        assert has_pdf is True

    def test_has_pdf_attachment_no_pdf(self, email_filter):
        """Test PDF detection when no PDF present."""
        message = {
            'payload': {
                'parts': [
                    {'filename': 'document.doc'}
                ]
            }
        }
        has_pdf = email_filter._has_pdf_attachment(message)
        assert has_pdf is False

    def test_filter_one_per_month(self, email_filter):
        """Test filtering to one email per month."""
        emails = [
            {'id': '1', 'year': 2025, 'month': 12, 'date': '2025-12-01'},
            {'id': '2', 'year': 2025, 'month': 12, 'date': '2025-12-15'},  # Duplicate month
            {'id': '3', 'year': 2025, 'month': 11, 'date': '2025-11-01'}
        ]

        filtered = email_filter._filter_one_per_month(emails)

        assert len(filtered) == 2  # One for Dec, one for Nov
        # Should keep most recent for December
        dec_emails = [e for e in filtered if e['month'] == 12]
        assert len(dec_emails) == 1
        assert dec_emails[0]['id'] == '2'  # Most recent

    def test_get_months_for_processing(self, email_filter):
        """Test getting list of months from emails."""
        emails = [
            {'year': 2025, 'month': 12},
            {'year': 2025, 'month': 11},
            {'year': 2025, 'month': 12},  # Duplicate
        ]

        months = email_filter.get_months_for_processing(emails)

        assert len(months) == 2  # No duplicates
        assert (2025, 11) in months
        assert (2025, 12) in months
