from __future__ import annotations

import re


def snake(value: str) -> str:
    value = value.strip().replace("-", "_").replace(" ", "_")
    value = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", value)
    value = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", value)
    value = re.sub(r"[^a-zA-Z0-9_]", "", value)
    value = re.sub(r"_+", "_", value)
    return value.lower().strip("_")


def pascal(value: str) -> str:
    parts = snake(value).split("_")
    return "".join(part.capitalize() for part in parts if part)


def module_name(value: str) -> str:
    name = snake(value)
    if not name or not name[0].isalpha():
        raise ValueError("Module name must start with a letter")
    return name


def singular(value: str) -> str:
    """Best-effort singular form for resource file names (users→user, access→access)."""
    name = snake(value)
    irregular = {
        "people": "person",
        "children": "child",
        "men": "man",
        "women": "woman",
    }
    if name in irregular:
        return irregular[name]
    if name.endswith("ies") and len(name) > 4:
        return name[:-3] + "y"
    if name.endswith("s") and not name.endswith(("ss", "us", "is", "os", "ics")):
        return name[:-1]
    return name
