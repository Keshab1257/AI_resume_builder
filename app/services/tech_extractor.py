import re
import yaml
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent.parent
CONFIG_DIR = BASE_DIR / "configs"


def load_yaml(filename: str):
    with open(CONFIG_DIR / filename, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


tech_config = load_yaml("tech_keywords.yaml")
TECH_LIST = tech_config.get("technologies", [])


def extract_technologies(text: str) -> list:
    """
    Detects technologies mentioned in user input.
    """

    found = []
    lower_text = text.lower()

    for tech in TECH_LIST:
        pattern = rf"\b{re.escape(tech.lower())}\b"
        if re.search(pattern, lower_text):
            found.append(tech)

    # remove duplicates while preserving order
    return list(dict.fromkeys(found))
