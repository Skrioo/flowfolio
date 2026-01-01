"""
PDF Downloader Module Tests

Unit tests for PDFDownloader using mocked Gmail API.
"""

import pytest
import json
import base64
from pathlib import Path
from unittest.mock import Mock
from modules.pdf_downloader import PDFDownloader


@pytest.fixture
def pdf_downloader(tmp_path):
    """Create PDFDownloader with temporary config."""
    config_path = tmp_path / 'download_settings.json'
    output_dir = tmp_path / 'statements'

    config = {
        'output_directory': str(output_dir),
        'naming_pattern': '{year}-{month:02d}-bank-statement.pdf',
        'organize_by_year': True,
        'skip_existing': True
    }
    with open(config_path, 'w') as f:
        json.dump(config, f)

    return PDFDownloader(config_path=str(config_path))


@pytest.fixture
def mock_gmail_service():
    """Mock Gmail API service."""
    return Mock()


@pytest.fixture
def sample_pdf_data():
    """Sample PDF data (base64 encoded)."""
    # Create fake PDF data
    pdf_content = b'%PDF-1.4 fake pdf content'
    return base64.urlsafe_b64encode(pdf_content).decode('utf-8')


@pytest.fixture
def sample_message_with_pdf(sample_pdf_data):
    """Sample Gmail message with PDF attachment."""
    return {
        'id': 'msg123',
        'payload': {
            'parts': [
                {
                    'filename': 'statement.pdf',
                    'mimeType': 'application/pdf',
                    'body': {
                        'attachmentId': 'att123'
                    }
                }
            ]
        }
    }


class TestPDFDownloader:
    """Test PDFDownloader class."""

    def test_load_config(self, pdf_downloader):
        """Test configuration loading."""
        assert 'output_directory' in pdf_downloader.config
        assert pdf_downloader.config['organize_by_year'] is True

    def test_load_config_missing_file(self, tmp_path):
        """Test loading config when file doesn't exist."""
        config_path = tmp_path / 'nonexistent.json'
        downloader = PDFDownloader(config_path=str(config_path))

        # Should use defaults
        assert downloader.config is not None
        assert downloader.config['output_directory'] == 'data/statements'

    def test_generate_filename(self, pdf_downloader):
        """Test filename generation."""
        filename = pdf_downloader.generate_filename(2025, 12)
        assert filename == '2025-12-bank-statement.pdf'

    def test_generate_filepath_with_year_organization(self, pdf_downloader):
        """Test filepath generation with year organization."""
        filepath = pdf_downloader.generate_filepath(2025, 12)

        assert '2025' in str(filepath)
        assert '2025-12-bank-statement.pdf' in str(filepath)

    def test_generate_filepath_without_year_organization(self, pdf_downloader):
        """Test filepath generation without year organization."""
        pdf_downloader.config['organize_by_year'] = False

        filepath = pdf_downloader.generate_filepath(2025, 12)

        # Should not have year subdirectory
        assert '/2025/' not in str(filepath).replace('\\', '/')
        assert '2025-12-bank-statement.pdf' in str(filepath)

    def test_is_already_downloaded_not_exists(self, pdf_downloader, tmp_path):
        """Test checking for existing file when it doesn't exist."""
        filepath = tmp_path / 'nonexistent.pdf'

        result = pdf_downloader.is_already_downloaded(filepath)

        assert result is False

    def test_is_already_downloaded_exists(self, pdf_downloader, tmp_path):
        """Test checking for existing file when it exists."""
        filepath = tmp_path / 'existing.pdf'
        filepath.touch()  # Create file

        result = pdf_downloader.is_already_downloaded(filepath)

        assert result is True

    def test_is_already_downloaded_skip_disabled(self, pdf_downloader, tmp_path):
        """Test that existing file is not skipped when skip_existing is False."""
        pdf_downloader.config['skip_existing'] = False
        filepath = tmp_path / 'existing.pdf'
        filepath.touch()

        result = pdf_downloader.is_already_downloaded(filepath)

        assert result is False  # Should not skip

    def test_download_success(self, pdf_downloader, mock_gmail_service,
                             sample_message_with_pdf, sample_pdf_data):
        """Test successful PDF download."""
        # Mock message get
        mock_get = Mock()
        mock_get.execute.return_value = sample_message_with_pdf

        # Mock attachment get
        mock_attachment_get = Mock()
        mock_attachment_get.execute.return_value = {'data': sample_pdf_data}

        # Set up service mock
        mock_users = Mock()
        mock_messages = Mock()
        mock_attachments = Mock()
        mock_attachments.get.return_value = mock_attachment_get
        mock_messages.attachments.return_value = mock_attachments
        mock_messages.get.return_value = mock_get
        mock_users.messages.return_value = mock_messages
        mock_gmail_service.users.return_value = mock_users

        filepath = pdf_downloader.download(mock_gmail_service, 'msg123', 2025, 12)

        assert filepath is not None
        assert filepath.exists()
        assert filepath.name == '2025-12-bank-statement.pdf'

        # Verify content
        assert filepath.read_bytes().startswith(b'%PDF')

    def test_download_already_exists(self, pdf_downloader, tmp_path):
        """Test download skips when file already exists."""
        # Create the file that would be downloaded
        output_dir = Path(pdf_downloader.config['output_directory'])
        year_dir = output_dir / '2025'
        year_dir.mkdir(parents=True, exist_ok=True)
        existing_file = year_dir / '2025-12-bank-statement.pdf'
        existing_file.write_text('existing content')

        filepath = pdf_downloader.download(Mock(), 'msg123', 2025, 12)

        # Should return existing file without downloading
        assert filepath == existing_file
        assert filepath.read_text() == 'existing content'

    def test_download_no_pdf_attachment(self, pdf_downloader, mock_gmail_service):
        """Test download when message has no PDF."""
        message_no_pdf = {
            'id': 'msg123',
            'payload': {
                'parts': [
                    {
                        'filename': 'document.doc',
                        'mimeType': 'application/msword'
                    }
                ]
            }
        }

        mock_get = Mock()
        mock_get.execute.return_value = message_no_pdf

        mock_users = Mock()
        mock_messages = Mock()
        mock_messages.get.return_value = mock_get
        mock_users.messages.return_value = mock_messages
        mock_gmail_service.users.return_value = mock_users

        filepath = pdf_downloader.download(mock_gmail_service, 'msg123', 2025, 12)

        assert filepath is None

    def test_find_pdf_attachment(self, pdf_downloader, mock_gmail_service,
                                sample_message_with_pdf, sample_pdf_data):
        """Test finding PDF attachment in message."""
        # Mock attachment get
        mock_attachment_get = Mock()
        mock_attachment_get.execute.return_value = {'data': sample_pdf_data}

        mock_attachments = Mock()
        mock_attachments.get.return_value = mock_attachment_get

        mock_messages = Mock()
        mock_messages.attachments.return_value = mock_attachments

        mock_users = Mock()
        mock_users.messages.return_value = mock_messages
        mock_gmail_service.users.return_value = mock_users

        pdf_data = pdf_downloader._find_pdf_attachment(
            mock_gmail_service,
            sample_message_with_pdf
        )

        assert pdf_data is not None
        assert pdf_data.startswith(b'%PDF')

    def test_find_pdf_attachment_nested(self, pdf_downloader, mock_gmail_service, sample_pdf_data):
        """Test finding PDF in nested multipart message."""
        message_nested = {
            'id': 'msg123',
            'payload': {
                'parts': [
                    {
                        'mimeType': 'multipart/alternative',
                        'parts': [
                            {
                                'filename': 'statement.pdf',
                                'body': {'attachmentId': 'att123'}
                            }
                        ]
                    }
                ]
            }
        }

        # Mock attachment get
        mock_attachment_get = Mock()
        mock_attachment_get.execute.return_value = {'data': sample_pdf_data}

        mock_attachments = Mock()
        mock_attachments.get.return_value = mock_attachment_get

        mock_messages = Mock()
        mock_messages.attachments.return_value = mock_attachments

        mock_users = Mock()
        mock_users.messages.return_value = mock_messages
        mock_gmail_service.users.return_value = mock_users

        pdf_data = pdf_downloader._find_pdf_attachment(mock_gmail_service, message_nested)

        assert pdf_data is not None
        assert pdf_data.startswith(b'%PDF')

    def test_download_batch(self, pdf_downloader, mock_gmail_service,
                           sample_message_with_pdf, sample_pdf_data):
        """Test batch downloading multiple PDFs."""
        emails = [
            {'id': 'msg1', 'year': 2025, 'month': 12},
            {'id': 'msg2', 'year': 2025, 'month': 11}
        ]

        # Mock responses
        mock_get = Mock()
        mock_get.execute.return_value = sample_message_with_pdf

        mock_attachment_get = Mock()
        mock_attachment_get.execute.return_value = {'data': sample_pdf_data}

        mock_users = Mock()
        mock_messages = Mock()
        mock_attachments = Mock()
        mock_attachments.get.return_value = mock_attachment_get
        mock_messages.attachments.return_value = mock_attachments
        mock_messages.get.return_value = mock_get
        mock_users.messages.return_value = mock_messages
        mock_gmail_service.users.return_value = mock_users

        results = pdf_downloader.download_batch(mock_gmail_service, emails)

        assert len(results) == 2
        assert results['msg1'] is not None
        assert results['msg2'] is not None
