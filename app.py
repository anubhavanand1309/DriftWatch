"""DriftWatch: run this file to start the app.   python app.py"""

import tkinter as tk
from tkinter import ttk

import drift_engine as de
import theme
from screens.data_screen import DataScreen
from screens.results_screen import ResultsScreen


def main():
    root = tk.Tk()
    root.title("DriftWatch - Data Drift Monitor")
    root.geometry("1000x720")
    root.minsize(860, 640)
    root.config(bg=theme.BG)
    theme.apply_styles(root)

    # Header bar
    header = tk.Frame(root, bg=theme.NAVY)
    header.pack(fill="x")
    tk.Label(
        header, text="DriftWatch", font=theme.FONT_TITLE, bg=theme.NAVY, fg="white"
    ).pack(side="left", padx=20, pady=12)
    tk.Label(
        header,
        text="Data drift monitoring dashboard",
        font=theme.FONT,
        bg=theme.NAVY,
        fg="#c9d6ff",
    ).pack(side="left", pady=12)

    # Two tabs: 1. Data   2. Results
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=15, pady=15)

    results_screen = ResultsScreen(notebook)

    def run_analysis(df_old, df_new):
        """Called when the user clicks Analyze Drift."""
        result = de.analyze(df_old, df_new)  # the statistics happen in drift_engine.py
        results_screen.show_results(df_old, df_new, result)
        notebook.tab(results_screen, state="normal")
        notebook.select(results_screen)

    def clear_results():
        """Called when the user clicks Reset."""
        notebook.tab(results_screen, state="disabled")

    data_screen = DataScreen(notebook, on_analyze=run_analysis, on_reset=clear_results)
    notebook.add(data_screen, text="1. Data")
    notebook.add(results_screen, text="2. Results", state="disabled")

    root.mainloop()


if __name__ == "__main__":
    main()
