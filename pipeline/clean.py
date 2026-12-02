import re
import unicodedata

WHITESPACE_PATTERN = re.compile(r"\s+")


def clean_text(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("text has to be a string.")
    
    normalized_text = unicodedata.normalize("NFKC", text)
    return WHITESPACE_PATTERN.sub(" ", normalized_text).strip()
