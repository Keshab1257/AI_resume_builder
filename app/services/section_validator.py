import re
from fastapi import HTTPException

from app.services.tech_extractor import extract_technologies


# ---------- GENERIC ----------

def validate_common(text: str):
    if len(text.strip()) < 10:
        raise HTTPException(
            status_code=400,
            detail="Input text is too short."
        )


# ---------- OBJECTIVE ----------

def validate_objective(text: str):
    # objective should usually contain intent words
    keywords = ["seeking", "looking", "aim", "goal", "aspiring"]

    if not any(k in text.lower() for k in keywords):
        raise HTTPException(
            status_code=400,
            detail="Objective should describe career intent (e.g. seeking, aspiring, goal)."
        )


# ---------- PROJECT ----------

def validate_project(text: str):
    tech_found = extract_technologies(text)

    if not tech_found:
        raise HTTPException(
            status_code=400,
            detail="Project description should include at least one technology or framework."
        )

    if len(text.split()) < 8:
        raise HTTPException(
            status_code=400,
            detail="Project description is too short."
        )


# ---------- EXPERIENCE ----------

def validate_experience(text: str):
    lower = text.lower()

    role_indicators = ["developer", "engineer", "intern", "analyst", "manager"]
    company_indicators = [" at ", " pvt", " ltd", " inc", " company"]

    has_role = any(r in lower for r in role_indicators)
    has_company = any(c in lower for c in company_indicators)

    if not (has_role or has_company):
        raise HTTPException(
            status_code=400,
            detail="Experience input should mention role or company context."
        )


# ---------- MASTER VALIDATOR ----------

def validate_section_input(section: str, text: str):
    validate_common(text)

    section = section.lower()

    if section == "objective":
        validate_objective(text)

    elif section == "project":
        validate_project(text)

    elif section == "experience":
        validate_experience(text)
