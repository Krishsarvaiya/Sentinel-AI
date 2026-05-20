import re

patterns = {

    "OpenAI Key":
    r"sk-[A-Za-z0-9]{20,}",

    "AWS Key":
    r"AKIA[0-9A-Z]{16}",

    "Email":
    r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",

    "Password":
    r"(?i)password\s*[:=]\s*\S+",

    "JWT Token":
    r"eyJ[A-Za-z0-9-_]+\.[A-Za-z0-9-_]+\.[A-Za-z0-9-_]+"
}


def detect_sensitive_data(text):

    detected = []

    for label, pattern in patterns.items():

        if re.search(pattern, text):
            detected.append(label)

    return detected
