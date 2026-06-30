"""
Live Dashboard — main GUI window for Sentinel AI v2.

Features:
  - Real-time event log table (color-coded by risk level)
  - Stats bar: total scans / high alerts / medium alerts / top threat type
  - Status indicator (monitoring / idle)
  - Popup alerts shown from main thread (thread-safe via queue)
  - Dark professional theme using only Tkinter (no extra installs)
"""
import queue
import tkinter as tk
from tkinter import ttk
from datetime import datetime

from gui.popup_alert import show_popup_alert
from database.db import fetch_recent_logs, get_stats, init_db


# ── Colour palette ─────────────────────────────────────────────────────────────
BG_DARK     = "#0f0f1a"
BG_PANEL    = "#1a1a2e"
BG_HEADER   = "#16213e"
ACCENT      = "#7c4dff"
TEXT_LIGHT  = "#e0e0e0"
TEXT_DIM    = "#888888"
ROW_HIGH    = "#3b1111"
ROW_MEDIUM  = "#3b2e00"
ROW_SAFE    = "#0f1f0f"
BADGE_HIGH  = "#ff4444"
BADGE_MED   = "#ffaa00"
BADGE_SAFE  = "#44cc77"


class Dashboard:

    def __init__(self):
        self._queue: queue.Queue = queue.Queue()

        # Ensure DB & table exist before any queries are made
        init_db()

        # ── Root window ───────────────────────────────────────────────────────
        self.root = tk.Tk()
        self.root.title("🛡  Sentinel AI v2  —  Clipboard DLP")
        self.root.configure(bg=BG_DARK)
        self.root.geometry("1050x680")
        self.root.minsize(800, 500)

        self._build_ui()
        self._load_existing_logs()

    # ── Public API ─────────────────────────────────────────────────────────────
    def enqueue_event(self, event: dict):
        """Thread-safe: called from ClipboardMonitor (background thread)."""
        self._queue.put(event)

    def run(self):
        """Start Tkinter main loop (blocking)."""
        self._poll_queue()
        self.root.mainloop()

    # ── UI Construction ────────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_header()
        self._build_stats_bar()
        self._build_log_table()
        self._build_status_bar()

    def _build_header(self):
        hdr = tk.Frame(self.root, bg=BG_HEADER, pady=14)
        hdr.pack(fill="x")

        tk.Label(
            hdr,
            text="🛡  SENTINEL AI  v2",
            font=("Segoe UI", 18, "bold"),
            fg=ACCENT,
            bg=BG_HEADER,
        ).pack(side="left", padx=20)

        tk.Label(
            hdr,
            text="AI-Powered Clipboard Data Loss Prevention",
            font=("Segoe UI", 10),
            fg=TEXT_DIM,
            bg=BG_HEADER,
        ).pack(side="left")

        # Live indicator dot
        self._status_dot = tk.Label(
            hdr,
            text="⬤  MONITORING",
            font=("Segoe UI", 9, "bold"),
            fg=BADGE_SAFE,
            bg=BG_HEADER,
        )
        self._status_dot.pack(side="right", padx=20)

    def _build_stats_bar(self):
        self._stats_frame = tk.Frame(self.root, bg=BG_PANEL, pady=10)
        self._stats_frame.pack(fill="x")

        self._stat_widgets = {}
        stats_defs = [
            ("total",    "Total Scans", TEXT_LIGHT),
            ("high",     "High Alerts", BADGE_HIGH),
            ("medium",   "Med Alerts",  BADGE_MED),
            ("top_type", "Top Threat",  ACCENT),
        ]

        for key, label, color in stats_defs:
            col = tk.Frame(self._stats_frame, bg=BG_PANEL, padx=28)
            col.pack(side="left")

            val_lbl = tk.Label(
                col, text="—",
                font=("Segoe UI", 20, "bold"),
                fg=color, bg=BG_PANEL,
            )
            val_lbl.pack()

            tk.Label(
                col, text=label,
                font=("Segoe UI", 8),
                fg=TEXT_DIM, bg=BG_PANEL,
            ).pack()

            self._stat_widgets[key] = val_lbl

        # Clear button (right side)
        tk.Button(
            self._stats_frame,
            text="🔄  Refresh Stats",
            command=self._refresh_stats,
            font=("Segoe UI", 9),
            bg=BG_DARK, fg=TEXT_DIM,
            relief="flat", padx=10, pady=4,
            cursor="hand2",
            activebackground=BG_PANEL,
        ).pack(side="right", padx=20)

        self._refresh_stats()

    def _build_log_table(self):
        container = tk.Frame(self.root, bg=BG_DARK)
        container.pack(fill="both", expand=True, padx=14, pady=(10, 0))

        tk.Label(
            container,
            text="  Clipboard Event Log",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT_DIM,
            bg=BG_DARK,
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        # Treeview + scrollbar
        tree_frame = tk.Frame(container, bg=BG_DARK)
        tree_frame.pack(fill="both", expand=True)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Sentinel.Treeview",
            background=BG_PANEL,
            foreground=TEXT_LIGHT,
            fieldbackground=BG_PANEL,
            rowheight=28,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Sentinel.Treeview.Heading",
            background=BG_HEADER,
            foreground=ACCENT,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
        )
        style.map("Sentinel.Treeview", background=[("selected", ACCENT)])

        columns = ("time", "risk", "score", "type", "preview", "action")
        self._tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            style="Sentinel.Treeview",
            selectmode="browse",
        )

        col_config = [
            ("time",    "Time",            130),
            ("risk",    "Level",            80),
            ("score",   "Score",            65),
            ("type",    "Threat Type",     130),
            ("preview", "Content Preview", 420),
            ("action",  "Action",          100),
        ]
        for col_id, heading, width in col_config:
            self._tree.heading(col_id, text=heading)
            self._tree.column(col_id, width=width, minwidth=50, anchor="w")

        # Row colour tags
        self._tree.tag_configure("HIGH",   background=ROW_HIGH,   foreground="#ff9999")
        self._tree.tag_configure("MEDIUM", background=ROW_MEDIUM, foreground="#ffcc55")
        self._tree.tag_configure("SAFE",   background=ROW_SAFE,   foreground="#88dd99")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=scrollbar.set)

        self._tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _build_status_bar(self):
        bar = tk.Frame(self.root, bg=BG_HEADER, pady=5)
        bar.pack(fill="x", side="bottom")

        self._status_label = tk.Label(
            bar,
            text="Ready — watching clipboard every 1 second",
            font=("Segoe UI", 8),
            fg=TEXT_DIM,
            bg=BG_HEADER,
        )
        self._status_label.pack(side="left", padx=14)

    # ── Table helpers ──────────────────────────────────────────────────────────
    def _insert_row(self, event: dict):
        """Insert one new event row at the top of the tree."""
        risk    = event["risk_result"]
        level   = risk["level"]
        score   = risk["score"]
        top_t   = risk.get("top_type", "—")
        action  = event.get("action", "none")
        content = event["content"]
        ml_lbl  = event.get("ml_label", "—")
        now     = datetime.now().strftime("%H:%M:%S")

        preview = content[:60].replace("\n", " ") + ("…" if len(content) > 60 else "")

        badge = {"HIGH": "🔴 HIGH", "MEDIUM": "🟡 MEDIUM", "SAFE": "🟢 SAFE"}.get(level, level)

        self._tree.insert(
            "", 0,
            values=(now, badge, f"{score}/100", top_t, preview, action),
            tags=(level,),
        )

    def _load_existing_logs(self):
        """Populate table with records already in DB on startup."""
        logs = fetch_recent_logs(limit=100)
        for log in reversed(logs):
            now = log.get("timestamp", "")[:19]
            level  = log.get("risk_level", "SAFE")
            score  = log.get("risk_score", 0)
            top_t  = log.get("top_type", "—")
            action = log.get("action_taken", "none")
            preview = (log.get("content_preview") or "")[:60].replace("\n", " ")
            badge = {"HIGH": "🔴 HIGH", "MEDIUM": "🟡 MEDIUM", "SAFE": "🟢 SAFE"}.get(level, level)

            self._tree.insert(
                "", 0,
                values=(now, badge, f"{score}/100", top_t, preview, action),
                tags=(level,),
            )

    def _refresh_stats(self):
        stats = get_stats()
        self._stat_widgets["total"].config(text=str(stats["total"]))
        self._stat_widgets["high"].config(text=str(stats["high"]))
        self._stat_widgets["medium"].config(text=str(stats["medium"]))
        self._stat_widgets["top_type"].config(text=str(stats["top_type"]))

    # ── Queue polling (runs on main thread via after()) ────────────────────────
    def _poll_queue(self):
        """
        Called every 400ms on the Tkinter main thread.
        Drains the event queue — safe way to update UI from background thread.
        """
        try:
            while True:
                event = self._queue.get_nowait()
                self._handle_event(event)
        except queue.Empty:
            pass
        finally:
            self.root.after(400, self._poll_queue)

    def _handle_event(self, event: dict):
        """Process one event from the monitor thread."""
        # Update log table
        self._insert_row(event)

        # Refresh stats
        self._refresh_stats()

        # Update status bar
        score = event["risk_result"]["score"]
        level = event["risk_result"]["level"]
        self._status_label.config(
            text=f"Last event at {datetime.now().strftime('%H:%M:%S')} — "
                 f"Risk {score}/100 [{level}]"
        )

        # Show popup if needed (runs on main thread — safe!)
        if event.get("show_popup"):
            show_popup_alert(self.root, event)
