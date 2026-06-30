"""
Popup alert dialog — appears when sensitive data is detected.
Runs on the Tkinter main thread (called via dashboard.after()).

Two actions:
  - "Keep & Dismiss"  → closes popup, clipboard unchanged
  - "Clear Clipboard" → clears clipboard, then closes
"""
import pyperclip
import tkinter as tk
from tkinter import ttk


# Risk-level colour scheme
_COLORS = {
    "HIGH":   {"bg": "#2d0a0a", "accent": "#ff4444", "badge_bg": "#ff4444", "badge_fg": "#fff"},
    "MEDIUM": {"bg": "#2d2000", "accent": "#ffaa00", "badge_bg": "#ffaa00", "badge_fg": "#000"},
    "SAFE":   {"bg": "#0a2d0a", "accent": "#44ff88", "badge_bg": "#44ff88", "badge_fg": "#000"},
}


def show_popup_alert(parent_root: tk.Tk, event: dict):
    """
    Show a modal alert window.

    parent_root : the main Tk() root (for proper parenting)
    event       : dict from AlertManager containing risk_result, content, etc.
    """
    risk_result = event["risk_result"]
    content     = event["content"]
    score       = risk_result["score"]
    level       = risk_result["level"]
    reasons     = risk_result.get("reasons", [])

    colors = _COLORS.get(level, _COLORS["MEDIUM"])

    # ── Window setup ──────────────────────────────────────────────────────────
    win = tk.Toplevel(parent_root)
    win.title("🛡 Sentinel AI — Security Alert")
    win.configure(bg=colors["bg"])
    win.geometry("520x420")
    win.resizable(False, False)
    win.grab_set()                    # Modal
    win.lift()
    win.attributes("-topmost", True)

    # ── Header ────────────────────────────────────────────────────────────────
    hdr = tk.Frame(win, bg=colors["accent"], height=6)
    hdr.pack(fill="x")

    title_frame = tk.Frame(win, bg=colors["bg"], pady=14)
    title_frame.pack(fill="x", padx=20)

    tk.Label(
        title_frame,
        text="⚠  SENSITIVE DATA DETECTED",
        font=("Segoe UI", 14, "bold"),
        fg=colors["accent"],
        bg=colors["bg"],
    ).pack(side="left")

    # Risk score badge
    badge = tk.Label(
        title_frame,
        text=f" Risk: {score}/100 ",
        font=("Segoe UI", 11, "bold"),
        fg=colors["badge_fg"],
        bg=colors["badge_bg"],
        padx=8, pady=2,
    )
    badge.pack(side="right")

    # ── Separator ─────────────────────────────────────────────────────────────
    tk.Frame(win, bg=colors["accent"], height=1).pack(fill="x", padx=20)

    # ── Why it was flagged ────────────────────────────────────────────────────
    tk.Label(
        win,
        text="Why flagged:",
        font=("Segoe UI", 10, "bold"),
        fg="#cccccc",
        bg=colors["bg"],
        anchor="w",
    ).pack(fill="x", padx=20, pady=(12, 2))

    reasons_frame = tk.Frame(win, bg=colors["bg"])
    reasons_frame.pack(fill="x", padx=20)

    for reason in reasons[:4]:       # Show max 4 reasons
        tk.Label(
            reasons_frame,
            text=f"  • {reason}",
            font=("Segoe UI", 9),
            fg="#eeeeee",
            bg=colors["bg"],
            anchor="w",
            wraplength=470,
            justify="left",
        ).pack(fill="x")

    # ── Content preview ───────────────────────────────────────────────────────
    tk.Label(
        win,
        text="Content preview (first 100 chars):",
        font=("Segoe UI", 10, "bold"),
        fg="#cccccc",
        bg=colors["bg"],
        anchor="w",
    ).pack(fill="x", padx=20, pady=(14, 2))

    preview_box = tk.Text(
        win,
        height=3,
        font=("Consolas", 9),
        bg="#111111",
        fg="#dddddd",
        relief="flat",
        padx=8, pady=6,
        wrap="word",
    )
    preview_box.insert("1.0", content[:100] + ("..." if len(content) > 100 else ""))
    preview_box.config(state="disabled")
    preview_box.pack(fill="x", padx=20)

    # ── Action buttons ────────────────────────────────────────────────────────
    btn_frame = tk.Frame(win, bg=colors["bg"], pady=18)
    btn_frame.pack(fill="x", padx=20)

    def on_keep():
        win.destroy()

    def on_clear():
        pyperclip.copy("")
        win.destroy()

    tk.Button(
        btn_frame,
        text="Keep & Dismiss",
        command=on_keep,
        font=("Segoe UI", 10),
        bg="#333333",
        fg="#ffffff",
        relief="flat",
        padx=16, pady=8,
        cursor="hand2",
        activebackground="#444444",
    ).pack(side="right", padx=(8, 0))

    tk.Button(
        btn_frame,
        text="🗑  Clear Clipboard",
        command=on_clear,
        font=("Segoe UI", 10, "bold"),
        bg=colors["accent"],
        fg=colors["badge_fg"],
        relief="flat",
        padx=16, pady=8,
        cursor="hand2",
        activebackground=colors["accent"],
    ).pack(side="right")
