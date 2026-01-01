"""
Email Filter Module

Searches Gmail for monthly bank statement emails.
"""

import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path

from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)


class EmailFilter:
    """Filter Gmail emails to find bank statements."""

    def __init__(self, config_path: str = 'config/email_filters.json'):
        """
        Initialize email filter.

        Args:
            config_path: Path to email filter configuration JSON
        """
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """
        Load email filter configuration.

        Returns:
            Configuration dictionary
        """
        if not Path(self.config_path).exists():
            logger.warning(f"Config file not found: {self.config_path}, using defaults")
            return {
                'sender': '',
                'subject_keywords': ['izvod', 'statement'],
                'attachment_extension': '.pdf',
                'one_per_month': True
            }

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            logger.info(f"Loaded email filter config from {self.config_path}")
            return config
        except Exception as e:
            logger.error(f"Failed to load config: {e}", exc_info=True)
            raise

    def build_query(self, date_range: Optional[Tuple[str, str]] = None) -> str:
        """
        Build Gmail search query from configuration.

        Args:
            date_range: Optional tuple of (start_date, end_date) in YYYY-MM-DD format

        Returns:
            Gmail query string
        """
        query_parts = []

        # Sender filter
        if self.config.get('sender'):
            query_parts.append(f"from:{self.config['sender']}")

        # Subject keywords (OR condition)
        subject_keywords = self.config.get('subject_keywords', [])
        if subject_keywords:
            subject_query = ' OR '.join([f'subject:"{kw}"' for kw in subject_keywords])
            query_parts.append(f"({subject_query})")

        # Attachment filter
        if self.config.get('attachment_extension'):
            ext = self.config['attachment_extension'].replace('.', '')
            query_parts.append(f"filename:{ext}")

        query_parts.append("has:attachment")

        # Date range filter
        if date_range:
            start_date, end_date = date_range
            query_parts.append(f"after:{start_date}")
            query_parts.append(f"before:{end_date}")

        query = ' '.join(query_parts)
        logger.debug(f"Gmail query: {query}")
        return query

    def search(self, service, date_range: Optional[Tuple[str, str]] = None) -> List[Dict[str, Any]]:
        """
        Search for bank statement emails.

        Args:
            service: Authenticated Gmail API service
            date_range: Optional date range tuple (start_date, end_date)

        Returns:
            List of email metadata dictionaries
        """
        query = self.build_query(date_range)

        try:
            logger.info(f"Searching Gmail with query: {query}")

            # Search for messages
            results = service.users().messages().list(
                userId='me',
                q=query
            ).execute()

            messages = results.get('messages', [])
            logger.info(f"Found {len(messages)} matching emails")

            if not messages:
                logger.warning("No emails found matching criteria")
                return []

            # Get full message details
            email_list = []
            for msg in messages:
                try:
                    message = service.users().messages().get(
                        userId='me',
                        id=msg['id'],
                        format='metadata',
                        metadataHeaders=['From', 'Subject', 'Date']
                    ).execute()

                    metadata = self._extract_metadata(message)
                    if metadata:
                        email_list.append(metadata)

                except HttpError as e:
                    logger.warning(f"Failed to fetch message {msg['id']}: {e}")
                    continue

            logger.info(f"Retrieved metadata for {len(email_list)} emails")

            # Filter to one per month if configured
            if self.config.get('one_per_month', True):
                email_list = self._filter_one_per_month(email_list)

            return email_list

        except HttpError as e:
            logger.error(f"Gmail API error: {e}", exc_info=True)
            raise

    def _extract_metadata(self, message: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Extract relevant metadata from Gmail message.

        Args:
            message: Gmail message object

        Returns:
            Metadata dictionary or None if extraction fails
        """
        try:
            headers = {h['name']: h['value'] for h in message['payload']['headers']}

            # Parse date
            date_str = headers.get('Date', '')
            try:
                # Gmail dates are in RFC 2822 format
                from email.utils import parsedate_to_datetime
                date = parsedate_to_datetime(date_str)
            except Exception:
                logger.warning(f"Failed to parse date: {date_str}")
                date = datetime.now()

            # Calculate statement month (bank sends previous month's statement)
            # Email received in June = May statement
            statement_year = date.year
            statement_month = date.month - 1
            if statement_month == 0:  # January email = December statement of previous year
                statement_month = 12
                statement_year -= 1

            # Check for PDF attachment
            has_pdf = self._has_pdf_attachment(message)

            metadata = {
                'id': message['id'],
                'date': date.strftime('%Y-%m-%d'),
                'year': statement_year,
                'month': statement_month,
                'subject': headers.get('Subject', ''),
                'from': headers.get('From', ''),
                'has_pdf': has_pdf
            }

            return metadata

        except Exception as e:
            logger.error(f"Failed to extract metadata: {e}", exc_info=True)
            return None

    def _has_pdf_attachment(self, message: Dict[str, Any]) -> bool:
        """
        Check if message has PDF attachment.

        Args:
            message: Gmail message object

        Returns:
            True if PDF attachment exists
        """
        try:
            parts = message['payload'].get('parts', [])
            for part in parts:
                filename = part.get('filename', '')
                if filename.lower().endswith('.pdf'):
                    return True
            return False
        except Exception:
            return False

    def _filter_one_per_month(self, emails: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter to keep only one email per month (most recent).

        Args:
            emails: List of email metadata

        Returns:
            Filtered list with one email per month
        """
        # Group by year-month
        by_month = {}
        for email in emails:
            key = (email['year'], email['month'])
            if key not in by_month:
                by_month[key] = []
            by_month[key].append(email)

        # Keep most recent per month
        filtered = []
        for key, month_emails in by_month.items():
            if len(month_emails) > 1:
                logger.warning(
                    f"Found {len(month_emails)} emails for {key[0]}-{key[1]:02d}, "
                    f"keeping most recent"
                )
            # Sort by date and take most recent
            most_recent = sorted(month_emails, key=lambda e: e['date'], reverse=True)[0]
            filtered.append(most_recent)

        # Sort by date
        filtered.sort(key=lambda e: e['date'], reverse=True)

        logger.info(f"Filtered to {len(filtered)} emails (one per month)")
        return filtered

    def get_months_for_processing(self, emails: List[Dict[str, Any]]) -> List[Tuple[int, int]]:
        """
        Get list of (year, month) tuples from emails.

        Args:
            emails: List of email metadata

        Returns:
            List of (year, month) tuples sorted by date
        """
        months = [(e['year'], e['month']) for e in emails]
        months = sorted(set(months))  # Remove duplicates and sort
        logger.info(f"Identified {len(months)} months for processing")
        return months
