"""
Alert Manager — coordinates all alert channels:
  1. Sound  (winsound.Beep — built-in Windows, no install needed)
  2. Popup  (Tkinter warning dialog with Keep / Clear buttons)
  3. Log    (SQLite via database.db)
"""
import threading
import winsound


def play_alert_sound(level: str = "HIGH"):
    """
    Play a non-blocking beep using the built-in winsound module.
    HIGH  → urgent double-beep
    MEDIUM → single softer beep
    """
    def _beep():
        if level == "HIGH":
            winsound.Beep(1200, 300)
            winsound.Beep(1400, 300)
        else:
            winsound.Beep(900, 250)

    threading.Thread(target=_beep, daemon=True).start()


class AlertManager:
    """
    Central hub that the ClipboardMonitor calls when risk is detected.
    The dashboard (Tkinter main thread) is responsible for showing GUI popups.
    Alert manager only handles sound and provides the event payload.
    """

    THRESHOLD_HIGH   = 60
    THRESHOLD_MEDIUM = 35

    def process(
        self,
        content:         str,
        risk_result:     dict,
        regex_matches:   list,
        entropy_matches: list,
        ml_label:        str,
        on_alert_ready,          # callback → sends event to dashboard queue
    ) -> str:
        """
        Decide what alerts to fire.
        Returns action_taken string for DB logging.
        """
        score = risk_result["score"]
        level = risk_result["level"]

        action = "none"

        if score >= self.THRESHOLD_HIGH:
            play_alert_sound("HIGH")
            action = "alerted_high"

        elif score >= self.THRESHOLD_MEDIUM:
            play_alert_sound("MEDIUM")
            action = "alerted_medium"

        # Always send event to dashboard (for log table update)
        on_alert_ready({
            "content":         content,
            "risk_result":     risk_result,
            "regex_matches":   regex_matches,
            "entropy_matches": entropy_matches,
            "ml_label":        ml_label,
            "action":          action,
            "show_popup":      score >= self.THRESHOLD_MEDIUM,
        })

        return action
