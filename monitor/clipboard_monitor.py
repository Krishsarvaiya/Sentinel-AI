import pyperclip
import time

from detection.regex_detector import detect_sensitive_data
from detection.entropy_detector import detect_high_entropy_words
from detection.risk_engine import calculate_risk

from alerts.popup_alert import show_alert
from database.db import save_log


class ClipboardMonitor:

    def __init__(self):
        self.last_text = ""

    def start_monitoring(self):

        print("AI Clipboard DLP Monitor Started...")

        while True:

            current_text = pyperclip.paste()

            if current_text != self.last_text:

                self.last_text = current_text

                print("\nCopied Content:")
                print(current_text)

                # Regex Detection
                regex_results = detect_sensitive_data(current_text)

                # Entropy Detection
                entropy_results = detect_high_entropy_words(current_text)

                # Risk Score
                risk_score = calculate_risk(
                    regex_results,
                    entropy_results
                )

                print(f"Risk Score: {risk_score}")

                # Alert
                if risk_score >= 50:

                    show_alert(
                        f"Sensitive Data Detected!\n\n"
                        f"Regex Matches: {regex_results}\n"
                        f"High Entropy Tokens: {entropy_results}\n"
                        f"Risk Score: {risk_score}"
                    )

                # Save Logs
                save_log(
                    current_text,
                    risk_score
                )

            time.sleep(1)
