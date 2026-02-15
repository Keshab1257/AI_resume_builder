import re


SECTION_THRESHOLDS = {
    "objective": 20,
    "project": 10,
    "skills": 5
}


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def word_count(text: str) -> int:
    return len(text.split())


def detect_mode(text: str, section: str) -> str:
    count = word_count(text)
    threshold = SECTION_THRESHOLDS.get(section, 15)

    if count < threshold:
        return "expansion"
    return "refinement"


def analyze_text(text: str, section: str) -> dict:
    cleaned = clean_text(text)
    count = word_count(cleaned)
    mode = detect_mode(cleaned, section)

    return {
        "cleaned_text": cleaned,
        "word_count": count,
        "mode": mode
    }
