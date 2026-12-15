"""Streamlit interface for the AI Resume Analyzer."""

import os
import re
from pathlib import Path

import streamlit as st
from anthropic import Anthropic
from dotenv import load_dotenv

from resume_analyzer import strings
from resume_analyzer.analyzer import extract_job_requirements, extract_resume_profile
from resume_analyzer.parser import EmptyResumeError, extract_text
from resume_analyzer.schemas import JobRequirements, ResumeProfile


def _escape_markdown(value: str) -> str:
    return re.sub(r"([\\`*_{}\[\]()#+\-.!|>])", r"\\\1", value)


def _render_items(items: list[str]) -> None:
    if items:
        markdown_items = "\n".join(f"- {_escape_markdown(item)}" for item in items)
        st.markdown(markdown_items)
    else:
        st.caption(strings.NO_ITEMS)


def _render_list(title: str, items: list[str]) -> None:
    st.markdown(f"**{title}**")
    _render_items(items)


def _render_value(label: str, value: str | int | float | None) -> None:
    display_value = strings.NO_ITEMS if value is None else _escape_markdown(str(value))
    st.markdown(f"**{label}:** {display_value}")


def _load_styles() -> None:
    css_path = Path(__file__).parent / "assets" / "styles.css"
    css = css_path.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def _find_known_skills(text: str) -> list[str]:
    text_lower = text.lower()
    return [
        skill for skill in strings.KNOWN_SKILLS
        if f" {skill.lower()} " in f" {text_lower} "
    ]


def _analyze_documents(
    resume_text: str,
    job_text: str,
    api_key: str | None,
    demo_mode: bool,
) -> tuple[ResumeProfile, JobRequirements]:
    if demo_mode:
        resume = ResumeProfile(skills=_find_known_skills(resume_text))
        job = JobRequirements(required_skills=_find_known_skills(job_text))
        return resume, job

    if not api_key:
        raise ValueError(strings.API_KEY_REQUIRED_ERROR)

    client = Anthropic(api_key=api_key)
    resume = extract_resume_profile(resume_text, client=client)
    job = extract_job_requirements(job_text, client=client)
    return resume, job


def _render_results(resume: ResumeProfile, job: JobRequirements) -> None:
    resume_skills = {skill.lower(): skill for skill in resume.skills}
    required_skills = {skill.lower(): skill for skill in job.required_skills}
    matched = [skill for key, skill in required_skills.items() if key in resume_skills]
    missing = [skill for key, skill in required_skills.items() if key not in resume_skills]
    score = round(len(matched) / len(required_skills) * 100) if required_skills else 0

    st.metric(strings.MATCH_SCORE_LABEL, f"{score}%")

    matched_column, missing_column = st.columns(2)
    with matched_column:
        st.subheader(strings.MATCHED_SKILLS_LABEL)
        _render_items(matched)
    with missing_column:
        st.subheader(strings.MISSING_SKILLS_LABEL)
        _render_items(missing)

    with st.expander(strings.RESUME_DETAILS_LABEL):
        _render_list(strings.MATCHED_SKILLS_LABEL, resume.skills)
        _render_value(strings.YEARS_EXPERIENCE_LABEL, resume.years_experience)
        _render_list(strings.ROLES_LABEL, resume.roles)
        _render_list(strings.EDUCATION_LABEL, resume.education)

    with st.expander(strings.JOB_DETAILS_LABEL):
        _render_list(strings.REQUIRED_SKILLS_LABEL, job.required_skills)
        _render_list(strings.NICE_TO_HAVE_LABEL, job.nice_to_have)
        _render_value(strings.MIN_EXPERIENCE_LABEL, job.min_years_experience)


def _run_analysis(resume_file: bytes, job_text: str, api_key: str | None, demo_mode: bool) -> None:
    try:
        with st.spinner(strings.RESUME_EXTRACTION_STATUS):
            resume_text = extract_text(resume_file)

        with st.spinner(strings.ANALYSIS_STATUS):
            resume, job = _analyze_documents(resume_text, job_text, api_key, demo_mode)

        if demo_mode:
            st.info(strings.DEMO_MODE_NOTICE)

        _render_results(resume, job)
    except EmptyResumeError as exc:
        st.error(str(exc))
    except Exception as exc:
        st.error(strings.ANALYSIS_FAILED_ERROR.format(error=exc))


def main() -> None:
    load_dotenv()
    st.set_page_config(page_title=strings.APP_TITLE, page_icon="📄", layout="wide")
    _load_styles()
    st.title(strings.APP_TITLE)
    st.caption(strings.APP_CAPTION)

    api_key = os.getenv(strings.API_KEY_LABEL)
    if not api_key:
        api_key = st.sidebar.text_input(strings.API_KEY_LABEL, type="password")

    demo_mode = st.sidebar.checkbox(strings.DEMO_MODE_LABEL, value=not bool(api_key))
    resume_file = st.file_uploader(strings.RESUME_UPLOAD_LABEL, type=["pdf"])
    job_text = st.text_area(strings.JOB_DESCRIPTION_LABEL, height=280)

    analyze_clicked = st.button(
        strings.ANALYZE_BUTTON_LABEL,
        type="primary",
        disabled=not resume_file or not job_text.strip(),
    )
    if analyze_clicked and resume_file is not None and job_text.strip():
        if not api_key and not demo_mode:
            st.error(strings.API_KEY_REQUIRED_ERROR)
            return

        _run_analysis(resume_file.getvalue(), job_text, api_key, demo_mode)


if __name__ == "__main__":
    main()
