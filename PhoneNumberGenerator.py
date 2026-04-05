"""
Phone Number Generator — Desktop App
Run with: python PhoneNumberGenerator.py
Requires Python 3.6+ (tkinter is built-in)
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import time


# ── Colour palette (adapts to OS light/dark via system colours where possible)
BG        = "#1C1C1E"
BG2       = "#2C2C2E"
BG3       = "#3A3A3C"
ACCENT    = "#30D158"   # green
ACCENT2   = "#FF9F0A"   # amber (random-digits highlight)
TEXT      = "#F2F2F7"
TEXT2     = "#AEAEB2"
TEXT3     = "#636366"
BORDER    = "#48484A"
RED       = "#FF453A"
RADIUS    = 8


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


class RoundedFrame(tk.Canvas):
    """A canvas that draws a rounded-rectangle background."""
    def __init__(self, parent, bg=BG2, radius=RADIUS, **kw):
        super().__init__(parent, bg=parent["bg"] if isinstance(parent, tk.Widget) else BG,
                         highlightthickness=0, **kw)
        self._bg = bg
        self._r  = radius
        self.bind("<Configure>", self._redraw)

    def _redraw(self, e=None):
        self.delete("bg")
        w, h, r = self.winfo_width(), self.winfo_height(), self._r
        self.create_rounded_rect(0, 0, w, h, r, fill=self._bg, outline=BORDER,
                                  width=1, tags="bg")
        self.tag_lower("bg")

    def create_rounded_rect(self, x1, y1, x2, y2, r, **kw):
        pts = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r,
               x2,y2-r, x2,y2, x2-r,y2, x1+r,y2,
               x1,y2, x1,y2-r, x1,y1+r, x1,y1]
        return self.create_polygon(pts, smooth=True, **kw)


class FormatCard(tk.Frame):
    def __init__(self, parent, index, on_remove, on_change, **kw):
        super().__init__(parent, bg=BG2, **kw)
        self.index     = index
        self.on_remove = on_remove
        self.on_change = on_change
        self._build()

    def _build(self):
        # header row
        hdr = tk.Frame(self, bg=BG2)
        hdr.pack(fill="x", padx=14, pady=(12, 6))
        tk.Label(hdr, text=f"Format {self.index}", font=("SF Pro Text", 11),
                 fg=TEXT2, bg=BG2).pack(side="left")
        self.remove_btn = tk.Button(hdr, text="✕ remove", font=("SF Pro Text", 10),
                                    fg=TEXT3, bg=BG2, activeforeground=RED,
                                    activebackground=BG2, relief="flat", cursor="hand2",
                                    command=self.on_remove)
        self.remove_btn.pack(side="right")

        # fields grid
        grid = tk.Frame(self, bg=BG2)
        grid.pack(fill="x", padx=14, pady=(0, 10))
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=0, minsize=110)
        grid.columnconfigure(2, weight=1)

        tk.Label(grid, text="Fixed prefix", font=("SF Pro Text", 10),
                 fg=TEXT2, bg=BG2).grid(row=0, column=0, sticky="w", pady=(0,3))
        tk.Label(grid, text="Separator", font=("SF Pro Text", 10),
                 fg=TEXT2, bg=BG2).grid(row=0, column=1, sticky="w", padx=(10,0), pady=(0,3))
        tk.Label(grid, text="Output filename", font=("SF Pro Text", 10),
                 fg=TEXT2, bg=BG2).grid(row=0, column=2, sticky="w", padx=(10,0), pady=(0,3))

        self.prefix_var = tk.StringVar(value="0300")
        self.sep_var    = tk.StringVar(value=" ")
        self.fname_var  = tk.StringVar(value=f"format{self.index}_output.txt")

        for v in (self.prefix_var, self.sep_var, self.fname_var):
            v.trace_add("write", lambda *_: self.on_change())

        prefix_entry = tk.Entry(grid, textvariable=self.prefix_var, font=("SF Pro Mono", 12),
                                bg=BG3, fg=TEXT, insertbackground=TEXT,
                                relief="flat", bd=0)
        prefix_entry.grid(row=1, column=0, sticky="ew", ipady=7, padx=(0,0))

        sep_menu = ttk.Combobox(grid, textvariable=self.sep_var, width=8,
                                values=[" (space)", "- (dash)", ". (dot)", "(none)"],
                                state="readonly", font=("SF Pro Text", 11))
        sep_menu.grid(row=1, column=1, sticky="ew", padx=(10,0), ipady=4)
        sep_menu.bind("<<ComboboxSelected>>", lambda e: (self._map_sep(), self.on_change()))

        fname_frame = tk.Frame(grid, bg=BG2)
        fname_frame.grid(row=1, column=2, sticky="ew", padx=(10,0))
        fname_frame.columnconfigure(0, weight=1)
        fname_entry = tk.Entry(fname_frame, textvariable=self.fname_var, font=("SF Pro Mono", 11),
                               bg=BG3, fg=TEXT, insertbackground=TEXT,
                               relief="flat", bd=0)
        fname_entry.grid(row=0, column=0, sticky="ew", ipady=7)
        tk.Button(fname_frame, text="📁", font=("SF Pro Text", 11),
                  bg=BG3, fg=TEXT2, activebackground=BG3, relief="flat",
                  cursor="hand2", command=self._browse).grid(row=0, column=1, padx=(4,0))

        # preview
        prev_frame = tk.Frame(self, bg=BG3)
        prev_frame.pack(fill="x", padx=14, pady=(0, 14))
        tk.Label(prev_frame, text="Preview: ", font=("SF Pro Text", 10),
                 fg=TEXT3, bg=BG3).pack(side="left", padx=(8,0), pady=6)
        self.prev_label = tk.Label(prev_frame, text="", font=("SF Pro Mono", 12),
                                   fg=ACCENT, bg=BG3)
        self.prev_label.pack(side="left", pady=6)

        # divider
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=14)

    def _map_sep(self):
        mapping = {" (space)": " ", "- (dash)": "-", ". (dot)": ".", "(none)": ""}
        raw = self.sep_var.get()
        if raw in mapping:
            self.sep_var.set(mapping[raw])

    def _browse(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=self.fname_var.get()
        )
        if path:
            self.fname_var.set(path)

    def get_sep(self):
        s = self.sep_var.get()
        mapping = {" (space)": " ", "- (dash)": "-", ". (dot)": ".", "(none)": ""}
        return mapping.get(s, s)

    def update_preview(self, n_digits):
        rand = "0" * n_digits
        sep  = self.get_sep()
        self.prev_label.config(text=f"{self.prefix_var.get()}{sep}{rand}")

    def get_config(self):
        return {
            "prefix":   self.prefix_var.get(),
            "sep":      self.get_sep(),
            "filename": self.fname_var.get(),
        }


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Phone Number Generator")
        self.configure(bg=BG)
        self.minsize(680, 600)
        self.geometry("780x720")
        self.resizable(True, True)

        self._formats   = []
        self._format_idx = 0
        self._running   = False

        self._style()
        self._build_ui()
        self._add_format(prefix="0300",      fname="format1_0300.txt")
        self._add_format(prefix="+92 300",   fname="format2_+92_300.txt")
        self._update_stats()

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=BG3, background=BG3,
                        foreground=TEXT, bordercolor=BORDER, arrowcolor=TEXT2,
                        selectbackground=BG3, selectforeground=TEXT)
        style.map("TCombobox", fieldbackground=[("readonly", BG3)])
        style.configure("Vertical.TScrollbar", background=BG2, troughcolor=BG,
                        bordercolor=BG, arrowcolor=TEXT3, relief="flat")

    def _build_ui(self):
        # ── Top bar
        top = tk.Frame(self, bg=BG, pady=16)
        top.pack(fill="x", padx=24)
        tk.Label(top, text="Phone Number Generator",
                 font=("SF Pro Display", 18, "bold"), fg=TEXT, bg=BG).pack(side="left")

        # ── Scrollable formats area
        self.canvas_frame = tk.Canvas(self, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical",
                                  command=self.canvas_frame.yview)
        self.canvas_frame.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas_frame.pack(fill="both", expand=True, padx=24)

        self.inner = tk.Frame(self.canvas_frame, bg=BG)
        self.canvas_window = self.canvas_frame.create_window(
            (0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", self._on_inner_configure)
        self.canvas_frame.bind("<Configure>", self._on_canvas_configure)
        self.canvas_frame.bind("<MouseWheel>", self._on_mousewheel)

        # Section: formats
        sec1 = tk.Frame(self.inner, bg=BG)
        sec1.pack(fill="x", pady=(0, 10))
        row_hdr = tk.Frame(sec1, bg=BG)
        row_hdr.pack(fill="x", pady=(0, 8))
        tk.Label(row_hdr, text="OUTPUT FORMATS", font=("SF Pro Text", 10),
                 fg=TEXT3, bg=BG).pack(side="left")
        tk.Button(row_hdr, text="+ Add format", font=("SF Pro Text", 10),
                  fg=ACCENT, bg=BG, activeforeground=ACCENT,
                  activebackground=BG, relief="flat", cursor="hand2",
                  command=self._add_format).pack(side="right")

        self.formats_frame = tk.Frame(sec1, bg=BG2,
                                      highlightbackground=BORDER,
                                      highlightthickness=1)
        self.formats_frame.pack(fill="x")

        # Section: random digits
        sec2 = tk.Frame(self.inner, bg=BG)
        sec2.pack(fill="x", pady=(14, 0))
        tk.Label(sec2, text="RANDOM DIGITS", font=("SF Pro Text", 10),
                 fg=TEXT3, bg=BG).pack(anchor="w", pady=(0, 8))

        dig_card = tk.Frame(sec2, bg=BG2, highlightbackground=BORDER, highlightthickness=1)
        dig_card.pack(fill="x")
        inner_dig = tk.Frame(dig_card, bg=BG2)
        inner_dig.pack(fill="x", padx=14, pady=12)

        tk.Label(inner_dig, text="Number of random digits:",
                 font=("SF Pro Text", 12), fg=TEXT2, bg=BG2).grid(row=0, column=0, sticky="w")

        self.digits_var = tk.IntVar(value=7)
        spin = tk.Spinbox(inner_dig, from_=1, to=12, textvariable=self.digits_var,
                          width=5, font=("SF Pro Mono", 14), bg=BG3, fg=TEXT,
                          buttonbackground=BG3, relief="flat", bd=0,
                          insertbackground=TEXT,
                          command=self._update_stats)
        spin.grid(row=0, column=1, padx=14, ipady=6)
        spin.bind("<KeyRelease>", lambda e: self._update_stats())

        tk.Label(inner_dig, text="Total combinations:",
                 font=("SF Pro Text", 12), fg=TEXT2, bg=BG2).grid(row=0, column=2, sticky="w", padx=(20,0))
        self.combos_label = tk.Label(inner_dig, text="10,000,000",
                                     font=("SF Pro Mono", 14), fg=ACCENT2, bg=BG2)
        self.combos_label.grid(row=0, column=3, padx=8)

        # Section: output folder
        sec3 = tk.Frame(self.inner, bg=BG)
        sec3.pack(fill="x", pady=(14, 0))
        tk.Label(sec3, text="OUTPUT FOLDER (optional)", font=("SF Pro Text", 10),
                 fg=TEXT3, bg=BG).pack(anchor="w", pady=(0, 8))

        fold_card = tk.Frame(sec3, bg=BG2, highlightbackground=BORDER, highlightthickness=1)
        fold_card.pack(fill="x")
        fold_inner = tk.Frame(fold_card, bg=BG2)
        fold_inner.pack(fill="x", padx=14, pady=10)
        fold_inner.columnconfigure(0, weight=1)

        self.folder_var = tk.StringVar(value=os.path.expanduser("~"))
        tk.Entry(fold_inner, textvariable=self.folder_var, font=("SF Pro Mono", 11),
                 bg=BG3, fg=TEXT, insertbackground=TEXT,
                 relief="flat", bd=0).grid(row=0, column=0, sticky="ew", ipady=7, padx=(0,8))
        tk.Button(fold_inner, text="Browse", font=("SF Pro Text", 11),
                  bg=BG3, fg=TEXT2, activebackground=BG3, relief="flat",
                  cursor="hand2", command=self._browse_folder).grid(row=0, column=1)

        # Stats row
        sec4 = tk.Frame(self.inner, bg=BG)
        sec4.pack(fill="x", pady=(14, 0))
        self.stat_files  = self._stat_card(sec4, "0", "output files")
        self.stat_lines  = self._stat_card(sec4, "0", "lines per file")
        self.stat_size   = self._stat_card(sec4, "~0 MB", "est. size each")

        # Generate button + progress
        bottom = tk.Frame(self.inner, bg=BG)
        bottom.pack(fill="x", pady=(18, 24))

        self.gen_btn = tk.Button(bottom, text="Generate Files",
                                 font=("SF Pro Display", 14, "bold"),
                                 fg=BG, bg=ACCENT, activeforeground=BG,
                                 activebackground="#25A244",
                                 relief="flat", bd=0, cursor="hand2",
                                 pady=14, command=self._start)
        self.gen_btn.pack(fill="x")

        self.progress_frame = tk.Frame(bottom, bg=BG)
        self.progress_frame.pack(fill="x", pady=(12, 0))
        self.progress_frame.pack_forget()

        self.progress_bar = ttk.Progressbar(self.progress_frame, mode="determinate",
                                            maximum=100)
        self.progress_bar.pack(fill="x")
        style = ttk.Style()
        style.configure("green.Horizontal.TProgressbar",
                        troughcolor=BG2, background=ACCENT, bordercolor=BG, lightcolor=ACCENT, darkcolor=ACCENT)
        self.progress_bar.config(style="green.Horizontal.TProgressbar")

        self.progress_label = tk.Label(self.progress_frame, text="",
                                       font=("SF Pro Mono", 11), fg=TEXT2, bg=BG)
        self.progress_label.pack(anchor="w", pady=(6, 0))

        self.done_label = tk.Label(bottom, text="",
                                   font=("SF Pro Text", 11), fg=ACCENT, bg=BG)
        self.done_label.pack(anchor="w", pady=(8, 0))

    def _stat_card(self, parent, val, lbl):
        f = tk.Frame(parent, bg=BG2, highlightbackground=BORDER, highlightthickness=1)
        f.pack(side="left", expand=True, fill="x", padx=(0, 8))
        v_lbl = tk.Label(f, text=val, font=("SF Pro Mono", 18, "bold"), fg=TEXT, bg=BG2)
        v_lbl.pack(pady=(12, 2))
        tk.Label(f, text=lbl, font=("SF Pro Text", 10), fg=TEXT2, bg=BG2).pack(pady=(0, 12))
        return v_lbl

    def _on_inner_configure(self, e):
        self.canvas_frame.configure(scrollregion=self.canvas_frame.bbox("all"))

    def _on_canvas_configure(self, e):
        self.canvas_frame.itemconfig(self.canvas_window, width=e.width)

    def _on_mousewheel(self, e):
        self.canvas_frame.yview_scroll(int(-1 * (e.delta / 120)), "units")

    def _add_format(self, prefix=None, fname=None):
        self._format_idx += 1
        idx = self._format_idx
        card = FormatCard(self.formats_frame, idx,
                          on_remove=lambda c=None, i=idx: self._remove_format(i),
                          on_change=self._update_stats)
        if prefix:
            card.prefix_var.set(prefix)
        if fname:
            card.fname_var.set(fname)
        card.pack(fill="x")
        self._formats.append((idx, card))
        self._update_stats()

    def _remove_format(self, idx):
        if len(self._formats) <= 1:
            messagebox.showwarning("Cannot remove", "You need at least one format.")
            return
        self._formats = [(i, c) for i, c in self._formats if i != idx]
        for widget in self.formats_frame.winfo_children():
            widget.destroy()
        for i, (_, card) in enumerate(self._formats):
            card = FormatCard(self.formats_frame, i+1,
                              on_remove=lambda c=None, ii=card.index: self._remove_format(ii),
                              on_change=self._update_stats)
            card.pack(fill="x")
        self._formats = [(c.index, c) for c in self.formats_frame.winfo_children()
                         if isinstance(c, FormatCard)]
        self._update_stats()

    def _update_stats(self, *_):
        try:
            n = int(self.digits_var.get())
        except Exception:
            n = 7
        total = 10 ** n
        self.combos_label.config(text=f"{total:,}")

        cards = [c for c in self.formats_frame.winfo_children() if isinstance(c, FormatCard)]
        for c in cards:
            c.update_preview(n)

        self.stat_files.config(text=str(len(cards)))
        lines_str = f"{total/1e6:.0f}M" if total >= 1e6 else f"{total:,}"
        self.stat_lines.config(text=lines_str)

        prefix_len = len(cards[0].prefix_var.get()) if cards else 4
        sep_len    = 1
        avg_line   = prefix_len + sep_len + n + 1
        est_mb     = total * avg_line / 1e6
        size_str   = f"~{est_mb/1e3:.1f} GB" if est_mb >= 1000 else f"~{est_mb:.0f} MB"
        self.stat_size.config(text=size_str)

    def _browse_folder(self):
        d = filedialog.askdirectory()
        if d:
            self.folder_var.set(d)

    def _start(self):
        if self._running:
            return
        cards = [c for c in self.formats_frame.winfo_children() if isinstance(c, FormatCard)]
        configs = [c.get_config() for c in cards]
        try:
            n = int(self.digits_var.get())
            assert 1 <= n <= 12
        except Exception:
            messagebox.showerror("Invalid", "Digits must be between 1 and 12.")
            return

        folder = self.folder_var.get().strip()

        self._running = True
        self.gen_btn.config(state="disabled", text="Generating…", bg=BG3, fg=TEXT2)
        self.done_label.config(text="")
        self.progress_frame.pack(fill="x", pady=(12, 0))
        self.progress_bar["value"] = 0
        self.progress_label.config(text="Starting…")

        t = threading.Thread(target=self._generate,
                             args=(configs, n, folder), daemon=True)
        t.start()

    def _generate(self, configs, n, folder):
        total  = 10 ** n
        CHUNK  = 100_000
        files  = []
        start  = time.time()

        try:
            handles = []
            for cfg in configs:
                fname = cfg["filename"]
                if not os.path.isabs(fname):
                    fname = os.path.join(folder, fname)
                handles.append(open(fname, "w", buffering=1 << 20))
                files.append(fname)

            for i in range(0, total, CHUNK):
                end = min(i + CHUNK, total)
                for j in range(i, end):
                    suffix = str(j).zfill(n)
                    for k, cfg in enumerate(configs):
                        handles[k].write(cfg["prefix"] + cfg["sep"] + suffix + "\n")

                pct  = int((end / total) * 100)
                done = end
                elapsed = time.time() - start
                rate = done / elapsed if elapsed > 0 else 0
                remaining = (total - done) / rate if rate > 0 else 0
                msg = (f"{done:,} / {total:,} ({pct}%)  —  "
                       f"{rate/1e6:.1f}M lines/s  —  "
                       f"ETA {remaining:.0f}s")
                self.after(0, self._update_progress, pct, msg)

            for h in handles:
                h.close()

            elapsed = time.time() - start
            sizes = [os.path.getsize(f) for f in files]
            size_strs = [f"{s/1e6:.1f} MB" if s < 1e9 else f"{s/1e9:.2f} GB"
                         for s in sizes]
            summary = f"Done in {elapsed:.1f}s  ·  " + "  ·  ".join(
                f"{os.path.basename(f)} ({s})" for f, s in zip(files, size_strs))
            self.after(0, self._finish, summary)

        except Exception as e:
            for h in handles:
                try: h.close()
                except: pass
            self.after(0, self._error, str(e))

    def _update_progress(self, pct, msg):
        self.progress_bar["value"] = pct
        self.progress_label.config(text=msg)

    def _finish(self, summary):
        self._running = False
        self.progress_bar["value"] = 100
        self.progress_label.config(text="Complete!")
        self.gen_btn.config(state="normal", text="Generate Files", bg=ACCENT, fg=BG)
        self.done_label.config(text=f"✓  {summary}", fg=ACCENT)

    def _error(self, msg):
        self._running = False
        self.gen_btn.config(state="normal", text="Generate Files", bg=ACCENT, fg=BG)
        self.progress_frame.pack_forget()
        messagebox.showerror("Error", f"Generation failed:\n{msg}")


if __name__ == "__main__":
    app = App()
    app.mainloop()
