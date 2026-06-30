import re

# Each pattern: (display_name, regex, risk_score, category)
PATTERNS = [

    # ── API Keys ──────────────────────────────────────────────────────────────
    ("OpenAI API Key",
     r"sk-[A-Za-z0-9]{20,}",
     65, "API_KEY"),

    ("Anthropic API Key",
     r"sk-ant-[A-Za-z0-9\-_]{40,}",
     65, "API_KEY"),

    ("GitHub Personal Token",
     r"ghp_[A-Za-z0-9]{36}",
     65, "API_KEY"),

    ("GitHub OAuth Token",
     r"gho_[A-Za-z0-9]{36}",
     65, "API_KEY"),

    ("GitHub App Token",
     r"ghs_[A-Za-z0-9]{36}",
     65, "API_KEY"),

    ("Google API Key",
     r"AIza[0-9A-Za-z\-_]{35}",
     60, "API_KEY"),

    ("Stripe Secret Key",
     r"sk_live_[0-9a-zA-Z]{24}",
     70, "API_KEY"),

    ("Stripe Publishable Key",
     r"pk_live_[0-9a-zA-Z]{24}",
     40, "API_KEY"),

    ("HuggingFace Token",
     r"hf_[A-Za-z0-9]{34,}",
     60, "API_KEY"),

    ("Slack Token",
     r"xox[baprs]-[0-9a-zA-Z\-]{10,}",
     60, "API_KEY"),

    ("Twilio Auth Token",
     r"SK[0-9a-fA-F]{32}",
     60, "API_KEY"),

    ("SendGrid API Key",
     r"SG\.[a-zA-Z0-9\-_]{22}\.[a-zA-Z0-9\-_]{43}",
     60, "API_KEY"),

    # ── AWS Credentials ───────────────────────────────────────────────────────
    ("AWS Access Key ID",
     r"AKIA[0-9A-Z]{16}",
     75, "AWS"),

    ("AWS Secret Key",
     r"(?i)aws.{0,20}secret.{0,20}['\"` ][0-9a-zA-Z/+]{40}['\"` ]",
     75, "AWS"),

    # ── Auth / Session Tokens ─────────────────────────────────────────────────
    ("JWT Token",
     r"eyJ[A-Za-z0-9-_]+\.[A-Za-z0-9-_]+\.[A-Za-z0-9-_]+",
     55, "AUTH_TOKEN"),

    ("Bearer Token",
     r"(?i)bearer\s+[A-Za-z0-9\-._~+/]+=*",
     50, "AUTH_TOKEN"),

    # ── Private Keys & Certs ──────────────────────────────────────────────────
    ("SSH/RSA Private Key",
     r"-----BEGIN (RSA |DSA |EC |OPENSSH )?PRIVATE KEY-----",
     85, "PRIVATE_KEY"),

    ("PEM Certificate",
     r"-----BEGIN CERTIFICATE-----",
     45, "CERTIFICATE"),

    # ── Infra / Database Secrets ──────────────────────────────────────────────
    ("Database Connection URL",
     r"(postgres|postgresql|mysql|mongodb|redis|mssql):\/\/[^\s]{5,}",
     65, "DB_SECRET"),

    ("Hardcoded Password",
     r"(?i)(password|passwd|pwd|secret|pass)\s*[:=]\s*['\"]?[^\s'\"]{4,}",
     55, "PASSWORD"),

    ("Secret Assignment (.env style)",
     r"(?i)(private_key|api_key|api_secret|auth_token|access_token|secret_key|client_secret)\s*[:=]\s*['\"]?.{6,}",
     60, "SECRET_ASSIGNMENT"),

    # ── PII ───────────────────────────────────────────────────────────────────
    ("Credit Card Number",
     r"\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|6(?:011|5[0-9]{2})[0-9]{12})\b",
     55, "PII"),

    ("Aadhaar Number",
     r"\b[2-9]{1}[0-9]{3}\s?[0-9]{4}\s?[0-9]{4}\b",
     50, "PII"),

    ("PAN Card Number",
     r"\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b",
     45, "PII"),

    ("Indian Phone Number",
     r"(?<!\d)(\+91[\s-]?)?[6-9][0-9]{9}(?!\d)",
     15, "PII"),

    ("Email Address",
     r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
     10, "PII"),
]


def detect_sensitive_data(text: str) -> list[dict]:
    """
    Run all regex patterns against text.
    Returns list of dicts: {name, category, score, match_preview}
    """
    results = []
    for name, pattern, score, category in PATTERNS:
        match = re.search(pattern, text)
        if match:
            # Truncate match for safe preview (no full secret logged)
            raw = match.group(0)
            preview = raw[:6] + "****" if len(raw) > 6 else "****"
            results.append({
                "name":    name,
                "category": category,
                "score":   score,
                "preview": preview,
            })
    return results
