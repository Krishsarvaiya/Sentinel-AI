import math
from collections import Counter


def calculate_entropy(text: str) -> float:
    """Shannon entropy of a string in bits per character."""
    if not text:
        return 0.0
    counter = Counter(text)
    length = len(text)
    return -sum(
        (c / length) * math.log2(c / length)
        for c in counter.values()
    )


# Heuristic: is the word likely a real English word?
_COMMON_PREFIXES = ("http", "www.", "com", "org", "net", "github")

def _looks_like_url_or_word(word: str) -> bool:
    low = word.lower()
    return any(low.startswith(p) for p in _COMMON_PREFIXES)


def detect_high_entropy_words(text: str) -> list[dict]:
    """
    Find tokens that look like random secrets based on entropy.
    Returns list of dicts: {word, entropy, score}
    
    Thresholds (tighter than v1 to reduce false positives):
      - Length  > 16 characters
      - Entropy > 4.2 bits  (base64/hex keys typically 4.5–5.5)
    """
    suspicious = []
    words = text.split()

    for word in words:
        # Strip common punctuation wrappers
        stripped = word.strip("\"',;:`()[]{}=")

        if len(stripped) < 16:
            continue

        if _looks_like_url_or_word(stripped):
            continue

        entropy = calculate_entropy(stripped)

        if entropy > 4.2:
            # Score scales with entropy: higher entropy = higher risk
            score = min(int((entropy - 4.2) * 15 + 20), 45)
            suspicious.append({
                "word":    stripped[:6] + "****",   # safe preview
                "entropy": round(entropy, 2),
                "score":   score,
            })

    return suspicious
