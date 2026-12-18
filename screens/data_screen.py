"""Screen 1: load the old and new CSV files, preview them, check the columns."""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import pandas as pd

import theme

MAX_PREVIEW_ROWS = 100


class DataScreen(tk.Frame):
    def __init__(self, parent, on_analyze=None, on_reset=None):
        super().__init__(parent, bg=theme.BG)

        # Functions given by app.py: what to do on "Analyze" and on "Reset"
        self.on_analyze = on_analyze
        self.on_reset = on_reset

        # The two datasets (None means "not loaded yet")
        self.df_old = None
        self.df_new = None

        # Tkinter variables: when we .set() them, the labels update by themselves
        self.old_info_var = tk.StringVar(value="No file loaded")
        self.new_info_var = tk.StringVar(value="No file loaded")
        self.view_var = tk.StringVar(value="old")  # which dataset the table shows
        self.status_var = tk.StringVar(value="Load both datasets to begin.")

        self._build_load_card()
        self._build_preview_card()
        self._build_status_bar()

    # ------------------------------------------------------------------
    # Building the screen
    # ------------------------------------------------------------------
    def _build_load_card(self):
        card = tk.Frame(self, bg=theme.WHITE, padx=20, pady=15)
        card.pack(fill="x")
        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=1)

        self._make_loader(card, 0, "Load Old Dataset (training data)", "old", self.old_info_var)
        self._make_loader(card, 1, "Load New Dataset (incoming data)", "new", self.new_info_var)

    def _make_loader(self, parent, column, button_text, which, info_var):
        box = tk.Frame(parent, bg=theme.WHITE)
        box.grid(row=0, column=column, sticky="w", padx=10)
        tk.Button(
            box,
            text=button_text,
            command=lambda: self.load_file(which),
            bg=theme.NAVY,
            fg="white",
            font=theme.FONT_BOLD,
            padx=10,
            pady=4,
        ).pack(anchor="w")
        tk.Label(
            box, textvariable=info_var, bg=theme.WHITE, fg=theme.GREY, font=theme.FONT_SMALL
        ).pack(anchor="w", pady=(6, 0))

    def _build_preview_card(self):
        card = tk.Frame(self, bg=theme.WHITE, padx=15, pady=10)
        card.pack(fill="both", expand=True, pady=(12, 0))

        # Top row: title, choice of dataset, reset button
        top = tk.Frame(card, bg=theme.WHITE)
        top.pack(fill="x", pady=(0, 8))
        tk.Label(
            top,
            text=f"Preview (first {MAX_PREVIEW_ROWS} rows):",
            bg=theme.WHITE,
            font=theme.FONT_BOLD,
        ).pack(side="left")
        for text, value in (("Old data", "old"), ("New data", "new")):
            tk.Radiobutton(
                top,
                text=text,
                variable=self.view_var,
                value=value,
                command=self.show_preview,
                bg=theme.WHITE,
                font=theme.FONT,
            ).pack(side="left", padx=(12, 0))
        tk.Button(
            top,
            text="Reset",
            command=self.reset,
            bg="grey",
            fg="white",
            font=theme.FONT,
            width=8,
        ).pack(side="right")

        # The table with scrollbars
        table_frame = tk.Frame(card, bg=theme.WHITE)
        table_frame.pack(fill="both", expand=True)
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(table_frame, show="headings")
        y_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

    def _build_status_bar(self):
        bar = tk.Frame(self, bg=theme.BG)
        bar.pack(fill="x", pady=(10, 0))

        self.status_label = tk.Label(
            bar,
            textvariable=self.status_var,
            anchor="w",
            bg=theme.BG,
            fg=theme.GREY,
            font=theme.FONT_BOLD,
        )
        self.status_label.pack(side="left", fill="x", expand=True)

        self.analyze_btn = tk.Button(
            bar,
            text="Analyze Drift",
            command=self.analyze,
            bg=theme.NAVY,
            fg="white",
            disabledforeground="#9aa7c7",
            font=theme.FONT_BOLD,
            padx=16,
            pady=4,
            state="disabled",  # switched on when both files are ready
        )
        self.analyze_btn.pack(side="right")

    # ------------------------------------------------------------------
    # What the buttons do
    # ------------------------------------------------------------------
    def load_file(self, which):
        """Ask for a CSV file, read it, show it. `which` is 'old' or 'new'."""
        path = filedialog.askopenfilename(
            title=f"Choose the {which} dataset",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not path:  # user pressed Cancel
            return

        try:
            df = pd.read_csv(path)
        except Exception as error:
            messagebox.showerror("Error", f"Could not read this file as a CSV.\n\n{error}")
            return

        if df.empty or len(df.columns) == 0:
            messagebox.showerror("Error", "This file has no data rows.")
            return

        info = f"{os.path.basename(path)}  ({len(df)} rows, {len(df.columns)} columns)"
        if which == "old":
            self.df_old = df
            self.old_info_var.set(info)
        else:
            self.df_new = df
            self.new_info_var.set(info)

        self.view_var.set(which)  # show the file that was just loaded
        self.show_preview()
        self.update_status(notify=True)

    def show_preview(self):
        """Fill the table with the first rows of the selected dataset."""
        df = self.df_old if self.view_var.get() == "old" else self.df_new

        self.tree.delete(*self.tree.get_children())
        if df is None:
            self.tree["columns"] = ()
            return

        columns = [str(c) for c in df.columns]
        self.tree["columns"] = columns
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="w", stretch=False)

        for row in df.head(MAX_PREVIEW_ROWS).itertuples(index=False):
            self.tree.insert("", "end", values=["" if pd.isna(v) else v for v in row])

    def update_status(self, notify=False):
        """Update the status line and switch the Analyze button on or off."""
        ready = self._check_columns(notify)
        self.analyze_btn.config(state="normal" if ready else "disabled")

    def _check_columns(self, notify):
        """Check the column names. Returns True when the files can be analyzed."""
        if self.df_old is None and self.df_new is None:
            self._set_status("Load both datasets to begin.", theme.GREY)
            return False
        if self.df_old is None or self.df_new is None:
            missing = "old" if self.df_old is None else "new"
            self._set_status(f"Now load the {missing} dataset.", theme.GREY)
            return False

        old_cols = list(self.df_old.columns)
        new_cols = list(self.df_new.columns)
        missing_in_new = [c for c in old_cols if c not in new_cols]
        extra_in_new = [c for c in new_cols if c not in old_cols]
        common = len(old_cols) - len(missing_in_new)
        plural = "column" if common == 1 else "columns"

        if common == 0:
            self._set_status("No common columns: these two files cannot be compared.", theme.RED)
            if notify:
                messagebox.showerror(
                    "Error", "The two datasets have no column names in common."
                )
            return False

        if missing_in_new or extra_in_new:
            self._set_status(
                f"Warning: only {common} common {plural} will be compared.", theme.ORANGE
            )
            if notify:
                messagebox.showwarning(
                    "Columns do not fully match",
                    f"Only the {common} common {plural} will be compared.\n\n"
                    f"In old data but not in new: {', '.join(map(str, missing_in_new)) or 'none'}\n"
                    f"In new data but not in old: {', '.join(map(str, extra_in_new)) or 'none'}",
                )
            return True

        self._set_status(f"Columns match ({common} columns). Ready for analysis.", theme.GREEN)
        return True

    def analyze(self):
        """Hand both datasets to app.py, which runs the engine and shows the results."""
        if self.on_analyze is None:
            return
        try:
            self.on_analyze(self.df_old, self.df_new)
        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def reset(self):
        """Forget both datasets and clear the screen."""
        self.df_old = None
        self.df_new = None
        self.old_info_var.set("No file loaded")
        self.new_info_var.set("No file loaded")
        self.view_var.set("old")
        self.show_preview()
        self.update_status()
        if self.on_reset is not None:
            self.on_reset()

    def _set_status(self, text, color):
        self.status_var.set(text)
        self.status_label.config(fg=color)
