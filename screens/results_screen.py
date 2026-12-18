"""Screen 2: show the drift results, the verdict, and a chart per column."""

import tkinter as tk
from tkinter import ttk

import numpy as np
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import drift_engine as de
import theme

ROW_COLORS = {
    "Stable": "#d4edda",
    "Warning": "#fff3cd",
    "Drift": "#f8d7da",
    "Skipped": "#e2e3e5",
}
OLD_COLOR = "#1f77b4"
NEW_COLOR = "#ff7f0e"
TABLE_COLUMNS = ("Column", "Type", "Method", "Score", "P-Value", "Status")


class ResultsScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=theme.BG)

        self.df_old = None
        self.df_new = None
        self.result = None

        self.verdict_var = tk.StringVar(value="Run an analysis to see results.")
        self.counts_var = tk.StringVar(value="")

        self._build_summary_card()
        self._build_table_card()
        self._build_chart_card()

    # ------------------------------------------------------------------
    # Building the screen
    # ------------------------------------------------------------------
    def _build_summary_card(self):
        card = tk.Frame(self, bg=theme.WHITE, padx=20, pady=12)
        card.pack(fill="x")
        self.verdict_label = tk.Label(
            card,
            textvariable=self.verdict_var,
            bg=theme.WHITE,
            fg=theme.GREY,
            font=theme.FONT_VERDICT,
            anchor="w",
        )
        self.verdict_label.pack(fill="x")
        tk.Label(
            card,
            textvariable=self.counts_var,
            bg=theme.WHITE,
            fg=theme.GREY,
            font=theme.FONT,
            anchor="w",
        ).pack(fill="x", pady=(4, 0))

    def _build_table_card(self):
        card = tk.Frame(self, bg=theme.WHITE, padx=15, pady=10)
        card.pack(fill="x", pady=(12, 0))
        tk.Label(
            card,
            text="Per-column results (click a row to see its chart):",
            bg=theme.WHITE,
            font=theme.FONT_BOLD,
        ).pack(anchor="w", pady=(0, 6))

        table_frame = tk.Frame(card, bg=theme.WHITE)
        table_frame.pack(fill="x")
        table_frame.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            table_frame, columns=TABLE_COLUMNS, show="headings", height=6, selectmode="browse"
        )
        widths = {"Column": 160, "Type": 100, "Method": 230, "Score": 100, "P-Value": 100, "Status": 100}
        for col in TABLE_COLUMNS:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=widths[col], anchor="w")
        for status, color in ROW_COLORS.items():
            self.tree.tag_configure(status, background=color)

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.grid(row=0, column=0, sticky="ew")
        scroll.grid(row=0, column=1, sticky="ns")
        self.tree.bind("<<TreeviewSelect>>", lambda event: self.draw_chart())

    def _build_chart_card(self):
        card = tk.Frame(self, bg=theme.WHITE, padx=10, pady=10)
        card.pack(fill="both", expand=True, pady=(12, 0))
        self.figure = Figure(figsize=(8, 3.2), dpi=100, layout="constrained")
        self.canvas = FigureCanvasTkAgg(self.figure, master=card)
        widget = self.canvas.get_tk_widget()
        widget.config(width=300, height=180)  # small request: the window decides the real size
        widget.pack(fill="both", expand=True)
        # On screens with display scaling (common on Windows laptops) matplotlib can
        # make the chart a little bigger than its frame. Re-fit it on every resize.
        widget.bind("<Configure>", self._fit_chart, add="+")

    def _fit_chart(self, event=None):
        # Wait until matplotlib has finished its own redraw, then correct the size.
        self.canvas.get_tk_widget().after_idle(self._refit_chart)

    def _refit_chart(self):
        widget = self.canvas.get_tk_widget()
        width, height = widget.winfo_width(), widget.winfo_height()
        dpi = self.figure.dpi
        current_w, current_h = self.figure.get_size_inches() * dpi
        if width > 1 and (abs(current_w - width) > 1 or abs(current_h - height) > 1):
            self.figure.set_size_inches(width / dpi, height / dpi, forward=False)
            self.canvas.draw_idle()

    # ------------------------------------------------------------------
    # Showing the results
    # ------------------------------------------------------------------
    def show_results(self, df_old, df_new, result):
        """Called by app.py after the engine has finished."""
        self.df_old = df_old
        self.df_new = df_new
        self.result = result

        # Verdict sentence, colored by how serious it is
        verdict = de.overall_verdict(result)
        self.verdict_var.set(verdict)
        if verdict.startswith("Retrain"):
            color = theme.RED
        elif verdict.startswith("Monitor"):
            color = theme.ORANGE
        elif verdict.startswith("Stable"):
            color = theme.GREEN
        else:
            color = theme.GREY
        self.verdict_label.config(fg=color)

        # Counts line: uses the count_status() function that YOU write
        counts = de.count_status(result)
        if counts:
            self.counts_var.set(
                f"Drift: {counts.get('Drift', 0)}     "
                f"Warning: {counts.get('Warning', 0)}     "
                f"Stable: {counts.get('Stable', 0)}"
            )
        else:
            self.counts_var.set("Write count_status() in drift_engine.py to see the counts here.")

        # Table rows
        self.tree.delete(*self.tree.get_children())
        for i, row in result.iterrows():
            self.tree.insert(
                "",
                "end",
                iid=str(i),
                values=(
                    row["Column"],
                    row["Type"],
                    row["Method"],
                    "-" if pd.isna(row["Score"]) else f"{row['Score']:.4f}",
                    "-" if pd.isna(row["P-Value"]) else f"{row['P-Value']:.4f}",
                    row["Status"],
                ),
                tags=(row["Status"],),
            )

        # Select the first row, which also draws its chart
        first = self.tree.get_children()
        if first:
            self.tree.selection_set(first[0])
        else:
            self.draw_chart()

    def draw_chart(self):
        """Draw old vs new for the column selected in the table."""
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        selected = self.tree.selection()
        if self.result is None or not selected:
            ax.text(0.5, 0.5, "Select a column to see its chart", ha="center", va="center")
            ax.set_axis_off()
            self.canvas.draw_idle()
            return

        row = self.result.iloc[int(selected[0])]
        col = row["Column"]

        if row["Status"] == "Skipped":
            ax.text(0.5, 0.5, f"'{col}' was skipped:\n{row['Method']}", ha="center", va="center")
            ax.set_axis_off()
        elif row["Type"] == "Numeric":
            self._draw_numeric(ax, col)
        else:
            self._draw_categorical(ax, col)

        self.canvas.draw_idle()

    def _draw_numeric(self, ax, col):
        old = self.df_old[col].dropna().astype(float)
        new = self.df_new[col].dropna().astype(float)
        bins = np.histogram_bin_edges(np.concatenate([old, new]), bins=20)
        ax.hist(old, bins=bins, alpha=0.55, density=True, color=OLD_COLOR, label="Old data")
        ax.hist(new, bins=bins, alpha=0.55, density=True, color=NEW_COLOR, label="New data")
        ax.set_title(f"{col}: distribution of old vs new values")
        ax.set_xlabel(col)
        ax.set_ylabel("Density")
        ax.legend()

    def _draw_categorical(self, ax, col):
        old = self.df_old[col].dropna().astype(str)
        new = self.df_new[col].dropna().astype(str)
        categories = sorted(set(old) | set(new))
        old_share = old.value_counts(normalize=True).reindex(categories, fill_value=0)
        new_share = new.value_counts(normalize=True).reindex(categories, fill_value=0)

        positions = np.arange(len(categories))
        width = 0.4
        ax.bar(positions - width / 2, old_share.to_numpy(), width, color=OLD_COLOR, label="Old data")
        ax.bar(positions + width / 2, new_share.to_numpy(), width, color=NEW_COLOR, label="New data")
        ax.set_xticks(positions)
        ax.set_xticklabels(categories, rotation=30 if len(categories) > 5 else 0)
        ax.set_title(f"{col}: share of each category, old vs new")
        ax.set_ylabel("Share of rows")
        ax.legend()
