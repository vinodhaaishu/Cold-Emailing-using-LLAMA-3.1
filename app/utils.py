import re

def clean_text(text: str) -> str:
    """Clean raw scraped text by removing HTML, URLs, and excessive whitespace."""
    
    if not isinstance(text, str):
        return ""
    
    # 1. Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # 2. Remove URLs (more flexible pattern)
    text = re.sub(r"http\S+|www\.\S+", " ", text)

    # 3. Remove special characters (but keep punctuation)
    text = re.sub(r"[^a-zA-Z0-9.,!?()\- ]", " ", text)

    # 4. Replace multiple spaces/newlines with single space
    text = re.sub(r"\s+", " ", text)

    # 5. Trim
    return text.strip()
