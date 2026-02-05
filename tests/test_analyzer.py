"""Tests for the resume analyzer module."""

import os
import pytest

from resume_analyzer.parser import parse_resume, extract_sections
from resume_analyzer.analyzer import (
    extract_skills,
    extract_experience,
    extract_education,
    calculate_years_of_experience,
    analyze_resume,
    get_recommendations,
)

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "..", "samples")
SAMPLE_RESUME = os.path.join(SAMPLES_DIR, "sample_resume.txt")


@pytest.fixture
def sample_text():
    return parse_resume(SAMPLE_RESUME)


@pytest.fixture
def sample_sections(sample_text):
    return extract_sections(sample_text)


@pytest.fixture
def sample_analysis(sample_text, sample_sections):
    return analyze_resume(sample_text, sample_sections)


class TestExtractSkills:
    def test_finds_programming_languages(self, sample_text):
        skills = extract_skills(sample_text)
        assert "programming_languages" in skills
        langs = skills["programming_languages"]
        assert "python" in langs
        assert "javascript" in langs

    def test_finds_frameworks(self, sample_text):
        skills = extract_skills(sample_text)
        assert "frameworks" in skills
        frameworks = skills["frameworks"]
        assert "react" in frameworks
        assert "django" in frameworks

    def test_finds_databases(self, sample_text):
        skills = extract_skills(sample_text)
        assert "databases" in skills
        dbs = skills["databases"]
        assert "postgresql" in dbs or "postgres" in dbs

    def test_finds_cloud_devops(self, sample_text):
        skills = extract_skills(sample_text)
        assert "cloud_devops" in skills
        cloud = skills["cloud_devops"]
        assert "aws" in cloud
        assert "docker" in cloud

    def test_no_duplicates(self, sample_text):
        skills = extract_skills(sample_text)
        for category, skill_list in skills.items():
            assert len(skill_list) == len(set(skill_list)), (
                f"Duplicates found in {category}"
            )

    def test_empty_text_returns_empty(self):
        skills = extract_skills("")
        assert skills == {}

    def test_case_insensitive(self):
        text = "I know PYTHON and JavaScript and REACT"
        skills = extract_skills(text)
        assert "programming_languages" in skills
        assert "python" in skills["programming_languages"]
        assert "javascript" in skills["programming_languages"]


class TestExtractExperience:
    def test_finds_experience_entries(self, sample_sections):
        exp_text = sample_sections.get("experience", "")
        experiences = extract_experience(exp_text)
        assert isinstance(experiences, list)
        assert len(experiences) > 0

    def test_experience_has_dates(self, sample_sections):
        exp_text = sample_sections.get("experience", "")
        experiences = extract_experience(exp_text)
        for exp in experiences:
            assert "dates" in exp
            assert len(exp["dates"]) > 0

    def test_empty_text_returns_empty(self):
        experiences = extract_experience("")
        assert experiences == []


class TestExtractEducation:
    def test_finds_education(self, sample_sections):
        edu_text = sample_sections.get("education", "")
        education = extract_education(edu_text)
        assert len(education) > 0

    def test_finds_degree(self, sample_sections):
        edu_text = sample_sections.get("education", "")
        education = extract_education(edu_text)
        assert any("bachelor" in e["degree"].lower() for e in education)

    def test_various_degree_formats(self):
        text = """
        B.S. in Computer Science - 2020
        Master of Business Administration - 2022
        Ph.D. in Physics - 2024
        """
        education = extract_education(text)
        assert len(education) >= 2  # Should find at least B.S. and Master


class TestCalculateYearsOfExperience:
    def test_simple_range(self):
        experiences = [{"dates": "2020 - 2023"}]
        years = calculate_years_of_experience(experiences)
        assert years == 3.0

    def test_with_months(self):
        experiences = [{"dates": "January 2020 - July 2022"}]
        years = calculate_years_of_experience(experiences)
        assert years == 2.5

    def test_present(self):
        experiences = [{"dates": "2022 - Present"}]
        years = calculate_years_of_experience(experiences)
        assert years >= 3.0

    def test_multiple_experiences(self):
        experiences = [
            {"dates": "2020 - 2022"},
            {"dates": "2018 - 2020"},
        ]
        years = calculate_years_of_experience(experiences)
        assert years == 4.0

    def test_empty_list(self):
        years = calculate_years_of_experience([])
        assert years == 0.0


class TestAnalyzeResume:
    def test_returns_all_fields(self, sample_analysis):
        assert "skills" in sample_analysis
        assert "total_skills_found" in sample_analysis
        assert "experiences" in sample_analysis
        assert "education" in sample_analysis
        assert "years_of_experience" in sample_analysis
        assert "score" in sample_analysis

    def test_score_breakdown(self, sample_analysis):
        score = sample_analysis["score"]
        assert "skills_breadth" in score
        assert "skills_depth" in score
        assert "experience" in score
        assert "education" in score
        assert "structure" in score
        assert "total" in score

    def test_score_within_bounds(self, sample_analysis):
        score = sample_analysis["score"]
        assert 0 <= score["total"] <= 100
        assert 0 <= score["skills_breadth"] <= 25
        assert 0 <= score["skills_depth"] <= 15
        assert 0 <= score["experience"] <= 25
        assert 0 <= score["education"] <= 15
        assert 0 <= score["structure"] <= 20

    def test_total_is_sum_of_parts(self, sample_analysis):
        score = sample_analysis["score"]
        expected_total = (
            score["skills_breadth"]
            + score["skills_depth"]
            + score["experience"]
            + score["education"]
            + score["structure"]
        )
        assert score["total"] == expected_total


class TestGetRecommendations:
    def test_returns_list(self, sample_analysis):
        recs = get_recommendations(sample_analysis)
        assert isinstance(recs, list)
        assert len(recs) > 0

    def test_recommendations_are_strings(self, sample_analysis):
        recs = get_recommendations(sample_analysis)
        for rec in recs:
            assert isinstance(rec, str)
            assert len(rec) > 10

    def test_weak_resume_gets_more_recommendations(self):
        weak_analysis = {
            "skills": {},
            "total_skills_found": 0,
            "experiences": [],
            "education": [],
            "years_of_experience": 0,
            "score": {
                "skills_breadth": 0,
                "skills_depth": 0,
                "experience": 0,
                "education": 0,
                "structure": 0,
                "total": 0,
            },
        }
        recs = get_recommendations(weak_analysis)
        assert len(recs) >= 4
