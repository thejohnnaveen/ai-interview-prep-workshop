"""Tests for the job description matcher module."""

import os
import pytest

from resume_analyzer.parser import parse_resume, extract_sections
from resume_analyzer.analyzer import analyze_resume
from resume_analyzer.matcher import (
    parse_job_description,
    match_resume_to_job,
)

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "..", "samples")
SAMPLE_RESUME = os.path.join(SAMPLES_DIR, "sample_resume.txt")
SAMPLE_JOB = os.path.join(SAMPLES_DIR, "sample_job_description.txt")


@pytest.fixture
def resume_analysis():
    text = parse_resume(SAMPLE_RESUME)
    sections = extract_sections(text)
    return analyze_resume(text, sections)


@pytest.fixture
def job_text():
    with open(SAMPLE_JOB, "r") as f:
        return f.read()


@pytest.fixture
def job_requirements(job_text):
    return parse_job_description(job_text)


@pytest.fixture
def match_results(resume_analysis, job_requirements):
    return match_resume_to_job(resume_analysis, job_requirements)


class TestParseJobDescription:
    def test_extracts_skills(self, job_requirements):
        skills = job_requirements["required_skills"]
        assert isinstance(skills, dict)
        assert len(skills) > 0

    def test_finds_python(self, job_requirements):
        all_skills = []
        for skill_list in job_requirements["required_skills"].values():
            all_skills.extend(skill_list)
        assert "python" in all_skills

    def test_detects_experience_years(self, job_requirements):
        assert job_requirements["min_years_experience"] == 5

    def test_detects_experience_level(self, job_requirements):
        assert job_requirements["experience_level"] == "senior"

    def test_extracts_soft_skills(self, job_requirements):
        soft = job_requirements["soft_skills"]
        assert isinstance(soft, list)
        assert "communication" in soft or "problem solving" in soft or "problem-solving" in soft

    def test_no_years_specified(self):
        result = parse_job_description("Looking for a developer who knows Python.")
        assert result["min_years_experience"] is None

    def test_junior_detection(self):
        result = parse_job_description("Junior Developer - Entry level position")
        assert result["experience_level"] == "junior"


class TestMatchResumeToJob:
    def test_returns_overall_score(self, match_results):
        assert "overall_score" in match_results
        assert 0 <= match_results["overall_score"] <= 100

    def test_returns_skill_match_percentage(self, match_results):
        assert "skill_match_percentage" in match_results
        assert 0 <= match_results["skill_match_percentage"] <= 100

    def test_returns_matching_skills(self, match_results):
        matching = match_results["matching_skills"]
        assert isinstance(matching, list)
        assert len(matching) > 0  # Sample resume should match many skills

    def test_returns_missing_skills(self, match_results):
        missing = match_results["missing_skills"]
        assert isinstance(missing, list)

    def test_returns_experience_match(self, match_results):
        exp = match_results["experience_match"]
        assert "status" in exp
        assert "message" in exp

    def test_has_recommendations(self, match_results):
        recs = match_results["recommendations"]
        assert isinstance(recs, list)
        assert len(recs) > 0

    def test_good_match_high_score(self, match_results):
        # Our sample resume is well-matched to the job description
        assert match_results["overall_score"] >= 50

    def test_missing_skills_by_category(self, match_results):
        missing_by_cat = match_results["missing_skills_by_category"]
        assert isinstance(missing_by_cat, dict)

    def test_empty_job_description(self, resume_analysis):
        job_req = parse_job_description("")
        result = match_resume_to_job(resume_analysis, job_req)
        assert result["overall_score"] >= 0
        assert result["skill_match_percentage"] == 0.0

    def test_perfect_match_scenario(self):
        # Create a resume and job that should match well
        resume_text = "Python Django Flask PostgreSQL Redis AWS Docker Kubernetes Git Agile"
        job_text = "Requirements: Python, Django, PostgreSQL, AWS, Docker"
        resume_analysis = analyze_resume(resume_text)
        job_req = parse_job_description(job_text)
        result = match_resume_to_job(resume_analysis, job_req)
        assert result["skill_match_percentage"] >= 70
