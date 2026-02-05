"""Resume analyzer module - extracts skills, experience, and scores resumes."""

import re
from collections import Counter

# Common technical skills categorized by domain
SKILL_DATABASE = {
    "programming_languages": [
        "python", "java", "javascript", "typescript", "c++", "c#", "ruby", "go",
        "golang", "rust", "swift", "kotlin", "php", "scala", "r", "matlab",
        "perl", "shell", "bash", "powershell", "sql", "html", "css",
    ],
    "frameworks": [
        "react", "angular", "vue", "django", "flask", "fastapi", "spring",
        "express", "node.js", "nodejs", "next.js", "nextjs", "rails",
        "ruby on rails", "asp.net", ".net", "laravel", "svelte", "bootstrap",
        "tailwind", "jquery", "ember",
    ],
    "databases": [
        "mysql", "postgresql", "postgres", "mongodb", "redis", "elasticsearch",
        "sqlite", "oracle", "sql server", "dynamodb", "cassandra", "neo4j",
        "firebase", "supabase", "couchdb", "mariadb",
    ],
    "cloud_devops": [
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
        "terraform", "ansible", "jenkins", "ci/cd", "github actions",
        "gitlab ci", "circleci", "heroku", "vercel", "netlify", "nginx",
        "apache", "linux", "unix",
    ],
    "data_ml": [
        "machine learning", "deep learning", "tensorflow", "pytorch", "keras",
        "scikit-learn", "pandas", "numpy", "data analysis", "data science",
        "nlp", "natural language processing", "computer vision", "ai",
        "artificial intelligence", "tableau", "power bi", "spark", "hadoop",
        "airflow", "etl",
    ],
    "tools_practices": [
        "git", "github", "gitlab", "bitbucket", "jira", "confluence", "agile",
        "scrum", "kanban", "rest", "restful", "graphql", "api", "microservices",
        "tdd", "unit testing", "integration testing", "oauth", "jwt",
    ],
}

# Flatten skills for quick lookup
ALL_SKILLS = {}
for category, skills in SKILL_DATABASE.items():
    for skill in skills:
        ALL_SKILLS[skill.lower()] = category


def extract_skills(text: str) -> dict:
    """Extract technical skills found in the resume text.

    Args:
        text: Resume text content.

    Returns:
        Dictionary mapping skill categories to lists of found skills.
    """
    text_lower = text.lower()
    found_skills = {}

    for skill, category in ALL_SKILLS.items():
        # Use word boundary matching for short skills to avoid false positives
        if len(skill) <= 2:
            pattern = r"\b" + re.escape(skill) + r"\b"
            if re.search(pattern, text_lower):
                found_skills.setdefault(category, []).append(skill)
        else:
            if skill in text_lower:
                found_skills.setdefault(category, []).append(skill)

    # Sort skills within each category
    for category in found_skills:
        found_skills[category] = sorted(set(found_skills[category]))

    return found_skills


def extract_experience(text: str) -> list:
    """Extract work experience entries from resume text.

    Args:
        text: Resume text (ideally the experience section).

    Returns:
        List of experience entry dictionaries with dates and descriptions.
    """
    experiences = []

    # Match date ranges like "Jan 2020 - Present", "2019 - 2021", "03/2018 - 12/2020"
    date_pattern = re.compile(
        r"(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+)?\d{4}"
        r"\s*[-–—to]+\s*"
        r"(?:(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+)?\d{4}|[Pp]resent|[Cc]urrent)",
        re.IGNORECASE,
    )

    matches = list(date_pattern.finditer(text))

    for i, match in enumerate(matches):
        date_range = match.group().strip()
        start = match.start()

        # Look backwards from the date to find the job title/company (previous line)
        preceding_text = text[:start].strip()
        preceding_lines = preceding_text.split("\n")
        title_line = preceding_lines[-1].strip() if preceding_lines else ""

        # Get description text until next date match or end
        desc_start = match.end()
        desc_end = matches[i + 1].start() if i + 1 < len(matches) else len(text)

        # Get description, but trim to the preceding context of next entry
        desc_text = text[desc_start:desc_end].strip()
        desc_lines = desc_text.split("\n")
        # Remove last line if it looks like a title for the next entry
        if len(desc_lines) > 1:
            desc_lines = desc_lines[:-1]
        description = "\n".join(line.strip() for line in desc_lines if line.strip())

        experiences.append({
            "title": title_line,
            "dates": date_range,
            "description": description,
        })

    return experiences


def extract_education(text: str) -> list:
    """Extract education entries from resume text.

    Args:
        text: Resume text (ideally the education section).

    Returns:
        List of education entry dictionaries.
    """
    education = []

    degree_pattern = re.compile(
        r"((?:Bachelor|Master|Doctor|Ph\.?D|B\.?S\.?|B\.?A\.?|M\.?S\.?|M\.?A\.?|M\.?B\.?A\.?|Associate)"
        r"[^,\n]*(?:in\s+[^,\n]+)?)",
        re.IGNORECASE,
    )

    for match in degree_pattern.finditer(text):
        degree = match.group().strip()

        # Look for a year near this degree
        surrounding = text[max(0, match.start() - 100): match.end() + 100]
        year_match = re.search(r"\b(19|20)\d{2}\b", surrounding)

        education.append({
            "degree": degree,
            "year": year_match.group() if year_match else None,
        })

    return education


def calculate_years_of_experience(experiences: list) -> float:
    """Estimate total years of experience from extracted experience entries.

    Args:
        experiences: List of experience dictionaries with 'dates' field.

    Returns:
        Estimated total years of experience.
    """
    total_months = 0

    month_map = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
        "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    }

    for exp in experiences:
        dates = exp.get("dates", "")

        # Split on separator
        parts = re.split(r"\s*[-–—]\s*|\s+to\s+", dates, maxsplit=1)
        if len(parts) != 2:
            continue

        start_str, end_str = parts

        def parse_date(s):
            s = s.strip().lower()
            if s in ("present", "current"):
                return 2026, 1  # Approximate current date
            month_match = re.search(
                r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)", s
            )
            year_match = re.search(r"((?:19|20)\d{2})", s)
            month = month_map.get(month_match.group(1), 1) if month_match else 1
            year = int(year_match.group(1)) if year_match else None
            return year, month

        start_year, start_month = parse_date(start_str)
        end_year, end_month = parse_date(end_str)

        if start_year and end_year:
            months = (end_year - start_year) * 12 + (end_month - start_month)
            total_months += max(months, 0)

    return round(total_months / 12, 1)


def analyze_resume(text: str, sections: dict = None) -> dict:
    """Perform a full analysis of a resume.

    Args:
        text: Full resume text.
        sections: Pre-extracted sections dictionary (optional).

    Returns:
        Complete analysis results dictionary.
    """
    skills = extract_skills(text)

    experience_text = ""
    if sections:
        for key in ("experience", "work experience", "employment", "work history"):
            if key in sections:
                experience_text = sections[key]
                break
    if not experience_text:
        experience_text = text

    education_text = ""
    if sections:
        for key in ("education", "academic"):
            if key in sections:
                education_text = sections[key]
                break
    if not education_text:
        education_text = text

    experiences = extract_experience(experience_text)
    education = extract_education(education_text)
    years_exp = calculate_years_of_experience(experiences)

    # Count total skills found
    total_skills = sum(len(v) for v in skills.values())

    # Generate score breakdown
    score = _calculate_score(skills, experiences, education, years_exp, sections)

    return {
        "skills": skills,
        "total_skills_found": total_skills,
        "experiences": experiences,
        "education": education,
        "years_of_experience": years_exp,
        "score": score,
    }


def _calculate_score(
    skills: dict,
    experiences: list,
    education: list,
    years_exp: float,
    sections: dict = None,
) -> dict:
    """Calculate a resume quality score.

    Scores are broken down into categories out of 100 total points:
    - Skills breadth (25 pts): variety of skill categories covered
    - Skills depth (15 pts): number of skills within categories
    - Experience (25 pts): based on number of roles and years
    - Education (15 pts): based on degrees found
    - Structure (20 pts): based on sections present

    Returns:
        Dictionary with score breakdown and total.
    """
    breakdown = {}

    # Skills breadth: up to 25 points (5 per category, max 5 categories)
    categories_covered = len(skills)
    breakdown["skills_breadth"] = min(categories_covered * 5, 25)

    # Skills depth: up to 15 points
    total_skills = sum(len(v) for v in skills.values())
    breakdown["skills_depth"] = min(total_skills, 15)

    # Experience: up to 25 points
    exp_points = 0
    exp_points += min(len(experiences) * 5, 15)  # Up to 15 for number of roles
    exp_points += min(int(years_exp) * 2, 10)  # Up to 10 for years
    breakdown["experience"] = min(exp_points, 25)

    # Education: up to 15 points
    edu_points = min(len(education) * 8, 15)
    breakdown["education"] = edu_points

    # Structure: up to 20 points
    if sections:
        important_sections = [
            "contact", "summary", "objective", "profile",
            "experience", "work experience", "employment",
            "education", "skills", "technical skills",
        ]
        found_sections = sum(
            1 for s in important_sections if s in sections
        )
        breakdown["structure"] = min(found_sections * 4, 20)
    else:
        breakdown["structure"] = 5  # Minimal score if no sections detected

    breakdown["total"] = sum(breakdown.values())

    return breakdown


def get_recommendations(analysis: dict) -> list:
    """Generate improvement recommendations based on the analysis.

    Args:
        analysis: Results from analyze_resume().

    Returns:
        List of recommendation strings.
    """
    recommendations = []
    score = analysis.get("score", {})

    if score.get("skills_breadth", 0) < 15:
        missing_categories = set(SKILL_DATABASE.keys()) - set(analysis["skills"].keys())
        if missing_categories:
            readable = [c.replace("_", " ").title() for c in missing_categories]
            recommendations.append(
                f"Consider adding skills in: {', '.join(readable)}."
            )

    if score.get("skills_depth", 0) < 10:
        recommendations.append(
            "Add more specific technical skills to demonstrate deeper expertise."
        )

    if score.get("experience", 0) < 15:
        recommendations.append(
            "Expand your experience section with more detail about roles, "
            "responsibilities, and quantifiable achievements."
        )

    if score.get("education", 0) < 8:
        recommendations.append(
            "Ensure your education section clearly lists your degree(s), "
            "institution(s), and graduation year(s)."
        )

    if score.get("structure", 0) < 12:
        recommendations.append(
            "Improve resume structure by adding clear section headers "
            "(Summary, Experience, Education, Skills)."
        )

    if analysis.get("years_of_experience", 0) > 0 and not analysis.get("education"):
        recommendations.append(
            "Consider adding relevant certifications or continuing education."
        )

    total = score.get("total", 0)
    if total >= 80:
        recommendations.append(
            "Strong resume overall! Focus on tailoring it to specific job descriptions."
        )
    elif total >= 60:
        recommendations.append(
            "Good foundation. Adding quantifiable achievements (metrics, percentages, "
            "revenue impact) will strengthen your resume."
        )
    else:
        recommendations.append(
            "Consider restructuring your resume with clear sections and "
            "adding more specific, measurable accomplishments."
        )

    return recommendations
