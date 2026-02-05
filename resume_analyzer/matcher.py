"""Job description matcher - compares resume skills against job requirements."""

import re
from .analyzer import extract_skills, ALL_SKILLS


def parse_job_description(text: str) -> dict:
    """Parse a job description to extract requirements.

    Args:
        text: Job description text.

    Returns:
        Dictionary with required skills, nice-to-have skills, and experience level.
    """
    text_lower = text.lower()

    # Extract required skills
    required_skills = extract_skills(text)

    # Try to find required years of experience
    years_match = re.search(
        r"(\d+)\+?\s*(?:years?|yrs?)[\s]*(?:of)?\s*(?:experience|exp)",
        text_lower,
    )
    min_years = int(years_match.group(1)) if years_match else None

    # Detect experience level from keywords
    experience_level = _detect_experience_level(text_lower, min_years)

    # Extract soft skills / requirements
    soft_skills = _extract_soft_skills(text_lower)

    return {
        "required_skills": required_skills,
        "min_years_experience": min_years,
        "experience_level": experience_level,
        "soft_skills": soft_skills,
    }


def _detect_experience_level(text: str, min_years: int = None) -> str:
    """Detect the experience level from job description text."""
    senior_keywords = ["senior", "lead", "principal", "staff", "architect", "director"]
    mid_keywords = ["mid-level", "mid level", "intermediate"]
    junior_keywords = ["junior", "entry-level", "entry level", "associate", "intern", "graduate"]

    for kw in senior_keywords:
        if kw in text:
            return "senior"
    for kw in mid_keywords:
        if kw in text:
            return "mid"
    for kw in junior_keywords:
        if kw in text:
            return "junior"

    # Fall back to years-based detection
    if min_years is not None:
        if min_years >= 8:
            return "senior"
        elif min_years >= 4:
            return "mid"
        elif min_years >= 0:
            return "junior"

    return "unknown"


def _extract_soft_skills(text: str) -> list:
    """Extract soft skills mentioned in a job description."""
    soft_skill_list = [
        "communication", "teamwork", "leadership", "problem solving",
        "problem-solving", "critical thinking", "time management",
        "collaboration", "adaptability", "attention to detail",
        "project management", "mentoring", "presentation",
        "analytical", "organizational", "creative", "self-motivated",
        "proactive", "stakeholder management",
    ]
    return sorted(set(s for s in soft_skill_list if s in text))


def match_resume_to_job(resume_analysis: dict, job_requirements: dict) -> dict:
    """Match a resume analysis against job requirements.

    Args:
        resume_analysis: Results from analyzer.analyze_resume().
        job_requirements: Results from parse_job_description().

    Returns:
        Match results with scores and gap analysis.
    """
    resume_skills = resume_analysis.get("skills", {})
    job_skills = job_requirements.get("required_skills", {})

    # Flatten skill lists for comparison
    resume_skill_set = set()
    for skills_list in resume_skills.values():
        resume_skill_set.update(s.lower() for s in skills_list)

    job_skill_set = set()
    for skills_list in job_skills.values():
        job_skill_set.update(s.lower() for s in skills_list)

    # Calculate matches
    matching_skills = resume_skill_set & job_skill_set
    missing_skills = job_skill_set - resume_skill_set
    extra_skills = resume_skill_set - job_skill_set

    # Skill match percentage
    if job_skill_set:
        skill_match_pct = round(len(matching_skills) / len(job_skill_set) * 100, 1)
    else:
        skill_match_pct = 0.0

    # Experience match
    experience_match = _evaluate_experience_match(
        resume_analysis.get("years_of_experience", 0),
        job_requirements.get("min_years_experience"),
    )

    # Overall match score
    overall_score = _calculate_overall_match(
        skill_match_pct, experience_match, matching_skills, job_skill_set
    )

    # Categorize missing skills
    missing_by_category = {}
    for skill in missing_skills:
        category = ALL_SKILLS.get(skill, "other")
        missing_by_category.setdefault(category, []).append(skill)

    return {
        "overall_score": overall_score,
        "skill_match_percentage": skill_match_pct,
        "matching_skills": sorted(matching_skills),
        "missing_skills": sorted(missing_skills),
        "missing_skills_by_category": missing_by_category,
        "extra_skills": sorted(extra_skills),
        "experience_match": experience_match,
        "recommendations": _generate_match_recommendations(
            skill_match_pct, missing_by_category, experience_match
        ),
    }


def _evaluate_experience_match(candidate_years: float, required_years: int = None) -> dict:
    """Evaluate how well experience matches requirements."""
    if required_years is None:
        return {"status": "not_specified", "message": "No specific experience requirement found."}

    if candidate_years >= required_years:
        return {
            "status": "meets",
            "message": f"Meets requirement: {candidate_years} years (requires {required_years}+).",
        }
    elif candidate_years >= required_years * 0.7:
        return {
            "status": "close",
            "message": (
                f"Close to requirement: {candidate_years} years "
                f"(requires {required_years}+). Skills may compensate."
            ),
        }
    else:
        return {
            "status": "below",
            "message": (
                f"Below requirement: {candidate_years} years "
                f"(requires {required_years}+)."
            ),
        }


def _calculate_overall_match(
    skill_pct: float,
    experience_match: dict,
    matching_skills: set,
    job_skills: set,
) -> float:
    """Calculate an overall match score (0-100)."""
    # Skill match is 70% of the score
    score = skill_pct * 0.7

    # Experience match is 30% of the score
    exp_status = experience_match.get("status", "not_specified")
    if exp_status == "meets":
        score += 30
    elif exp_status == "close":
        score += 20
    elif exp_status == "below":
        score += 5
    else:
        # If not specified, give benefit of the doubt
        score += 15

    return round(min(score, 100), 1)


def _generate_match_recommendations(
    skill_pct: float,
    missing_by_category: dict,
    experience_match: dict,
) -> list:
    """Generate recommendations for improving job match."""
    recommendations = []

    if skill_pct < 50:
        recommendations.append(
            "Significant skill gaps detected. This role may require upskilling in "
            "several areas before applying."
        )
    elif skill_pct < 75:
        recommendations.append(
            "Moderate skill match. Consider highlighting transferable skills "
            "and relevant project experience in your application."
        )
    else:
        recommendations.append(
            "Strong skill match! Tailor your resume to emphasize the matching skills."
        )

    # Recommend by category
    for category, skills in missing_by_category.items():
        readable_category = category.replace("_", " ").title()
        skill_list = ", ".join(skills[:5])
        recommendations.append(
            f"Gap in {readable_category}: consider learning {skill_list}."
        )

    exp_status = experience_match.get("status")
    if exp_status == "below":
        recommendations.append(
            "Consider highlighting internships, freelance work, or personal projects "
            "to supplement your experience."
        )
    elif exp_status == "close":
        recommendations.append(
            "Your experience is close to the requirement. Emphasize leadership, "
            "complexity of projects, and impact in your descriptions."
        )

    return recommendations
