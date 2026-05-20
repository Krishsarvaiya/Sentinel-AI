from tkinter import messagebox
import tkinter as tk


def show_alert(message):

    root = tk.Tk()

    root.withdraw()

    messagebox.showwarning(
        "AI Clipboard Security Alert",
        message
    )

    root.destroy()
