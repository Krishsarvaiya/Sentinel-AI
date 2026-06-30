"""
Sentinel AI v2 — Entry Point

Run from the project root:
    python main.py
"""
import sys
import os
import threading

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.dashboard        import Dashboard
from core.clipboard_monitor import ClipboardMonitor


def main():
    print("=" * 55)
    print("  🛡  Sentinel AI v2  —  Clipboard DLP System")
    print("=" * 55)

    # Dashboard owns the Tkinter main loop (must run on main thread)
    dashboard = Dashboard()

    # ClipboardMonitor runs on a background daemon thread
    monitor = ClipboardMonitor(dashboard=dashboard)
    monitor_thread = threading.Thread(
        target=monitor.start_monitoring,
        daemon=True,           # dies automatically when main window closes
        name="ClipboardMonitor",
    )
    monitor_thread.start()

    # Blocking — runs until user closes the dashboard window
    dashboard.run()

    print("\n✓ Sentinel AI v2 stopped. Goodbye.")


if __name__ == "__main__":
    main()
