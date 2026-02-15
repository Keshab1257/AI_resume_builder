import re
from pathlib import Path
import yaml


# ---------- CONFIG LOADER ----------

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CONFIG_DIR = BASE_DIR / "configs"


def load_yaml(filename: str):
    with open(CONFIG_DIR / filename, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


forbidden_config = load_yaml("forbidden_words.yaml")
section_rules_config = load_yaml("section_rules.yaml")


# ---------- HELPER FUNCTIONS ----------

def get_forbidden_words():
    return forbidden_config.get("forbidden", [])


def get_max_words(section: str):
    section_data = section_rules_config.get(section.lower(), {})
    return section_data.get("max_words", 40)


def remove_forbidden_words(text: str, forbidden_words: list) -> str:
    """
    Removes forbidden buzzwords from text (case-insensitive).
    """
    for word in forbidden_words:
        pattern = re.compile(rf"\b{re.escape(word)}\b", re.IGNORECASE)
        text = pattern.sub("", text)
    return text


def enforce_word_limit(text: str, max_words: int) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words])


def normalize_bullets(text: str) -> str:
    """
    Converts numbered lists into bullet points.
    """
    lines = text.split("\n")
    cleaned_lines = []

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # convert "1. ..." → "• ..."
        line = re.sub(r"^\d+\.\s*", "• ", line)

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def clean_formatting(text: str) -> str:
    """
    Removes unwanted AI formatting while preserving line structure.
    """

    text = text.replace('"""', "")
    text = text.replace('"', "")

    prefixes = [
        "Optimized Objective:",
        "Improved Objective:",
        "Here is the enhanced objective:",
        "Here is the enhanced version:"
    ]

    for prefix in prefixes:
        if text.strip().startswith(prefix):
            text = text.replace(prefix, "")

    # normalize spaces but KEEP new lines
    text = re.sub(r"[ \t]+", " ", text)

    return text.strip()

def remove_fake_metrics(text: str) -> str:
    """
    Removes obvious fabricated percentage improvements.
    """
    patterns = [
        r"\b\d+%\b",
        r"boosted .*? efficiency",
        r"improved .*? performance",
        r"increased .*? by \d+"
    ]

    for pattern in patterns:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE)

    return text

def remove_unverified_metrics(original_text: str, generated_text: str) -> str:
    """
    Removes percentage or numeric claims from generated text
    if they were not present in the original input.
    """

    # Extract numbers from original input
    original_numbers = set(re.findall(r"\d+%?|\b\d+\b", original_text))

    def filter_line(line):
        generated_numbers = re.findall(r"\d+%?|\b\d+\b", line)

        for num in generated_numbers:
            if num not in original_numbers:
                # Remove entire numeric claim phrase
                line = re.sub(rf".*{re.escape(num)}.*", "", line)

        return line.strip()

    lines = generated_text.split("\n")
    cleaned_lines = [filter_line(line) for line in lines if filter_line(line)]

    return "\n".join(cleaned_lines)

def remove_vague_phrases(text: str) -> str:
    vague_patterns = [
        r"ensured .*?",
        r"improved .*?",
        r"boosted .*?",
        r"optimized .*?",
        r"enhanced .*?"
    ]

    lines = text.split("\n")
    cleaned_lines = []

    for line in lines:
        original_line = line
        for pattern in vague_patterns:
            if re.search(pattern, line, re.IGNORECASE):
                line = re.sub(pattern, "", line, flags=re.IGNORECASE)

        line = line.strip()
        if line and len(line) > 10:
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines)

def remove_duplicate_bullets(text: str) -> str:
    """
    Removes semantically similar or repetitive bullet points.
    Basic similarity check using keyword overlap.
    """

    lines = text.split("\n")
    unique_lines = []
    seen_signatures = []

    for line in lines:
        words = set(line.lower().split())
        signature = set([w for w in words if len(w) > 4])  # ignore small words

        is_duplicate = False

        for seen in seen_signatures:
            overlap = len(signature.intersection(seen))
            if overlap > 3:  # threshold for similarity
                is_duplicate = True
                break

        if not is_duplicate:
            unique_lines.append(line)
            seen_signatures.append(signature)

    return "\n".join(unique_lines)


def normalize_experience_header(text: str) -> str:
    """
    Ensures first line of experience is formatted as:
    Role | Company
    """

    lines = text.split("\n")
    if not lines:
        return text

    first_line = lines[0].strip()

    # convert "Role at Company" → "Role | Company"
    if " at " in first_line.lower():
        parts = re.split(r"\bat\b", first_line, flags=re.IGNORECASE)
        if len(parts) == 2:
            role = parts[0].strip()
            company = parts[1].strip()
            lines[0] = f"{role} | {company}"

    return "\n".join(lines)


# ---------- MAIN ENGINE ----------

def optimize_output(section: str, raw_output: str, original_text: str) -> str:
    if not raw_output:
        raise ValueError("Model returned empty output.")

    forbidden_words = get_forbidden_words()
    max_words = get_max_words(section)

    cleaned = clean_formatting(raw_output)
    cleaned = normalize_bullets(cleaned)
    cleaned = remove_unverified_metrics(original_text, cleaned)

    if section == "experience":
        cleaned = remove_vague_phrases(cleaned)
        cleaned = normalize_experience_header(cleaned)

    cleaned = remove_duplicate_bullets(cleaned)
    cleaned = remove_forbidden_words(cleaned, forbidden_words)
    cleaned = enforce_word_limit(cleaned, max_words)

    return cleaned.strip()
