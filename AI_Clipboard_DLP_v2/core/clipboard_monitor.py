"""
ClipboardMonitor — clean, bug-free monitoring loop.

Fixes from v1:
  - No dead imports
  - No double popups
  - Correct relative paths via __file__
  - All detection layers properly integrated
  - Graceful error handling
"""
import time
import pyperclip
from pathlib import Path

# Active window detection (Windows only)
try:
    import win32gui
    _WIN32_AVAILABLE = True
except ImportError:
    _WIN32_AVAILABLE = False

from detection.regex_detector   import detect_sensitive_data
from detection.entropy_detector import detect_high_entropy_words
from detection.semantic_detector import SemanticDetector
from core.risk_engine            import calculate_risk
from core.alert_manager          import AlertManager
from database.db                 import save_log, init_db

# Path to semantic model (relative to project root)
_MODEL_PATH = Path(__file__).parent.parent / "models" / "semantic_model.pkl"

# AI / browser platform keywords for context detection
_AI_PLATFORMS = {
    "chatgpt", "gemini", "claude", "openai", "perplexity",
    "copilot", "bard", "mistral", "llama",
}
_BROWSERS = {"chrome", "edge", "firefox", "brave", "opera"}


class ClipboardMonitor:

    def __init__(self, dashboard=None):
        """
        dashboard: the Dashboard instance (used as the event callback target).
        """
        self.dashboard = dashboard

        # Initialise DB
        init_db()

        # Initialise detectors
        self.semantic = SemanticDetector(str(_MODEL_PATH))
        self.alert_manager = AlertManager()

        # Seed last text so first paste doesn't trigger falsely
        self.last_text = pyperclip.paste()

        print("✓ ClipboardMonitor ready.")

    # ─────────────────────────────────────────────────────────────────────────
    def _get_active_window(self) -> str:
        if not _WIN32_AVAILABLE:
            return "Unknown"
        try:
            hwnd  = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)
            return title or "Unknown"
        except Exception:
            return "Unknown"

    def _is_sensitive_context(self, window_title: str) -> bool:
        low = window_title.lower()
        return any(kw in low for kw in (_AI_PLATFORMS | _BROWSERS))

    # ─────────────────────────────────────────────────────────────────────────
    def _on_alert_ready(self, event: dict):
        """Called by AlertManager — forwards event to dashboard queue."""
        if self.dashboard:
            self.dashboard.enqueue_event(event)

    # ─────────────────────────────────────────────────────────────────────────
    def _process(self, text: str):
        """Run all detection layers and handle the result."""

        # Layer 1 — Regex
        regex_matches   = detect_sensitive_data(text)

        # Layer 2 — Entropy
        entropy_matches = detect_high_entropy_words(text)

        # Layer 3 — Semantic ML
        semantic_result = self.semantic.predict(text)
        ml_label        = semantic_result.get("label", "UNKNOWN")

        # Risk scoring
        risk_result = calculate_risk(regex_matches, entropy_matches, semantic_result)

        # Active window context
        window        = self._get_active_window()
        risky_context = self._is_sensitive_context(window)

        # Console output (clean, structured)
        print(f"\n{'═'*55}")
        print(f"  📋 New clipboard content detected")
        print(f"  Preview : {text[:80]}{'...' if len(text)>80 else ''}")
        print(f"  Window  : {window}")
        print(f"  Risk    : {risk_result['score']}/100  [{risk_result['level']}]")
        if risk_result["reasons"]:
            for r in risk_result["reasons"]:
                print(f"    ⚑  {r}")
        if risky_context and risk_result["score"] >= 35:
            print(f"  ⚠  WARNING: Sensitive data + AI/browser window open!")
        print(f"{'═'*55}")

        # Fire alerts + log
        action = self.alert_manager.process(
            content         = text,
            risk_result     = risk_result,
            regex_matches   = regex_matches,
            entropy_matches = entropy_matches,
            ml_label        = ml_label,
            on_alert_ready  = self._on_alert_ready,
        )

        save_log(
            content         = text,
            risk_result     = risk_result,
            regex_matches   = regex_matches,
            entropy_matches = entropy_matches,
            ml_label        = ml_label,
            action_taken    = action,
        )

    # ─────────────────────────────────────────────────────────────────────────
    def start_monitoring(self):
        """Blocking loop — run in a background daemon thread."""
        print("🛡  Sentinel AI v2 — Monitoring clipboard...")

        while True:
            try:
                current = pyperclip.paste()
                if current and current != self.last_text:
                    self.last_text = current
                    self._process(current)
            except Exception as e:
                print(f"[Monitor] Error: {e}")

            time.sleep(1)
