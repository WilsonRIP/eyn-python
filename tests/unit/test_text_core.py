"""Tests for text processing utilities."""

import pytest
from eyn_python.text.core import (
    extract_emails,
    extract_urls,
    clean_whitespace,
    remove_punctuation,
)


class TestExtractEmails:
    """Test email extraction from text."""

    def test_extracts_single_email(self):
        """Test extracting a single email."""
        text = "Contact me at user@example.com for more info."
        emails = extract_emails(text)
        assert "user@example.com" in emails
        assert len(emails) == 1

    def test_extracts_multiple_emails(self):
        """Test extracting multiple emails."""
        text = "Email admin@site.com or support@site.org"
        emails = extract_emails(text)
        assert "admin@site.com" in emails
        assert "support@site.org" in emails
        assert len(emails) == 2

    def test_no_emails_returns_empty(self):
        """Test text without emails returns empty list."""
        text = "This text has no email addresses."
        emails = extract_emails(text)
        assert len(emails) == 0

    def test_complex_email_formats(self):
        """Test various email formats."""
        text = "test.user+tag@sub.domain.com"
        emails = extract_emails(text)
        assert len(emails) >= 1


class TestExtractURLs:
    """Test URL extraction from text."""

    def test_extracts_http_url(self):
        """Test extracting HTTP URLs."""
        text = "Visit http://example.com for more info."
        urls = extract_urls(text)
        assert any("example.com" in url for url in urls)

    def test_extracts_https_url(self):
        """Test extracting HTTPS URLs."""
        text = "Check out https://secure.example.com"
        urls = extract_urls(text)
        assert any("secure.example.com" in url for url in urls)

    def test_extracts_multiple_urls(self):
        """Test extracting multiple URLs."""
        text = "Visit https://site1.com and http://site2.org"
        urls = extract_urls(text)
        assert len(urls) >= 2

    def test_no_urls_returns_empty(self):
        """Test text without URLs returns empty list."""
        text = "This text has no URLs whatsoever."
        urls = extract_urls(text)
        assert len(urls) == 0


class TestCleanWhitespace:
    """Test whitespace cleaning."""

    def test_removes_extra_spaces(self):
        """Test removing extra spaces."""
        text = "Hello    world   !"
        result = clean_whitespace(text)
        assert "  " not in result
        assert result == "Hello world !"

    def test_removes_leading_trailing(self):
        """Test removing leading and trailing whitespace."""
        text = "   Hello world   "
        result = clean_whitespace(text)
        assert not result.startswith(" ")
        assert not result.endswith(" ")

    def test_normalizes_newlines(self):
        """Test normalizing newlines."""
        text = "Line1\n\n\nLine2"
        result = clean_whitespace(text)
        assert "\n\n\n" not in result

    def test_empty_string(self):
        """Test cleaning empty string."""
        result = clean_whitespace("")
        assert result == ""


class TestRemovePunctuation:
    """Test punctuation removal."""

    def test_removes_common_punctuation(self):
        """Test removing common punctuation marks."""
        text = "Hello, world! How are you?"
        result = remove_punctuation(text)
        assert "," not in result
        assert "!" not in result
        assert "?" not in result

    def test_preserves_alphanumeric(self):
        """Test that alphanumeric characters are preserved."""
        text = "Test123 with numbers"
        result = remove_punctuation(text)
        assert "Test123" in result or "Test" in result
        assert "numbers" in result

    def test_empty_string(self):
        """Test removing punctuation from empty string."""
        result = remove_punctuation("")
        assert result == ""

    def test_only_punctuation(self):
        """Test string with only punctuation."""
        text = "!@#$%^&*()"
        result = remove_punctuation(text)
        # Should be empty or only whitespace
        assert result.strip() == ""
