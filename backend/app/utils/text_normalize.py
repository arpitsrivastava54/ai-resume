import re


def to_normalized_key(value: str) -> str:
    """Lowercase, strip punctuation/spaces so 'Node.js' / 'Node JS' / 'nodejs' collide."""
    text = value.strip().lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", "", text)
    return text
