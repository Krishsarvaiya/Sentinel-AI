"""
Weighted risk scoring engine.
Each detection source contributes independently.
Final score capped at 100.
"""

# Alert thresholds
THRESHOLD_HIGH   = 60   # Red alert — popup + sound
THRESHOLD_MEDIUM = 35   # Yellow alert — popup only
THRESHOLD_SAFE   = 0    # Green — no alert


def calculate_risk(
    regex_results:   list[dict],
    entropy_results: list[dict],
    semantic_result: dict,
) -> dict:
    """
    Compute a composite risk score from all detection layers.

    Returns:
        {
          score:    int (0–100),
          level:    "HIGH" | "MEDIUM" | "SAFE",
          reasons:  list[str],        # human-readable explanation
          top_type: str,              # dominant threat category
        }
    """
    score = 0
    reasons = []
    categories = []

    # ── Layer 1: Regex (per-pattern weighted) ─────────────────────────────────
    if regex_results:
        # Use the highest individual pattern score, plus +5 per extra match
        max_regex_score = max(r["score"] for r in regex_results)
        bonus = min((len(regex_results) - 1) * 5, 20)
        regex_contribution = min(max_regex_score + bonus, 85)
        score += regex_contribution

        for r in regex_results:
            reasons.append(f"{r['name']} detected ({r['category']})")
            categories.append(r["category"])

    # ── Layer 2: Entropy (high-randomness tokens) ─────────────────────────────
    if entropy_results:
        max_entropy_score = max(e["score"] for e in entropy_results)
        score += max_entropy_score
        reasons.append(
            f"High-entropy token found (entropy={entropy_results[0]['entropy']} bits)"
        )
        categories.append("ENTROPY")

    # ── Layer 3: Semantic ML ──────────────────────────────────────────────────
    if semantic_result.get("ready") and semantic_result.get("score", 0) > 0:
        ml_score = semantic_result["score"]
        label    = semantic_result["label"]
        score   += ml_score
        reasons.append(f"ML classified as: {label}")
        categories.append("ML_SEMANTIC")

    # ── Final scoring ─────────────────────────────────────────────────────────
    score = min(score, 100)

    if score >= THRESHOLD_HIGH:
        level = "HIGH"
    elif score >= THRESHOLD_MEDIUM:
        level = "MEDIUM"
    else:
        level = "SAFE"

    # Determine dominant threat type
    top_type = categories[0] if categories else "NONE"

    return {
        "score":    score,
        "level":    level,
        "reasons":  reasons,
        "top_type": top_type,
    }
