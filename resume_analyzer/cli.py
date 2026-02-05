"""Command-line interface for the Resume Analyzer tool."""

import argparse
import json
import sys
import os

from .parser import parse_resume, extract_sections, extract_contact_info
from .analyzer import analyze_resume, get_recommendations
from .matcher import parse_job_description, match_resume_to_job


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        prog="resume-analyzer",
        description="Analyze resumes, extract skills, and match against job descriptions.",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Analyze command
    analyze_parser = subparsers.add_parser(
        "analyze", help="Analyze a resume file"
    )
    analyze_parser.add_argument(
        "resume", help="Path to resume file (PDF, DOCX, or TXT)"
    )
    analyze_parser.add_argument(
        "--json", action="store_true", dest="output_json",
        help="Output results as JSON"
    )

    # Match command
    match_parser = subparsers.add_parser(
        "match", help="Match a resume against a job description"
    )
    match_parser.add_argument(
        "resume", help="Path to resume file (PDF, DOCX, or TXT)"
    )
    match_parser.add_argument(
        "job", help="Path to job description file (TXT)"
    )
    match_parser.add_argument(
        "--json", action="store_true", dest="output_json",
        help="Output results as JSON"
    )

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    if args.command == "analyze":
        run_analyze(args)
    elif args.command == "match":
        run_match(args)


def run_analyze(args):
    """Run the analyze command."""
    try:
        text = parse_resume(args.resume)
    except (FileNotFoundError, ValueError, ImportError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    sections = extract_sections(text)
    contact = extract_contact_info(
        sections.get("contact", text[:500])
    )
    analysis = analyze_resume(text, sections)
    recommendations = get_recommendations(analysis)

    if args.output_json:
        output = {
            "contact": contact,
            "sections_found": list(sections.keys()),
            **analysis,
            "recommendations": recommendations,
        }
        print(json.dumps(output, indent=2))
    else:
        _print_analysis(contact, sections, analysis, recommendations)


def run_match(args):
    """Run the match command."""
    try:
        resume_text = parse_resume(args.resume)
    except (FileNotFoundError, ValueError, ImportError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        with open(args.job, "r", encoding="utf-8") as f:
            job_text = f.read()
    except FileNotFoundError:
        print(f"Error: Job description file not found: {args.job}", file=sys.stderr)
        sys.exit(1)

    sections = extract_sections(resume_text)
    resume_analysis = analyze_resume(resume_text, sections)
    job_requirements = parse_job_description(job_text)
    match_results = match_resume_to_job(resume_analysis, job_requirements)

    if args.output_json:
        print(json.dumps(match_results, indent=2))
    else:
        _print_match_results(match_results, job_requirements)


def _print_analysis(contact, sections, analysis, recommendations):
    """Print analysis results in a readable format."""
    print("=" * 60)
    print("  RESUME ANALYSIS REPORT")
    print("=" * 60)

    # Contact info
    if contact:
        print("\n--- Contact Information ---")
        for key, value in contact.items():
            print(f"  {key.title()}: {value}")

    # Sections found
    print(f"\n--- Sections Detected ({len(sections)}) ---")
    for section_name in sections:
        print(f"  - {section_name.title()}")

    # Skills
    skills = analysis.get("skills", {})
    total_skills = analysis.get("total_skills_found", 0)
    print(f"\n--- Skills Found ({total_skills}) ---")
    for category, skill_list in skills.items():
        readable = category.replace("_", " ").title()
        print(f"  {readable}: {', '.join(skill_list)}")

    # Experience
    experiences = analysis.get("experiences", [])
    years = analysis.get("years_of_experience", 0)
    print(f"\n--- Experience ({years} years estimated) ---")
    if experiences:
        for exp in experiences:
            title = exp.get("title", "Unknown Role")
            dates = exp.get("dates", "")
            print(f"  - {title} ({dates})")
    else:
        print("  No structured experience entries detected.")

    # Education
    education = analysis.get("education", [])
    print(f"\n--- Education ---")
    if education:
        for edu in education:
            degree = edu.get("degree", "")
            year = edu.get("year", "")
            print(f"  - {degree}" + (f" ({year})" if year else ""))
    else:
        print("  No education entries detected.")

    # Score
    score = analysis.get("score", {})
    print(f"\n--- Resume Score: {score.get('total', 0)}/100 ---")
    print(f"  Skills Breadth:  {score.get('skills_breadth', 0)}/25")
    print(f"  Skills Depth:    {score.get('skills_depth', 0)}/15")
    print(f"  Experience:      {score.get('experience', 0)}/25")
    print(f"  Education:       {score.get('education', 0)}/15")
    print(f"  Structure:       {score.get('structure', 0)}/20")

    # Recommendations
    print(f"\n--- Recommendations ---")
    for i, rec in enumerate(recommendations, 1):
        print(f"  {i}. {rec}")

    print("\n" + "=" * 60)


def _print_match_results(match_results, job_requirements):
    """Print match results in a readable format."""
    print("=" * 60)
    print("  RESUME-JOB MATCH REPORT")
    print("=" * 60)

    overall = match_results.get("overall_score", 0)
    skill_pct = match_results.get("skill_match_percentage", 0)

    print(f"\n  Overall Match Score: {overall}/100")
    print(f"  Skill Match: {skill_pct}%")

    # Experience
    exp_match = match_results.get("experience_match", {})
    print(f"\n--- Experience ---")
    print(f"  {exp_match.get('message', 'N/A')}")

    level = job_requirements.get("experience_level", "unknown")
    if level != "unknown":
        print(f"  Target Level: {level.title()}")

    # Matching skills
    matching = match_results.get("matching_skills", [])
    print(f"\n--- Matching Skills ({len(matching)}) ---")
    if matching:
        print(f"  {', '.join(matching)}")
    else:
        print("  No matching skills found.")

    # Missing skills
    missing = match_results.get("missing_skills", [])
    print(f"\n--- Missing Skills ({len(missing)}) ---")
    if missing:
        missing_by_cat = match_results.get("missing_skills_by_category", {})
        for category, skills_list in missing_by_cat.items():
            readable = category.replace("_", " ").title()
            print(f"  {readable}: {', '.join(skills_list)}")
    else:
        print("  No missing skills - great match!")

    # Extra skills
    extra = match_results.get("extra_skills", [])
    if extra:
        print(f"\n--- Additional Skills ({len(extra)}) ---")
        print(f"  {', '.join(extra[:15])}")
        if len(extra) > 15:
            print(f"  ... and {len(extra) - 15} more")

    # Recommendations
    recs = match_results.get("recommendations", [])
    print(f"\n--- Recommendations ---")
    for i, rec in enumerate(recs, 1):
        print(f"  {i}. {rec}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
