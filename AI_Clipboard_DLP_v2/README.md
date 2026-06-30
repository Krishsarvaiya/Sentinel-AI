# 🛡 Sentinel AI v2 — Clipboard DLP System

AI-powered, real-time clipboard security and Data Loss Prevention system.  
Detects secrets, credentials, and sensitive data before they leak into AI chatbots or browsers.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔍 20+ Detection Patterns | API keys, AWS, JWT, SSH keys, Aadhaar, PAN, credit cards, `.env` secrets |
| 🧠 Semantic ML | SentenceTransformers + LogisticRegression for context understanding |
| 📊 Live Dashboard | Color-coded event log, stats bar, real-time updates |
| 🔔 Sound Alert | Built-in Windows beep (no install needed) |
| 💬 Popup Alert | Risk score, reasons, Keep/Clear clipboard option |
| 🗄 SQLite Logging | Every event stored with preview, score, level, and timestamp |
| ⚡ Lightweight | ~200MB RAM, no Ollama, no heavy models |

---

## 📦 Installation

```bash
cd AI_Clipboard_DLP_v2
pip install -r requirements.txt
```

> **Note**: `sentence-transformers` will use the HuggingFace cache  
> (`~/.cache/huggingface`). If `all-MiniLM-L6-v2` was downloaded for v1,  
> it will NOT be re-downloaded.

---

## ▶ Run

```bash
# Always run from the project root folder (AI_Clipboard_DLP_v2/)
python main.py
```

---

## 🗂 Project Structure

```
AI_Clipboard_DLP_v2/
├── main.py                        # Entry point
├── core/
│   ├── clipboard_monitor.py       # Monitoring loop
│   ├── risk_engine.py             # Weighted scoring
│   └── alert_manager.py           # Sound + alert dispatch
├── detection/
│   ├── regex_detector.py          # 20+ regex patterns with per-type scores
│   ├── entropy_detector.py        # Shannon entropy analysis
│   └── semantic_detector.py       # SentenceTransformers ML classifier
├── database/
│   └── db.py                      # SQLite with context managers
├── gui/
│   ├── dashboard.py               # Live Tkinter dashboard
│   └── popup_alert.py             # Dark-themed popup alert
├── models/
│   └── semantic_model.pkl         # Pre-trained classifier (copied from v1)
├── requirements.txt
└── README.md
```

---

## 🎯 Detection Coverage

### API Keys & Secrets
`OpenAI` · `Anthropic` · `GitHub (ghp/gho/ghs)` · `Google` · `Stripe`  
`HuggingFace` · `Slack` · `Twilio` · `SendGrid`

### Auth & Infra
`AWS Access Key` · `JWT Token` · `Bearer Token`  
`Database URLs (postgres/mysql/mongodb/redis)` · `Hardcoded passwords` · `.env secrets`

### Private Keys
`SSH/RSA/EC/DSA Private Keys` · `PEM Certificates`

### PII
`Credit Card` · `Aadhaar` · `PAN Card` · `Indian Phone` · `Email`

---

## ⚡ Risk Score Thresholds

| Score | Level | Action |
|---|---|---|
| ≥ 60 | 🔴 HIGH | Popup + double beep sound |
| 35–59 | 🟡 MEDIUM | Popup + single beep sound |
| < 35 | 🟢 SAFE | Logged silently (no alert) |

---

## 🐛 Bugs Fixed from v1

- ✅ `show_popup_alert()` wrong argument count → crash fixed  
- ✅ Double popup for same event → eliminated  
- ✅ `sentence-transformers` & `pywin32` missing from requirements → fixed  
- ✅ Dead import of `predict_risk` → removed  
- ✅ Wrong working directory → fixed via `__file__`-relative paths  
- ✅ Email false positives (score too high) → fixed (email = +10 only)
