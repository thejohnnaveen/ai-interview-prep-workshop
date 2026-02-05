"""Resume parser module - extracts text from PDF, DOCX, and plain text resumes."""

import os
import re


def parse_resume(file_path: str) -> str:
    """Parse a resume file and return its text content.

    Supports PDF, DOCX, and plain text (.txt) formats.

    Args:
        file_path: Path to the resume file.

    Returns:
        Extracted text content from the resume.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file format is not supported.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Resume file not found: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return _parse_pdf(file_path)
    elif ext == ".docx":
        return _parse_docx(file_path)
    elif ext == ".txt":
        return _parse_text(file_path)
    else:
        raise ValueError(
            f"Unsupported file format: '{ext}'. Supported formats: .pdf, .docx, .txt"
        )


def _parse_pdf(file_path: str) -> str:
    """Extract text from a PDF file."""
    try:
        import pdfplumber
    except ImportError:
        raise ImportError(
            "pdfplumber is required for PDF parsing. Install it with: pip install pdfplumber"
        )

    text_parts = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

    return "\n".join(text_parts)


def _parse_docx(file_path: str) -> str:
    """Extract text from a DOCX file."""
    try:
        import docx
    except ImportError:
        raise ImportError(
            "python-docx is required for DOCX parsing. Install it with: pip install python-docx"
        )

    doc = docx.Document(file_path)
    return "\n".join(paragraph.text for paragraph in doc.paragraphs if paragraph.text)


def _parse_text(file_path: str) -> str:
    """Read text from a plain text file."""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def extract_sections(text: str) -> dict:
    """Extract common resume sections from raw text.

    Identifies sections like Summary, Experience, Education, Skills, etc.

    Args:
        text: Raw resume text.

    Returns:
        Dictionary mapping section names to their content.
    """
    section_headers = [
        "summary",
        "objective",
        "profile",
        "experience",
        "work experience",
        "employment",
        "work history",
        "education",
        "academic",
        "skills",
        "technical skills",
        "core competencies",
        "projects",
        "certifications",
        "certificates",
        "awards",
        "honors",
        "publications",
        "languages",
        "volunteer",
        "interests",
        "references",
    ]

    # Build a regex pattern to match section headers
    header_pattern = re.compile(
        r"^[\s]*(" + "|".join(re.escape(h) for h in section_headers) + r")[\s]*[:\-]?\s*$",
        re.IGNORECASE | re.MULTILINE,
    )

    matches = list(header_pattern.finditer(text))

    if not matches:
        return {"full_text": text}

    sections = {}

    # Extract content before the first section header as "header" (name, contact info)
    first_match_start = matches[0].start()
    if first_match_start > 0:
        header_text = text[:first_match_start].strip()
        if header_text:
            sections["contact"] = header_text

    # Extract each section
    for i, match in enumerate(matches):
        section_name = match.group(1).strip().lower()
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        content = text[start:end].strip()
        if content:
            sections[section_name] = content

    return sections


def extract_contact_info(text: str) -> dict:
    """Extract contact information from resume text.

    Args:
        text: Raw resume text (typically the header/contact section).

    Returns:
        Dictionary with extracted contact fields (email, phone, linkedin, github).
    """
    contact = {}

    # Email
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    if email_match:
        contact["email"] = email_match.group()

    # Phone number
    phone_match = re.search(
        r"(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", text
    )
    if phone_match:
        contact["phone"] = phone_match.group()

    # LinkedIn
    linkedin_match = re.search(
        r"linkedin\.com/in/([\w-]+)", text, re.IGNORECASE
    )
    if linkedin_match:
        contact["linkedin"] = linkedin_match.group(1)

    # GitHub
    github_match = re.search(
        r"github\.com/([\w-]+)", text, re.IGNORECASE
    )
    if github_match:
        contact["github"] = github_match.group(1)

    return contact
