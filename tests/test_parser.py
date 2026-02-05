"""Tests for the resume parser module."""

import os
import pytest

from resume_analyzer.parser import (
    parse_resume,
    extract_sections,
    extract_contact_info,
)

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "..", "samples")
SAMPLE_RESUME = os.path.join(SAMPLES_DIR, "sample_resume.txt")


class TestParseResume:
    def test_parse_text_file(self):
        text = parse_resume(SAMPLE_RESUME)
        assert isinstance(text, str)
        assert len(text) > 0
        assert "John Smith" in text

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            parse_resume("/nonexistent/file.txt")

    def test_unsupported_format(self, tmp_path):
        unsupported = tmp_path / "resume.xyz"
        unsupported.write_text("content")
        with pytest.raises(ValueError, match="Unsupported file format"):
            parse_resume(str(unsupported))

    def test_parse_empty_text_file(self, tmp_path):
        empty_file = tmp_path / "empty.txt"
        empty_file.write_text("")
        text = parse_resume(str(empty_file))
        assert text == ""


class TestExtractSections:
    def test_extract_sections_from_sample(self):
        text = parse_resume(SAMPLE_RESUME)
        sections = extract_sections(text)
        assert isinstance(sections, dict)
        assert len(sections) > 0

    def test_finds_common_sections(self):
        text = parse_resume(SAMPLE_RESUME)
        sections = extract_sections(text)
        section_keys = set(sections.keys())
        # Should find at least some of these
        expected = {"summary", "experience", "education", "skills"}
        found = section_keys & expected
        assert len(found) >= 3, f"Expected at least 3 sections, found: {found}"

    def test_contact_section_extracted(self):
        text = parse_resume(SAMPLE_RESUME)
        sections = extract_sections(text)
        assert "contact" in sections
        assert "John Smith" in sections["contact"]

    def test_no_sections_returns_full_text(self):
        text = "Just a plain paragraph with no section headers at all."
        sections = extract_sections(text)
        assert "full_text" in sections

    def test_sections_have_content(self):
        text = parse_resume(SAMPLE_RESUME)
        sections = extract_sections(text)
        for name, content in sections.items():
            assert len(content.strip()) > 0, f"Section '{name}' is empty"


class TestExtractContactInfo:
    def test_extract_email(self):
        text = "Contact: john.smith@email.com"
        contact = extract_contact_info(text)
        assert contact.get("email") == "john.smith@email.com"

    def test_extract_phone(self):
        text = "Phone: (555) 123-4567"
        contact = extract_contact_info(text)
        assert "phone" in contact
        assert "555" in contact["phone"]

    def test_extract_linkedin(self):
        text = "linkedin.com/in/johnsmith"
        contact = extract_contact_info(text)
        assert "linkedin" in contact

    def test_extract_github(self):
        text = "github.com/johnsmith"
        contact = extract_contact_info(text)
        assert "github" in contact

    def test_extract_multiple_fields(self):
        text = parse_resume(SAMPLE_RESUME)
        # Use first 500 chars which contains contact info
        contact = extract_contact_info(text[:500])
        assert "email" in contact
        assert "phone" in contact

    def test_no_contact_info(self):
        contact = extract_contact_info("No contact information here.")
        assert len(contact) == 0
