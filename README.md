# ai-interview-prep-workshop

A resume analyzer tool that parses resumes, extracts skills and experience, scores resume quality, and matches resumes against job descriptions.

## Features

- **Resume Parsing** - Supports PDF, DOCX, and plain text formats
- **Section Detection** - Identifies Summary, Experience, Education, Skills, and other sections
- **Contact Extraction** - Pulls email, phone, LinkedIn, and GitHub from resumes
- **Skill Extraction** - Detects 100+ technical skills across 6 categories (languages, frameworks, databases, cloud/DevOps, data/ML, tools)
- **Experience Analysis** - Extracts work history and estimates years of experience
- **Resume Scoring** - Scores resumes on a 100-point scale across 5 dimensions
- **Job Matching** - Compares resume skills against job description requirements with gap analysis
- **Recommendations** - Generates actionable improvement suggestions

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Analyze a Resume

```bash
python -m resume_analyzer.cli analyze samples/sample_resume.txt
```

Output as JSON:

```bash
python -m resume_analyzer.cli analyze samples/sample_resume.txt --json
```

### Match Resume Against Job Description

```bash
python -m resume_analyzer.cli match samples/sample_resume.txt samples/sample_job_description.txt
```

Output as JSON:

```bash
python -m resume_analyzer.cli match samples/sample_resume.txt samples/sample_job_description.txt --json
```

## Scoring Breakdown

| Category | Max Points | Description |
|---|---|---|
| Skills Breadth | 25 | Variety of skill categories covered |
| Skills Depth | 15 | Number of specific skills listed |
| Experience | 25 | Number of roles and years of experience |
| Education | 15 | Degrees and qualifications found |
| Structure | 20 | Clear section headers and organization |
| **Total** | **100** | |

## Project Structure

```
resume_analyzer/
  __init__.py         # Package init
  parser.py           # Resume file parsing and section extraction
  analyzer.py         # Skill extraction, scoring, and recommendations
  matcher.py          # Job description parsing and resume-job matching
  cli.py              # Command-line interface
tests/
  test_parser.py      # Parser tests
  test_analyzer.py    # Analyzer tests
  test_matcher.py     # Matcher tests
samples/
  sample_resume.txt        # Example resume
  sample_job_description.txt  # Example job description
```

## Running Tests

```bash
pytest tests/ -v
```
