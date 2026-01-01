"""
PDF Downloader Module

Downloads PDF attachments from Gmail and organizes them by year/month.
"""

import json
import logging
import base64
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)


class PDFDownloader:
    """Download and organize PDF attachments from Gmail."""

    def __init__(self, config_path: str = 'config/download_settings.json'):
        """
        Initialize PDF downloader.

        Args:
            config_path: Path to download settings configuration
        """
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """
        Load download settings configuration.

        Returns:
            Configuration dictionary
        """
        if not Path(self.config_path).exists():
            logger.warning(f"Config file not found: {self.config_path}, using defaults")
            return {
                'output_directory': 'data/statements',
                'naming_pattern': '{year}-{month:02d}-bank-statement.pdf',
                'organize_by_year': True,
                'skip_existing': True
            }

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            logger.info(f"Loaded download settings from {self.config_path}")
            return config
        except Exception as e:
            logger.error(f"Failed to load config: {e}", exc_info=True)
            raise

    def generate_filename(self, year: int, month: int) -> str:
        """
        Generate filename based on naming pattern.

        Args:
            year: Year (e.g., 2025)
            month: Month (1-12)

        Returns:
            Filename string
        """
        pattern = self.config.get('naming_pattern', '{year}-{month:02d}-bank-statement.pdf')
        return pattern.format(year=year, month=month)

    def generate_filepath(self, year: int, month: int) -> Path:
        """
        Generate full filepath including directory organization.

        Args:
            year: Year
            month: Month

        Returns:
            Path object for the file
        """
        base_dir = Path(self.config.get('output_directory', 'data/statements'))

        if self.config.get('organize_by_year', True):
            directory = base_dir / str(year)
        else:
            directory = base_dir

        filename = self.generate_filename(year, month)
        return directory / filename

    def is_already_downloaded(self, filepath: Path) -> bool:
        """
        Check if file already exists.

        Args:
            filepath: Path to check

        Returns:
            True if file exists and skip_existing is True
        """
        if not self.config.get('skip_existing', True):
            return False

        exists = filepath.exists()
        if exists:
            logger.info(f"File already exists, skipping: {filepath}")
        return exists

    def download(self, service, email_id: str, year: int, month: int) -> Optional[Path]:
        """
        Download PDF attachment from Gmail message.

        Args:
            service: Authenticated Gmail API service
            email_id: Gmail message ID
            year: Year for filename
            month: Month for filename

        Returns:
            Path to downloaded file, or None if skipped/failed
        """
        filepath = self.generate_filepath(year, month)

        # Check if already downloaded
        if self.is_already_downloaded(filepath):
            return filepath

        try:
            # Get message with full payload
            message = service.users().messages().get(
                userId='me',
                id=email_id,
                format='full'
            ).execute()

            # Find PDF attachment
            attachment_data = self._find_pdf_attachment(service, message)

            if not attachment_data:
                logger.error(f"No PDF attachment found in message {email_id}")
                return None

            # Create directory if needed
            filepath.parent.mkdir(parents=True, exist_ok=True)

            # Save PDF
            with open(filepath, 'wb') as f:
                f.write(attachment_data)

            logger.info(f"Downloaded PDF: {filepath}")
            return filepath

        except HttpError as e:
            logger.error(f"Failed to download attachment from {email_id}: {e}", exc_info=True)
            return None
        except Exception as e:
            logger.error(f"Unexpected error downloading {email_id}: {e}", exc_info=True)
            return None

    def _find_pdf_attachment(self, service, message: Dict[str, Any]) -> Optional[bytes]:
        """
        Find and download PDF attachment from message.

        Args:
            service: Gmail API service
            message: Gmail message object

        Returns:
            PDF data as bytes, or None if not found
        """
        try:
            parts = message['payload'].get('parts', [])

            for part in parts:
                filename = part.get('filename', '')

                if filename.lower().endswith('.pdf'):
                    # Get attachment data
                    if 'attachmentId' in part['body']:
                        attachment_id = part['body']['attachmentId']
                        attachment = service.users().messages().attachments().get(
                            userId='me',
                            messageId=message['id'],
                            id=attachment_id
                        ).execute()

                        data = attachment['data']
                        # Decode base64url
                        file_data = base64.urlsafe_b64decode(data)
                        logger.debug(f"Found PDF attachment: {filename} ({len(file_data)} bytes)")
                        return file_data

            # Check nested parts (multipart messages)
            for part in parts:
                if part.get('mimeType', '').startswith('multipart/'):
                    nested_parts = part.get('parts', [])
                    for nested_part in nested_parts:
                        filename = nested_part.get('filename', '')
                        if filename.lower().endswith('.pdf'):
                            if 'attachmentId' in nested_part['body']:
                                attachment_id = nested_part['body']['attachmentId']
                                attachment = service.users().messages().attachments().get(
                                    userId='me',
                                    messageId=message['id'],
                                    id=attachment_id
                                ).execute()

                                data = attachment['data']
                                file_data = base64.urlsafe_b64decode(data)
                                logger.debug(f"Found PDF in nested part: {filename}")
                                return file_data

            logger.warning(f"No PDF attachment found in message {message['id']}")
            return None

        except Exception as e:
            logger.error(f"Error finding PDF attachment: {e}", exc_info=True)
            return None

    def download_batch(self, service, emails: list) -> Dict[str, Optional[Path]]:
        """
        Download PDFs for multiple emails.

        Args:
            service: Gmail API service
            emails: List of email metadata dicts (from EmailFilter)

        Returns:
            Dictionary mapping email_id to downloaded filepath
        """
        results = {}

        for email in emails:
            email_id = email['id']
            year = email['year']
            month = email['month']

            logger.info(f"Downloading {year}-{month:02d} (email: {email_id})")

            filepath = self.download(service, email_id, year, month)
            results[email_id] = filepath

        successful = sum(1 for p in results.values() if p is not None)
        logger.info(f"Downloaded {successful}/{len(emails)} PDFs")

        return results
