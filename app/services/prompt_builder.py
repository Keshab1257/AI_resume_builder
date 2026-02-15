import yaml
from pathlib import Path
from app.services.tech_extractor import extract_technologies


BASE_DIR = Path(__file__).resolve().parent.parent.parent
CONFIG_DIR = BASE_DIR / "configs"


def load_yaml(filename: str):
    with open(CONFIG_DIR / filename, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


roles_config = load_yaml("roles.yaml")
forbidden_config = load_yaml("forbidden_words.yaml")
section_rules_config = load_yaml("section_rules.yaml")
prompt_templates_config = load_yaml("prompt_templates.yaml")


def get_role_keywords(role: str):
    role_data = roles_config.get(role.lower())
    if not role_data:
        return []
    return role_data.get("keywords", [])


def get_forbidden_words():
    return forbidden_config.get("forbidden", [])


def get_section_rules(section: str):
    return section_rules_config.get(section.lower())


def get_prompt_template(section: str):
    return prompt_templates_config.get(section.lower())


def build_prompt(
    section: str,
    role: str,
    experience_level: str,
    cleaned_text: str,
    mode: str
) -> str:

    section = section.lower()

    rules = get_section_rules(section)
    template = get_prompt_template(section)

    if not rules or not template:
        raise ValueError(f"Unsupported section: {section}")

    detected_tech = extract_technologies(cleaned_text)
    role_keywords = get_role_keywords(role)

    # prioritize detected technologies
    if detected_tech:
        keywords = ", ".join(detected_tech)
    else:
        keywords = ", ".join(role_keywords) or "relevant skills"

    forbidden = ", ".join(get_forbidden_words()) or "none"

    max_words = rules.get("max_words", 50)
    tone = rules.get("tone", "professional")

    if mode == "expansion":
        mode_instruction = (
            "The input is too short. Expand it meaningfully while keeping it realistic. "
            "Do NOT invent fake achievements."
        )
    else:
        mode_instruction = (
            "Refine and optimize the text for clarity and ATS compatibility."
        )

    prompt = template.format(
        role=role,
        experience_level=experience_level,
        tone=tone,
        mode_instruction=mode_instruction,
        max_words=max_words,
        keywords=keywords,
        forbidden=forbidden,
        text=cleaned_text
    )

    return prompt.strip()