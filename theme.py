"""Shared look for every DriftWatch screen: colors, fonts and table style."""

from tkinter import ttk

NAVY = "#002366"
BG = "#f0f0f0"
WHITE = "white"
GREY = "#6b6b6b"
GREEN = "#1e7e34"
ORANGE = "#b8860b"
RED = "#b02a37"

FONT = ("Arial", 11)
FONT_BOLD = ("Arial", 11, "bold")
FONT_SMALL = ("Arial", 10)
FONT_TITLE = ("Arial", 20, "bold")
FONT_VERDICT = ("Arial", 15, "bold")


def apply_styles(root):
    """Style the ttk widgets (the table and the tabs)."""
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Treeview", font=FONT_SMALL, rowheight=24)
    style.configure(
        "Treeview.Heading",
        font=("Arial", 10, "bold"),
        background=NAVY,
        foreground="white",
    )
    style.map("Treeview.Heading", background=[("active", "#0b3a8f")])
    style.configure("TNotebook", background=BG, borderwidth=0)
    style.configure("TNotebook.Tab", font=FONT_BOLD, padding=(16, 6))
