import csv
import math
import os
import subprocess
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import customtkinter as ctk
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXE_PATH = os.path.join(BASE_DIR, "smart_resource.exe")
ACTIVE_CSV = os.path.join(BASE_DIR, "data", "_gui_active.csv")

PALETTE = {
    "light": {
        "bg_app": "#f1f5f9",
        "bg_card": "#ffffff",
        "bg_subtle": "#f8fafc",
        "border": "#e2e8f0",
        "border_strong": "#cbd5e1",
        "text_primary": "#0f172a",
        "text_secondary": "#475569",
        "text_muted": "#64748b",
        "tab_bg": "#e2e8f0",
        "tab_hover": "#cbd5e1",
        "pill_bg": "#eff6ff",
        "pill_fg": "#1d4ed8",
        "sel_bg": "#dbeafe",
        "sel_fg": "#1e3a8a",
        "opt_bg": "#dcfce7",
        "opt_fg": "#15803d",
        "imp_bg": "#eff6ff",
        "imp_fg": "#1e3a8a",
        "grid_line": "#e2e8f0",
    },
    "dark": {
        "bg_app": "#0b1120",
        "bg_card": "#111827",
        "bg_subtle": "#1e293b",
        "border": "#1f2937",
        "border_strong": "#334155",
        "text_primary": "#f8fafc",
        "text_secondary": "#cbd5e1",
        "text_muted": "#94a3b8",
        "tab_bg": "#1e293b",
        "tab_hover": "#334155",
        "pill_bg": "#1e3a8a",
        "pill_fg": "#93c5fd",
        "sel_bg": "#1d4ed8",
        "sel_fg": "#ffffff",
        "opt_bg": "#064e3b",
        "opt_fg": "#6ee7b7",
        "imp_bg": "#1e3a8a",
        "imp_fg": "#bfdbfe",
        "grid_line": "#334155",
    },
}

PRIMARY = "#2563eb"
PRIMARY_HOVER = "#1d4ed8"
HEADER_BG = "#1e3a8a"
SUCCESS = "#059669"
SUCCESS_HOVER = "#047857"
PURPLE = "#7c3aed"
AMBER = "#f59e0b"


def make_ctk_icon(name: str, color: str = "#ffffff", size: int = 16) -> ctk.CTkImage:
    """Draws crisp 4x supersampled icons with Pillow and wraps them in CTkImage."""
    scale = 4
    s = size * scale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = max(2, int(1.8 * scale))

    if name == "folder":
        d.polygon(
            [(2 * scale, 4 * scale), (7 * scale, 4 * scale), (9 * scale, 6 * scale),
             (14 * scale, 6 * scale), (14 * scale, 13 * scale), (2 * scale, 13 * scale)],
            outline=color,
            width=w,
        )
    elif name == "refresh":
        d.arc([3 * scale, 3 * scale, 13 * scale, 13 * scale], start=35, end=320, fill=color, width=w)
        d.polygon(
            [(11 * scale, 2 * scale), (14.5 * scale, 4.5 * scale), (11 * scale, 6.5 * scale)],
            fill=color,
        )
    elif name == "play":
        d.polygon(
            [(4.5 * scale, 3 * scale), (13 * scale, 8 * scale), (4.5 * scale, 13 * scale)],
            fill=color,
        )
    elif name == "target":
        d.ellipse([2.5 * scale, 2.5 * scale, 13.5 * scale, 13.5 * scale], outline=color, width=w)
        d.ellipse([6 * scale, 6 * scale, 10 * scale, 10 * scale], outline=color, width=w)
    elif name == "download":
        d.line([(8 * scale, 2.5 * scale), (8 * scale, 10.5 * scale)], fill=color, width=w)
        d.line([(5 * scale, 7.5 * scale), (8 * scale, 10.5 * scale), (11 * scale, 7.5 * scale)], fill=color, width=w)
        d.line([(3 * scale, 13.5 * scale), (13 * scale, 13.5 * scale)], fill=color, width=w)
    elif name == "sun":
        d.ellipse([5 * scale, 5 * scale, 11 * scale, 11 * scale], fill=color)
        for deg in range(0, 360, 45):
            rad = math.radians(deg)
            x1, y1 = 8 * scale + math.cos(rad) * 4.6 * scale, 8 * scale + math.sin(rad) * 4.6 * scale
            x2, y2 = 8 * scale + math.cos(rad) * 6.5 * scale, 8 * scale + math.sin(rad) * 6.5 * scale
            d.line([(x1, y1), (x2, y2)], fill=color, width=w)
    elif name == "moon":
        d.ellipse([3 * scale, 2.5 * scale, 13.5 * scale, 13.5 * scale], fill=color)
        d.ellipse([6.5 * scale, 1.5 * scale, 15.5 * scale, 10.5 * scale], fill=(0, 0, 0, 0))

    resized = img.resize((size, size), Image.Resampling.LANCZOS)
    return ctk.CTkImage(light_image=resized, dark_image=resized, size=(size, size))


def run_cpp_command(args):
    if not os.path.exists(EXE_PATH):
        raise FileNotFoundError(
            "smart_resource.exe not found.\nCompile your C++ code first:\n"
            "g++ -std=c++17 -O2 -Wall -Wextra -Iinclude src/main.cpp src/Algorithms.cpp src/Knapsack.cpp -o smart_resource.exe"
        )

    cmd = [EXE_PATH, "--cmd"] + [str(a) for a in args]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=BASE_DIR)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "C++ execution failed.")

    return result.stdout.strip().splitlines()


class HoverTooltip:
    """Floating tooltip for buttons, presets, and steppers."""

    def __init__(self, widget, text: str):
        self.widget = widget
        self.text = text
        self.tip_window = None
        widget.bind("<Enter>", self.show, add="+")
        widget.bind("<Leave>", self.hide, add="+")
        widget.bind("<ButtonPress>", self.hide, add="+")

    def set_text(self, text: str):
        self.text = text

    def show(self, _event=None):
        if self.tip_window or not self.text:
            return
        x = self.widget.winfo_rootx() + 8
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(
            tw,
            text=self.text,
            background="#0f172a",
            foreground="#f8fafc",
            relief="flat",
            padx=10,
            pady=5,
            font=("Segoe UI", 9),
        )
        label.pack()

    def hide(self, _event=None):
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None


class StepperInput(ctk.CTkFrame):
    """Numeric input flanked by clear (-) Decrease and (+) Increase buttons plus optional presets."""

    def __init__(
        self,
        master,
        minimum: int = 0,
        maximum: int = 100,
        value: int = 1,
        step: int = 1,
        unit: str = "",
        field_desc: str = "value",
        entry_width: int = 80,
        presets: list = None,
    ):
        super().__init__(master, fg_color="transparent")
        self.minimum = minimum
        self.maximum = maximum
        self.step = step
        self.field_desc = field_desc
        self._value = value
        self._enabled = True
        self.preset_buttons = []

        self.dec_btn = ctk.CTkButton(
            self,
            text="−",
            width=34,
            height=34,
            corner_radius=7,
            fg_color=("#f8fafc", "#1e293b"),
            hover_color=("#eff6ff", "#334155"),
            border_width=1,
            border_color=("#cbd5e1", "#475569"),
            text_color=("#0f172a", "#f8fafc"),
            font=("Segoe UI", 15, "bold"),
            command=self._decrease,
        )
        self.dec_btn.pack(side="left", padx=(0, 5))
        HoverTooltip(self.dec_btn, f"Decrease {field_desc} (-{step})")

        self.var = tk.StringVar(value=str(value))
        self.entry = ctk.CTkEntry(
            self,
            textvariable=self.var,
            width=entry_width,
            height=34,
            corner_radius=7,
            fg_color=("#ffffff", "#0f172a"),
            border_width=1,
            border_color=("#cbd5e1", "#475569"),
            text_color=("#0f172a", "#f8fafc"),
            justify="center",
            font=("Segoe UI", 11, "bold"),
        )
        self.entry.pack(side="left")
        self.entry.bind("<FocusOut>", self._commit_entry)
        self.entry.bind("<Return>", self._commit_entry)
        self.entry_tip = HoverTooltip(
            self.entry, f"Type {field_desc} ({minimum:,} to {maximum:,})"
        )

        self.inc_btn = ctk.CTkButton(
            self,
            text="+",
            width=34,
            height=34,
            corner_radius=7,
            fg_color=("#f8fafc", "#1e293b"),
            hover_color=("#eff6ff", "#334155"),
            border_width=1,
            border_color=("#cbd5e1", "#475569"),
            text_color=("#0f172a", "#f8fafc"),
            font=("Segoe UI", 15, "bold"),
            command=self._increase,
        )
        self.inc_btn.pack(side="left", padx=(5, 0))
        HoverTooltip(self.inc_btn, f"Increase {field_desc} (+{step})")

        if unit:
            ctk.CTkLabel(
                self,
                text=unit,
                text_color=("#475569", "#cbd5e1"),
                font=("Segoe UI", 11, "bold"),
            ).pack(side="left", padx=(6, 0))

        if presets:
            for p_val in presets:
                label = f"{p_val // 1000}K" if p_val >= 1000 and p_val % 1000 == 0 else str(p_val)
                chip = ctk.CTkButton(
                    self,
                    text=label,
                    width=38,
                    height=28,
                    corner_radius=6,
                    fg_color=("#eff6ff", "#1e293b"),
                    hover_color=("#dbeafe", "#334155"),
                    border_width=1,
                    border_color=("#bfdbfe", "#334155"),
                    text_color=("#1d4ed8", "#93c5fd"),
                    font=("Segoe UI", 10, "bold"),
                    command=lambda v=p_val: self.set(v),
                )
                chip.pack(side="left", padx=(5, 0))
                HoverTooltip(chip, f"Set {field_desc} to {p_val:,}")
                self.preset_buttons.append(chip)

        self._sync_state()

    def _clamp(self, val: int) -> int:
        return max(self.minimum, min(self.maximum, val))

    def _commit_entry(self, _event=None):
        try:
            raw = int(self.var.get().strip())
        except ValueError:
            raw = self._value
        self.set(raw)

    def _decrease(self):
        self._commit_entry()
        self.set(self._value - self.step)

    def _increase(self):
        self._commit_entry()
        self.set(self._value + self.step)

    def _sync_state(self):
        if not self._enabled:
            self.dec_btn.configure(state="disabled")
            self.inc_btn.configure(state="disabled")
            self.entry.configure(state="disabled")
            for btn in self.preset_buttons:
                btn.configure(state="disabled")
            return

        self.entry.configure(state="normal")
        self.dec_btn.configure(state="normal" if self._value > self.minimum else "disabled")
        self.inc_btn.configure(state="normal" if self._value < self.maximum else "disabled")
        for btn in self.preset_buttons:
            btn.configure(state="normal")

    def get(self) -> int:
        self._commit_entry()
        return self._value

    def set(self, val: int):
        self._value = self._clamp(val)
        self.var.set(str(self._value))
        self._sync_state()

    def set_maximum(self, maximum: int):
        self.maximum = max(self.minimum, maximum)
        self.entry_tip.set_text(
            f"Type {self.field_desc} ({self.minimum:,} to {self.maximum:,})"
        )
        self.set(self._value)

    def set_enabled(self, enabled: bool):
        self._enabled = enabled
        self._sync_state()


class StatCard(ctk.CTkFrame):
    """KPI metric card with uppercase label and bold colored value."""

    def __init__(self, master, title: str, initial_value: str = "--", accent: str = PRIMARY):
        super().__init__(
            master,
            fg_color=("#ffffff", "#111827"),
            corner_radius=10,
            border_width=1,
            border_color=("#e2e8f0", "#1f2937"),
        )
        ctk.CTkLabel(
            self,
            text=title.upper(),
            text_color=("#64748b", "#94a3b8"),
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", padx=14, pady=(10, 2))

        self.value_lbl = ctk.CTkLabel(
            self,
            text=initial_value,
            text_color=accent,
            font=("Segoe UI", 16, "bold"),
            anchor="w",
        )
        self.value_lbl.pack(fill="x", padx=14, pady=(0, 10))

    def set_value(self, text: str):
        self.value_lbl.configure(text=text)


class BenchmarkChartCanvas(ctk.CTkFrame):
    """Interactive grouped bar chart with Linear/Log10 scale support and hover tooltips."""

    def __init__(self, master):
        super().__init__(
            master,
            fg_color=("#ffffff", "#111827"),
            corner_radius=10,
            border_width=1,
            border_color=("#e2e8f0", "#1f2937"),
        )
        self.all_rows = []
        self.filter_key = "price"
        self.scale_mode = "Linear"
        self.theme_mode = "light"
        self.bar_hitboxes = []

        self.canvas = tk.Canvas(
            self,
            bg=PALETTE["light"]["bg_card"],
            height=310,
            highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True, padx=10, pady=10)
        self.canvas.bind("<Configure>", lambda _e: self.redraw())
        self.canvas.bind("<Motion>", self._on_hover)
        self.canvas.bind("<Leave>", lambda _e: self._clear_hover())

    def set_theme(self, mode: str):
        self.theme_mode = mode
        self.canvas.configure(bg=PALETTE[mode]["bg_card"])
        self.redraw()

    def set_data(self, rows, filter_key="price"):
        self.all_rows = rows
        self.filter_key = filter_key
        self.redraw()

    def set_filter_key(self, filter_key: str):
        self.filter_key = filter_key
        self.redraw()

    def set_scale_mode(self, mode: str):
        self.scale_mode = mode
        self.redraw()

    def _scale_val(self, val: float, max_val: float) -> float:
        if self.scale_mode == "Log10":
            # Shift by +1 so values < 1 ms remain positive and proportional
            return math.log10(val + 1.0) / math.log10(max_val + 1.0)
        return val / max_val

    def redraw(self):
        c = self.canvas
        c.delete("all")
        self.bar_hitboxes.clear()

        colors = PALETTE[self.theme_mode]
        c.configure(bg=colors["bg_card"])

        w = max(c.winfo_width(), 640)
        h = max(c.winfo_height(), 290)

        rows = [r for r in self.all_rows if r[1] == self.filter_key]
        if not rows:
            c.create_text(
                w // 2,
                h // 2,
                text="Click 'Run All Benchmarks' to render interactive performance comparison",
                fill=colors["text_muted"],
                font=("Segoe UI", 11),
            )
            return

        pad_left, pad_right, pad_top, pad_bottom = 76, 32, 48, 44
        plot_w = w - pad_left - pad_right
        plot_h = h - pad_top - pad_bottom
        max_val = max(max(r[2], r[3]) for r in rows) or 1.0

        label_name = "Price" if self.filter_key == "price" else "Expected Profit"
        c.create_text(
            pad_left,
            20,
            text=f"Execution Time — Sort by {label_name} ({self.scale_mode} Scale, ms)",
            anchor="w",
            fill=colors["text_primary"],
            font=("Segoe UI", 11, "bold"),
        )

        # Legend
        c.create_rectangle(w - 245, 13, w - 231, 27, fill=PRIMARY, outline="")
        c.create_text(w - 224, 20, text="Merge Sort", anchor="w", fill=colors["text_secondary"], font=("Segoe UI", 9, "bold"))

        c.create_rectangle(w - 135, 13, w - 121, 27, fill=AMBER, outline="")
        c.create_text(w - 114, 20, text="QuickSort", anchor="w", fill=colors["text_secondary"], font=("Segoe UI", 9, "bold"))

        # Gridlines
        for step in range(5):
            ratio = step / 4.0
            y = int(pad_top + plot_h * (1.0 - ratio))
            dash = (4, 4) if step > 0 else ()
            c.create_line(pad_left, y, w - pad_right, y, fill=colors["grid_line"], dash=dash)

            if self.scale_mode == "Log10":
                tick_val = ((max_val + 1.0) ** ratio) - 1.0
            else:
                tick_val = max_val * ratio

            c.create_text(
                pad_left - 10,
                y,
                text=f"{tick_val:.2f}",
                anchor="e",
                fill=colors["text_muted"],
                font=("Segoe UI", 8),
            )

        # Grouped Bars
        group_w = plot_w / len(rows)
        bar_w = min(46, int(group_w * 0.28))

        for idx, (n, _key, m_ms, q_ms, faster) in enumerate(rows):
            cx = int(pad_left + group_w * (idx + 0.5))
            base_y = pad_top + plot_h

            m_h = max(4, int(self._scale_val(m_ms, max_val) * plot_h))
            q_h = max(4, int(self._scale_val(q_ms, max_val) * plot_h))

            x1_m, y1_m, x2_m = cx - bar_w - 4, base_y - m_h, cx - 4
            x1_q, y1_q, x2_q = cx + 4, base_y - q_h, cx + bar_w + 4

            c.create_rectangle(x1_m, y1_m, x2_m, base_y, fill=PRIMARY, outline="")
            c.create_text(
                (x1_m + x2_m) / 2,
                y1_m - 9,
                text=f"{m_ms:.2f}",
                fill=colors["text_primary"],
                font=("Segoe UI", 8, "bold"),
            )

            c.create_rectangle(x1_q, y1_q, x2_q, base_y, fill=AMBER, outline="")
            c.create_text(
                (x1_q + x2_q) / 2,
                y1_q - 9,
                text=f"{q_ms:.2f}",
                fill=colors["text_primary"],
                font=("Segoe UI", 8, "bold"),
            )

            c.create_text(
                cx,
                base_y + 20,
                text=f"n = {n:,}",
                fill=colors["text_secondary"],
                font=("Segoe UI", 9, "bold"),
            )

            self.bar_hitboxes.append((x1_m - 6, pad_top, x2_q + 6, base_y, n, m_ms, q_ms, faster))

    def _clear_hover(self):
        self.canvas.delete("hover_tip")

    def _on_hover(self, event):
        self._clear_hover()
        for x1, y1, x2, y2, n, m_ms, q_ms, faster in self.bar_hitboxes:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                ratio = (m_ms / q_ms) if (faster == "QuickSort" and q_ms > 0) else (q_ms / m_ms if m_ms > 0 else 1.0)
                tip = f"n = {n:,}  |  Merge: {m_ms:.3f} ms  |  Quick: {q_ms:.3f} ms  ({faster} {ratio:.2f}x faster)"
                w = self.canvas.winfo_width()
                tx = min(max(event.x, 190), w - 190)
                ty = max(event.y - 24, 42)
                self.canvas.create_rectangle(
                    tx - 185, ty - 13, tx + 185, ty + 13,
                    fill="#0f172a", outline="#334155", tags="hover_tip"
                )
                self.canvas.create_text(
                    tx, ty, text=tip, fill="#f8fafc", font=("Segoe UI", 8, "bold"), tags="hover_tip"
                )
                break


class ResourceAllocationCTkApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.theme_mode = "light"
        self.title("Smart Resource Allocation & Optimization")
        self.geometry("1200x800")
        self.minsize(900, 600)
        self.configure(fg_color=("#f1f5f9", "#0b1120"))

        self.products = []
        self.last_sorted_rows = []
        self.last_knapsack_selected = []
        self.last_knapsack_dp = []
        self.last_benchmark_rows = []

        self.icons = {
            "folder": make_ctk_icon("folder", "#2563eb", 16),
            "refresh": make_ctk_icon("refresh", "#ffffff", 16),
            "reset": make_ctk_icon("refresh", "#2563eb", 16),
            "play": make_ctk_icon("play", "#ffffff", 15),
            "target": make_ctk_icon("target", "#ffffff", 16),
            "download": make_ctk_icon("download", "#2563eb", 15),
            "moon": make_ctk_icon("moon", "#ffffff", 15),
            "sun": make_ctk_icon("sun", "#ffffff", 15),
        }

        self._configure_treeview_style("light")
        self.build_header_banner()
        self.build_dataset_bar()
        self.build_tabs()
        self.load_initial_data()

    def _configure_treeview_style(self, mode: str):
        c = PALETTE[mode]
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Modern.Treeview",
            background=c["bg_card"],
            fieldbackground=c["bg_card"],
            foreground=c["text_primary"],
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.map(
            "Modern.Treeview",
            background=[("selected", c["sel_bg"])],
            foreground=[("selected", c["sel_fg"])],
        )
        style.configure(
            "Modern.Treeview.Heading",
            background=c["bg_subtle"],
            foreground=c["text_secondary"],
            relief="flat",
            padding=(8, 9),
            font=("Segoe UI", 10, "bold"),
        )
        style.map("Modern.Treeview.Heading", background=[("active", c["tab_hover"])])

    def _toggle_theme(self):
        self.theme_mode = "dark" if self.theme_mode == "light" else "light"
        ctk.set_appearance_mode(self.theme_mode)
        self._configure_treeview_style(self.theme_mode)

        c = PALETTE[self.theme_mode]
        for tree in (self.sort_table, self.knapsack_table):
            tree.tag_configure("odd", background=c["bg_subtle"])
            tree.tag_configure("even", background=c["bg_card"])

        self.dp_table.tag_configure("optimal_row", background=c["opt_bg"], foreground=c["opt_fg"])
        self.dp_table.tag_configure("improved_row", background=c["imp_bg"], foreground=c["imp_fg"])
        self.dp_table.tag_configure("normal_row", background=c["bg_card"])

        self.chart_widget.set_theme(self.theme_mode)

        if self.theme_mode == "dark":
            self.theme_btn.configure(text="Light Mode", image=self.icons["sun"])
        else:
            self.theme_btn.configure(text="Dark Mode", image=self.icons["moon"])

    def _bind_smooth_scroll(self, scroll_frame: ctk.CTkScrollableFrame):
        """Enables reliable mouse-wheel scrolling across the scrollable container."""
        canvas = scroll_frame._parent_canvas

        def _on_mousewheel(event):
            if canvas.winfo_exists():
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        scroll_frame.bind("<Enter>", lambda _e: canvas.bind_all("<MouseWheel>", _on_mousewheel), add="+")
        scroll_frame.bind("<Leave>", lambda _e: canvas.unbind_all("<MouseWheel>"), add="+")

    # ---------------- Header & Dataset Bar ----------------
    def build_header_banner(self):
        banner = ctk.CTkFrame(self, fg_color=HEADER_BG, corner_radius=10)
        banner.pack(fill="x", padx=16, pady=(14, 10))

        left = ctk.CTkFrame(banner, fg_color="transparent")
        left.pack(side="left", padx=18, pady=12)

        ctk.CTkLabel(
            left,
            text="Smart Resource Allocation & Optimization",
            text_color="#ffffff",
            font=("Segoe UI", 18, "bold"),
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            left,
            text="Algorithm Design & Analysis  •  Divide & Conquer, Order Statistics & 0/1 Dynamic Programming",
            text_color="#dbeafe",
            font=("Segoe UI", 11),
            anchor="w",
        ).pack(anchor="w")

        right = ctk.CTkFrame(banner, fg_color="transparent")
        right.pack(side="right", padx=18)

        self.theme_btn = ctk.CTkButton(
            right,
            text="Dark Mode",
            image=self.icons["moon"],
            compound="left",
            height=32,
            corner_radius=8,
            fg_color="#1d4ed8",
            hover_color="#2563eb",
            border_width=1,
            border_color="#60a5fa",
            font=("Segoe UI", 10, "bold"),
            command=self._toggle_theme,
        )
        self.theme_btn.pack(side="right", padx=(10, 0))
        HoverTooltip(self.theme_btn, "Switch between Light and Dark theme")

        self.dataset_pill = ctk.CTkLabel(
            right,
            text="No dataset loaded",
            fg_color="#eff6ff",
            text_color=PRIMARY_HOVER,
            corner_radius=14,
            padx=14,
            pady=6,
            font=("Segoe UI", 11, "bold"),
        )
        self.dataset_pill.pack(side="right")

    def build_dataset_bar(self):
        bar = ctk.CTkFrame(
            self,
            fg_color=("#ffffff", "#111827"),
            corner_radius=10,
            border_width=1,
            border_color=("#e2e8f0", "#1f2937"),
        )
        bar.pack(fill="x", padx=16, pady=(0, 10))

        ctk.CTkLabel(
            bar,
            text="Dataset:",
            text_color=("#475569", "#cbd5e1"),
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left", padx=(14, 8), pady=10)

        load_btn = ctk.CTkButton(
            bar,
            text="Import CSV",
            image=self.icons["folder"],
            compound="left",
            height=34,
            corner_radius=7,
            fg_color=("#ffffff", "#1e293b"),
            hover_color=("#f8fafc", "#334155"),
            border_width=1,
            border_color=("#cbd5e1", "#475569"),
            text_color=("#0f172a", "#f8fafc"),
            font=("Segoe UI", 11, "bold"),
            command=self.on_load_csv,
        )
        load_btn.pack(side="left", padx=(0, 10), pady=10)
        HoverTooltip(load_btn, "Load product inventory from a CSV file")

        sep = ctk.CTkFrame(bar, width=1, height=24, fg_color=("#e2e8f0", "#334155"))
        sep.pack(side="left", padx=4)

        ctk.CTkLabel(
            bar,
            text="Sample Size:",
            text_color=("#475569", "#cbd5e1"),
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left", padx=(10, 8))

        self.sample_spin = StepperInput(
            bar,
            minimum=1,
            maximum=100000,
            value=20,
            step=5,
            unit="items",
            field_desc="sample product count",
            entry_width=78,
            presets=[20, 100, 1000, 10000],
        )
        self.sample_spin.pack(side="left", padx=(0, 10))

        gen_btn = ctk.CTkButton(
            bar,
            text="Generate",
            image=self.icons["refresh"],
            compound="left",
            height=34,
            corner_radius=7,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            font=("Segoe UI", 11, "bold"),
            command=self.on_generate_sample,
        )
        gen_btn.pack(side="left", pady=10)
        HoverTooltip(gen_btn, "Generate synthetic product inventory")

    # ---------------- Tabs (All Auto-Scrollable) ----------------
    def build_tabs(self):
        self.tabview = ctk.CTkTabview(
            self,
            fg_color=("#ffffff", "#111827"),
            corner_radius=10,
            border_width=1,
            border_color=("#e2e8f0", "#1f2937"),
            segmented_button_fg_color=("#e2e8f0", "#1e293b"),
            segmented_button_selected_color=PRIMARY,
            segmented_button_selected_hover_color=PRIMARY_HOVER,
            segmented_button_unselected_color=("#e2e8f0", "#1e293b"),
            segmented_button_unselected_hover_color=("#cbd5e1", "#334155"),
            text_color="#ffffff",
        )
        self.tabview.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.tabview._segmented_button.configure(font=("Segoe UI", 11, "bold"), height=36)

        t1 = self.tabview.add("1. Sorting (Task 1)")
        t2 = self.tabview.add("2. Selection (Task 2)")
        t3 = self.tabview.add("3. 0/1 Knapsack (Task 4)")
        t4 = self.tabview.add("4. Benchmarks (Tasks 1 & 3)")

        s1 = ctk.CTkScrollableFrame(t1, fg_color="transparent")
        s2 = ctk.CTkScrollableFrame(t2, fg_color="transparent")
        s3 = ctk.CTkScrollableFrame(t3, fg_color="transparent")
        s4 = ctk.CTkScrollableFrame(t4, fg_color="transparent")

        for sf in (s1, s2, s3, s4):
            self._bind_smooth_scroll(sf)

        self.build_sorting_tab(s1)
        self.build_selection_tab(s2)
        self.build_knapsack_tab(s3)
        self.build_benchmark_tab(s4)

    def create_product_table(self, parent, height_rows: int = 10):
        wrapper = ctk.CTkFrame(
            parent,
            fg_color=("#ffffff", "#111827"),
            corner_radius=8,
            border_width=1,
            border_color=("#e2e8f0", "#1f2937"),
        )
        cols = ("id", "price", "weight", "priority", "profit")
        tree = ttk.Treeview(
            wrapper,
            columns=cols,
            show="headings",
            height=height_rows,
            style="Modern.Treeview",
        )
        headers = {
            "id": "Product ID",
            "price": "Price ($)",
            "weight": "Weight",
            "priority": "Priority",
            "profit": "Expected Profit ($)",
        }
        for col in cols:
            tree.heading(col, text=headers[col])
            tree.column(col, width=150, anchor="center")

        c = PALETTE[self.theme_mode]
        tree.tag_configure("odd", background=c["bg_subtle"])
        tree.tag_configure("even", background=c["bg_card"])

        y_scroll = ctk.CTkScrollbar(wrapper, orientation="vertical", command=tree.yview)
        tree.configure(yscrollcommand=y_scroll.set)

        tree.pack(side="left", fill="both", expand=True, padx=(2, 0), pady=2)
        y_scroll.pack(side="right", fill="y", padx=2, pady=2)
        return wrapper, tree

    def fill_product_table(self, tree, rows):
        for item in tree.get_children():
            tree.delete(item)
        for idx, p in enumerate(rows):
            tag = "odd" if idx % 2 == 1 else "even"
            tree.insert(
                "",
                "end",
                values=(
                    f"#{p[0]}",
                    f"${p[1]:,.2f}",
                    f"{p[2]} kg",
                    f"P{p[3]}",
                    f"${p[4]:,.2f}",
                ),
                tags=(tag,),
            )

    def _export_csv_rows(self, default_name: str, headers: list, rows: list):
        if not rows:
            messagebox.showinfo("Nothing to Export", "Run the algorithm first so there are results to save.")
            return
        path = filedialog.asksaveasfilename(
            initialdir=BASE_DIR,
            initialfile=default_name,
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
        )
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)
        messagebox.showinfo("Export Complete", f"Saved {len(rows)} rows to:\n{os.path.basename(path)}")

    # ---------------- Tab 1: Sorting ----------------
    def build_sorting_tab(self, scroll_parent):
        scroll_parent.pack(fill="both", expand=True)

        kpi_row = ctk.CTkFrame(scroll_parent, fg_color="transparent")
        kpi_row.pack(fill="x", pady=(4, 12))
        kpi_row.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="kpi1")

        self.sort_kpi_algo = StatCard(kpi_row, "Active Algorithm", "Merge Sort", PRIMARY)
        self.sort_kpi_key = StatCard(kpi_row, "Sort Attribute", "Price ($)", ("#0f172a", "#f8fafc"))
        self.sort_kpi_time = StatCard(kpi_row, "Execution Time", "-- ms", SUCCESS)
        self.sort_kpi_count = StatCard(kpi_row, "Records Sorted", "0", PURPLE)

        self.sort_kpi_algo.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.sort_kpi_key.grid(row=0, column=1, sticky="ew", padx=6)
        self.sort_kpi_time.grid(row=0, column=2, sticky="ew", padx=6)
        self.sort_kpi_count.grid(row=0, column=3, sticky="ew", padx=(6, 0))

        ctrl = ctk.CTkFrame(
            scroll_parent,
            fg_color=("#ffffff", "#111827"),
            corner_radius=10,
            border_width=1,
            border_color=("#e2e8f0", "#1f2937"),
        )
        ctrl.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            ctrl, text="Algorithm:", text_color=("#475569", "#cbd5e1"), font=("Segoe UI", 11, "bold")
        ).pack(side="left", padx=(14, 8), pady=10)

        self.sort_algo_combo = ctk.CTkComboBox(
            ctrl,
            values=["Merge Sort", "Randomized QuickSort"],
            width=195,
            height=34,
            state="readonly",
            font=("Segoe UI", 11),
        )
        self.sort_algo_combo.set("Merge Sort")
        self.sort_algo_combo.pack(side="left", padx=(0, 14))

        ctk.CTkLabel(
            ctrl, text="Sort By:", text_color=("#475569", "#cbd5e1"), font=("Segoe UI", 11, "bold")
        ).pack(side="left", padx=(0, 8))

        self.sort_key_combo = ctk.CTkComboBox(
            ctrl,
            values=["price", "profit"],
            width=120,
            height=34,
            state="readonly",
            font=("Segoe UI", 11),
        )
        self.sort_key_combo.set("price")
        self.sort_key_combo.pack(side="left", padx=(0, 14))

        sort_btn = ctk.CTkButton(
            ctrl,
            text="Sort Inventory",
            image=self.icons["play"],
            compound="left",
            height=34,
            corner_radius=7,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            font=("Segoe UI", 11, "bold"),
            command=self.on_sort,
        )
        sort_btn.pack(side="left", padx=(0, 8), pady=10)

        reset_btn = ctk.CTkButton(
            ctrl,
            text="Reset",
            image=self.icons["reset"],
            compound="left",
            height=34,
            corner_radius=7,
            fg_color=("#ffffff", "#1e293b"),
            hover_color=("#f8fafc", "#334155"),
            border_width=1,
            border_color=("#cbd5e1", "#475569"),
            text_color=("#0f172a", "#f8fafc"),
            font=("Segoe UI", 11, "bold"),
            command=self._reset_sort_order,
        )
        reset_btn.pack(side="left", padx=(0, 8), pady=10)

        export_btn = ctk.CTkButton(
            ctrl,
            text="Export CSV",
            image=self.icons["download"],
            compound="left",
            height=34,
            corner_radius=7,
            fg_color=("#ffffff", "#1e293b"),
            hover_color=("#f8fafc", "#334155"),
            border_width=1,
            border_color=("#cbd5e1", "#475569"),
            text_color=("#0f172a", "#f8fafc"),
            font=("Segoe UI", 11, "bold"),
            command=lambda: self._export_csv_rows(
                "sorted_products.csv",
                ["id", "price", "weight", "priority", "expectedProfit"],
                self.last_sorted_rows or self.products,
            ),
        )
        export_btn.pack(side="right", padx=14, pady=10)

        table_wrap, self.sort_table = self.create_product_table(scroll_parent, height_rows=12)
        table_wrap.pack(fill="both", expand=True)

    def _reset_sort_order(self):
        self.last_sorted_rows = list(self.products)
        self.fill_product_table(self.sort_table, self.products)
        self.sort_kpi_time.set_value("-- ms")

    # ---------------- Tab 2: Selection ----------------
    def build_selection_tab(self, scroll_parent):
        scroll_parent.pack(fill="both", expand=True)

        kpi_row = ctk.CTkFrame(scroll_parent, fg_color="transparent")
        kpi_row.pack(fill="x", pady=(4, 12))
        kpi_row.grid_columnconfigure((0, 1, 2), weight=1, uniform="kpi2")

        self.sel_kpi_mode = StatCard(kpi_row, "Selection Mode", "k-th Cheapest", PRIMARY)
        self.sel_kpi_pivot = StatCard(kpi_row, "Pivot Strategy", "Randomized QuickSelect", ("#0f172a", "#f8fafc"))
        self.sel_kpi_bound = StatCard(kpi_row, "Time Complexity", "O(n) Expected", SUCCESS)

        self.sel_kpi_mode.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.sel_kpi_pivot.grid(row=0, column=1, sticky="ew", padx=6)
        self.sel_kpi_bound.grid(row=0, column=2, sticky="ew", padx=(6, 0))

        form = ctk.CTkFrame(
            scroll_parent,
            fg_color=("#ffffff", "#111827"),
            corner_radius=10,
            border_width=1,
            border_color=("#e2e8f0", "#1f2937"),
        )
        form.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            form,
            text="Order Statistic Query (Without Sorting Full Inventory)",
            text_color=("#0f172a", "#f8fafc"),
            font=("Segoe UI", 13, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=18, pady=(14, 12))

        ctk.CTkLabel(
            form, text="Target Query:", text_color=("#475569", "#cbd5e1"), font=("Segoe UI", 11, "bold")
        ).grid(row=1, column=0, sticky="w", padx=(18, 16), pady=8)

        self.select_query_combo = ctk.CTkComboBox(
            form,
            values=[
                "k-th Cheapest Product",
                "k-th Most Profitable Product",
                "Median Product Price",
            ],
            width=285,
            height=34,
            state="readonly",
            font=("Segoe UI", 11),
            command=self.on_query_type_changed,
        )
        self.select_query_combo.set("k-th Cheapest Product")
        self.select_query_combo.grid(row=1, column=1, sticky="w", pady=8)

        ctk.CTkLabel(
            form, text="Pivot Selection:", text_color=("#475569", "#cbd5e1"), font=("Segoe UI", 11, "bold")
        ).grid(row=2, column=0, sticky="w", padx=(18, 16), pady=8)

        self.select_method_combo = ctk.CTkComboBox(
            form,
            values=[
                "Randomized QuickSelect",
                "Median of Medians (Deterministic)",
            ],
            width=285,
            height=34,
            state="readonly",
            font=("Segoe UI", 11),
        )
        self.select_method_combo.set("Randomized QuickSelect")
        self.select_method_combo.grid(row=2, column=1, sticky="w", pady=8)

        ctk.CTkLabel(
            form, text="Target Rank (k):", text_color=("#475569", "#cbd5e1"), font=("Segoe UI", 11, "bold")
        ).grid(row=3, column=0, sticky="w", padx=(18, 16), pady=8)

        self.k_spin = StepperInput(
            form,
            minimum=1,
            maximum=100000,
            value=1,
            step=1,
            field_desc="target rank k",
            entry_width=90,
        )
        self.k_spin.grid(row=3, column=1, sticky="w", pady=8)

        run_btn = ctk.CTkButton(
            form,
            text="Find Target Product",
            image=self.icons["target"],
            compound="left",
            height=36,
            corner_radius=7,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            font=("Segoe UI", 11, "bold"),
            command=self.on_run_selection,
        )
        run_btn.grid(row=4, column=1, sticky="w", pady=(10, 16))

        # Structured Result Card Grid
        res_box = ctk.CTkFrame(
            scroll_parent,
            fg_color=("#f8fafc", "#1e293b"),
            corner_radius=10,
            border_width=1,
            border_color=("#cbd5e1", "#334155"),
        )
        res_box.pack(fill="both", expand=True)

        header_row = ctk.CTkFrame(res_box, fg_color="transparent")
        header_row.pack(fill="x", padx=18, pady=(14, 8))

        self.sel_res_title = ctk.CTkLabel(
            header_row,
            text="Selection Output — Run a query above to inspect the target product",
            text_color=("#0f172a", "#f8fafc"),
            font=("Segoe UI", 13, "bold"),
        )
        self.sel_res_title.pack(side="left")

        cards_grid = ctk.CTkFrame(res_box, fg_color="transparent")
        cards_grid.pack(fill="x", padx=18, pady=(4, 18))
        cards_grid.grid_columnconfigure((0, 1, 2, 3, 4), weight=1, uniform="sel_cards")

        self.sel_card_id = StatCard(cards_grid, "Product ID", "--", PRIMARY)
        self.sel_card_price = StatCard(cards_grid, "Price", "--", ("#0f172a", "#f8fafc"))
        self.sel_card_weight = StatCard(cards_grid, "Weight", "--", ("#0f172a", "#f8fafc"))
        self.sel_card_prio = StatCard(cards_grid, "Priority", "--", PURPLE)
        self.sel_card_profit = StatCard(cards_grid, "Expected Profit", "--", SUCCESS)

        self.sel_card_id.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.sel_card_price.grid(row=0, column=1, sticky="ew", padx=6)
        self.sel_card_weight.grid(row=0, column=2, sticky="ew", padx=6)
        self.sel_card_prio.grid(row=0, column=3, sticky="ew", padx=6)
        self.sel_card_profit.grid(row=0, column=4, sticky="ew", padx=(6, 0))

    # ---------------- Tab 3: 0/1 Knapsack ----------------
    def build_knapsack_tab(self, scroll_parent):
        scroll_parent.pack(fill="both", expand=True)

        kpi_row = ctk.CTkFrame(scroll_parent, fg_color="transparent")
        kpi_row.pack(fill="x", pady=(4, 12))
        kpi_row.grid_columnconfigure((0, 1, 2), weight=1, uniform="kpi3")

        self.ks_kpi_profit = StatCard(kpi_row, "Maximum Expected Profit", "$0.00", SUCCESS)
        self.ks_kpi_weight = StatCard(kpi_row, "Capacity Used", "0 / 50 kg", PRIMARY)
        self.ks_kpi_items = StatCard(kpi_row, "Products Selected", "0 items", PURPLE)

        self.ks_kpi_profit.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.ks_kpi_weight.grid(row=0, column=1, sticky="ew", padx=6)
        self.ks_kpi_items.grid(row=0, column=2, sticky="ew", padx=(6, 0))

        ctrl = ctk.CTkFrame(
            scroll_parent,
            fg_color=("#ffffff", "#111827"),
            corner_radius=10,
            border_width=1,
            border_color=("#e2e8f0", "#1f2937"),
        )
        ctrl.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            ctrl,
            text="Capacity (W):",
            text_color=("#475569", "#cbd5e1"),
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left", padx=(14, 8), pady=10)

        self.capacity_spin = StepperInput(
            ctrl,
            minimum=0,
            maximum=5000,
            value=50,
            step=5,
            unit="kg",
            field_desc="carrying capacity W",
            entry_width=75,
            presets=[25, 50, 100, 250],
        )
        self.capacity_spin.pack(side="left", padx=(0, 12))

        solve_btn = ctk.CTkButton(
            ctrl,
            text="Solve Knapsack",
            image=self.icons["play"],
            compound="left",
            height=34,
            corner_radius=7,
            fg_color=SUCCESS,
            hover_color=SUCCESS_HOVER,
            font=("Segoe UI", 11, "bold"),
            command=self.on_solve_knapsack,
        )
        solve_btn.pack(side="left", padx=(0, 14), pady=10)

        ctk.CTkLabel(
            ctrl, text="Fill:", text_color=("#475569", "#cbd5e1"), font=("Segoe UI", 11, "bold")
        ).pack(side="left", padx=(0, 6))

        self.capacity_bar = ctk.CTkProgressBar(
            ctrl,
            width=120,
            height=10,
            corner_radius=5,
            fg_color=("#e2e8f0", "#334155"),
            progress_color=SUCCESS,
        )
        self.capacity_bar.set(0)
        self.capacity_bar.pack(side="left")

        export_ks_btn = ctk.CTkButton(
            ctrl,
            text="Export Selected",
            image=self.icons["download"],
            compound="left",
            height=34,
            corner_radius=7,
            fg_color=("#ffffff", "#1e293b"),
            hover_color=("#f8fafc", "#334155"),
            border_width=1,
            border_color=("#cbd5e1", "#475569"),
            text_color=("#0f172a", "#f8fafc"),
            font=("Segoe UI", 11, "bold"),
            command=lambda: self._export_csv_rows(
                "knapsack_selected.csv",
                ["id", "price", "weight", "priority", "expectedProfit"],
                self.last_knapsack_selected,
            ),
        )
        export_ks_btn.pack(side="right", padx=14, pady=10)

        ctk.CTkLabel(
            scroll_parent,
            text="Optimal Selected Products",
            text_color=("#0f172a", "#f8fafc"),
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w", pady=(2, 6))

        sel_wrap, self.knapsack_table = self.create_product_table(scroll_parent, height_rows=6)
        sel_wrap.pack(fill="x", pady=(0, 14))

        dp_header = ctk.CTkFrame(scroll_parent, fg_color="transparent")
        dp_header.pack(fill="x", pady=(0, 6))

        ctk.CTkLabel(
            dp_header,
            text="Dynamic Programming Table DP[i][w]  (Click any row to inspect recurrence state)",
            text_color=("#0f172a", "#f8fafc"),
            font=("Segoe UI", 13, "bold"),
        ).pack(side="left")

        self.dp_formula_pill = ctk.CTkLabel(
            dp_header,
            text="Recurrence: DP[i][w] = max(DP[i-1][w], p_i + DP[i-1][w - w_i])",
            fg_color=("#eff6ff", "#1e293b"),
            text_color=("#1d4ed8", "#93c5fd"),
            corner_radius=8,
            padx=12,
            pady=4,
            font=("Consolas", 10, "bold"),
        )
        self.dp_formula_pill.pack(side="right")

        dp_wrap = ctk.CTkFrame(
            scroll_parent,
            fg_color=("#ffffff", "#111827"),
            corner_radius=8,
            border_width=1,
            border_color=("#e2e8f0", "#1f2937"),
        )
        dp_wrap.pack(fill="both", expand=True)

        self.dp_table = ttk.Treeview(
            dp_wrap, show="headings", height=11, style="Modern.Treeview"
        )
        c = PALETTE[self.theme_mode]
        self.dp_table.tag_configure("optimal_row", background=c["opt_bg"], foreground=c["opt_fg"])
        self.dp_table.tag_configure("improved_row", background=c["imp_bg"], foreground=c["imp_fg"])
        self.dp_table.tag_configure("normal_row", background=c["bg_card"])
        self.dp_table.bind("<<TreeviewSelect>>", self._on_dp_row_selected)

        dp_y = ctk.CTkScrollbar(dp_wrap, orientation="vertical", command=self.dp_table.yview)
        dp_x = ctk.CTkScrollbar(dp_wrap, orientation="horizontal", command=self.dp_table.xview)
        self.dp_table.configure(yscrollcommand=dp_y.set, xscrollcommand=dp_x.set)

        self.dp_table.grid(row=0, column=0, sticky="nsew", padx=(2, 0), pady=(2, 0))
        dp_y.grid(row=0, column=1, sticky="ns", padx=2, pady=(2, 0))
        dp_x.grid(row=1, column=0, sticky="ew", padx=(2, 0), pady=2)
        dp_wrap.grid_rowconfigure(0, weight=1)
        dp_wrap.grid_columnconfigure(0, weight=1)

    def _on_dp_row_selected(self, _event=None):
        sel = self.dp_table.selection()
        if not sel or not self.last_knapsack_dp:
            return
        values = self.dp_table.item(sel[0], "values")
        if not values:
            return
        try:
            row_idx = int(str(values[0]).replace("Item ", "").strip())
        except ValueError:
            return

        w_max = len(self.last_knapsack_dp[0]) - 1
        if row_idx == 0:
            self.dp_formula_pill.configure(
                text=f"Base Case i = 0 (No items considered): DP[0][0..{w_max}] = 0.0"
            )
        elif 1 <= row_idx <= len(self.products):
            p = self.products[row_idx - 1]
            wi, pi = p[2], p[4]
            prev_val = self.last_knapsack_dp[row_idx - 1][w_max]
            curr_val = self.last_knapsack_dp[row_idx][w_max]
            if wi <= w_max:
                inc_val = pi + self.last_knapsack_dp[row_idx - 1][w_max - wi]
                self.dp_formula_pill.configure(
                    text=f"Item {row_idx} (#{p[0]}: w={wi}, p=${pi:.1f}) → DP[{row_idx}][{w_max}] = max({prev_val:.1f}, {pi:.1f}+{self.last_knapsack_dp[row_idx - 1][w_max - wi]:.1f}={inc_val:.1f}) = {curr_val:.1f}"
                )
            else:
                self.dp_formula_pill.configure(
                    text=f"Item {row_idx} (#{p[0]}: w={wi} > W={w_max}) → Excluded: DP[{row_idx}][{w_max}] = DP[{row_idx - 1}][{w_max}] = {curr_val:.1f}"
                )

    # ---------------- Tab 4: Benchmarks ----------------
    def build_benchmark_tab(self, scroll_parent):
        scroll_parent.pack(fill="both", expand=True)

        ctrl = ctk.CTkFrame(
            scroll_parent,
            fg_color=("#ffffff", "#111827"),
            corner_radius=10,
            border_width=1,
            border_color=("#e2e8f0", "#1f2937"),
        )
        ctrl.pack(fill="x", pady=(4, 12))

        self.bench_btn = ctk.CTkButton(
            ctrl,
            text="Run All Benchmarks (1,000 to 1,000,000)",
            image=self.icons["play"],
            compound="left",
            height=34,
            corner_radius=7,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            font=("Segoe UI", 11, "bold"),
            command=self.on_run_benchmark,
        )
        self.bench_btn.pack(side="left", padx=(14, 10), pady=10)

        self.bench_progress = ctk.CTkProgressBar(
            ctrl,
            width=140,
            height=10,
            mode="indeterminate",
            fg_color=("#e2e8f0", "#334155"),
            progress_color=PRIMARY,
        )

        export_bench_btn = ctk.CTkButton(
            ctrl,
            text="Export CSV",
            image=self.icons["download"],
            compound="left",
            height=34,
            corner_radius=7,
            fg_color=("#ffffff", "#1e293b"),
            hover_color=("#f8fafc", "#334155"),
            border_width=1,
            border_color=("#cbd5e1", "#475569"),
            text_color=("#0f172a", "#f8fafc"),
            font=("Segoe UI", 11, "bold"),
            command=lambda: self._export_csv_rows(
                "benchmark_results.csv",
                ["n", "key", "merge_sort_ms", "randomized_quicksort_ms", "faster"],
                self.last_benchmark_rows,
            ),
        )
        export_bench_btn.pack(side="right", padx=14, pady=10)

        self.scale_seg = ctk.CTkSegmentedButton(
            ctrl,
            values=["Linear", "Log10"],
            height=32,
            font=("Segoe UI", 10, "bold"),
            command=self.chart_widget_scale_changed,
        )
        self.scale_seg.set("Linear")
        self.scale_seg.pack(side="right", padx=(0, 10))

        self.chart_key_combo = ctk.CTkComboBox(
            ctrl,
            values=["price", "profit"],
            width=105,
            height=34,
            state="readonly",
            font=("Segoe UI", 11),
            command=self.on_chart_key_changed,
        )
        self.chart_key_combo.set("price")
        self.chart_key_combo.pack(side="right", padx=(0, 10))

        ctk.CTkLabel(
            ctrl, text="Chart View:", text_color=("#475569", "#cbd5e1"), font=("Segoe UI", 11, "bold")
        ).pack(side="right", padx=(0, 6))

        table_wrap = ctk.CTkFrame(
            scroll_parent,
            fg_color=("#ffffff", "#111827"),
            corner_radius=8,
            border_width=1,
            border_color=("#e2e8f0", "#1f2937"),
        )
        table_wrap.pack(fill="x", pady=(0, 14))

        cols = ("n", "key", "merge", "quick", "faster")
        self.bench_table = ttk.Treeview(
            table_wrap,
            columns=cols,
            show="headings",
            height=9,
            style="Modern.Treeview",
        )
        headers = {
            "n": "Input Size (n)",
            "key": "Sort Key",
            "merge": "Merge Sort (ms)",
            "quick": "Randomized QuickSort (ms)",
            "faster": "Faster Algorithm",
        }
        for col in cols:
            self.bench_table.heading(col, text=headers[col])
            self.bench_table.column(col, width=170, anchor="center")

        self.bench_table.tag_configure("quick_win", foreground=SUCCESS)
        self.bench_table.tag_configure("merge_win", foreground=PRIMARY)

        b_scroll = ctk.CTkScrollbar(table_wrap, orientation="vertical", command=self.bench_table.yview)
        self.bench_table.configure(yscrollcommand=b_scroll.set)
        self.bench_table.pack(side="left", fill="both", expand=True, padx=(2, 0), pady=2)
        b_scroll.pack(side="right", fill="y", padx=2, pady=2)

        self.chart_widget = BenchmarkChartCanvas(scroll_parent)
        self.chart_widget.pack(fill="both", expand=True)

    # ---------------- Data & Event Handlers ----------------
    def save_active_csv(self):
        os.makedirs(os.path.dirname(ACTIVE_CSV), exist_ok=True)
        with open(ACTIVE_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "price", "weight", "priority", "expectedProfit"])
            writer.writerows(self.products)

    def load_initial_data(self):
        default_csv = os.path.join(BASE_DIR, "data", "products.csv")
        if os.path.exists(default_csv):
            self.load_csv_file(default_csv)
        else:
            self.on_generate_sample()

    def load_csv_file(self, path):
        try:
            loaded = []
            with open(path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                next(reader, None)
                for row in reader:
                    if len(row) >= 5:
                        loaded.append([
                            int(row[0]),
                            float(row[1]),
                            int(row[2]),
                            int(row[3]),
                            float(row[4]),
                        ])
            self.products = loaded
            self.last_sorted_rows = list(loaded)
            self.save_active_csv()
            self.fill_product_table(self.sort_table, self.products)
            self.k_spin.set_maximum(max(1, len(self.products)))
            self.sort_kpi_count.set_value(f"{len(self.products):,}")
            self.dataset_pill.configure(text=f"{len(self.products):,} Products  •  {os.path.basename(path)}")
        except Exception as exc:
            messagebox.showerror("CSV Error", str(exc))

    def on_load_csv(self):
        path = filedialog.askopenfilename(
            initialdir=os.path.join(BASE_DIR, "data"),
            title="Select Products CSV",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )
        if path:
            self.load_csv_file(path)

    def on_generate_sample(self):
        try:
            n = self.sample_spin.get()
            lines = run_cpp_command(["generate", n, 42])
            generated = []
            for line in lines:
                parts = line.split(",")
                generated.append([
                    int(parts[0]),
                    float(parts[1]),
                    int(parts[2]),
                    int(parts[3]),
                    float(parts[4]),
                ])
            self.products = generated
            self.last_sorted_rows = list(generated)
            self.save_active_csv()
            self.fill_product_table(self.sort_table, self.products)
            self.k_spin.set_maximum(max(1, len(self.products)))
            self.sort_kpi_count.set_value(f"{len(self.products):,}")
            self.dataset_pill.configure(text=f"{len(self.products):,} Products  •  Generated Sample")
        except Exception as exc:
            messagebox.showerror("Generation Error", str(exc))

    def on_sort(self):
        if not self.products:
            messagebox.showwarning("No Data", "Please import a CSV or generate sample products first.")
            return
        try:
            self.save_active_csv()
            algo_label = self.sort_algo_combo.get()
            algo = "merge" if algo_label == "Merge Sort" else "quick"
            key = self.sort_key_combo.get()

            lines = run_cpp_command(["sort", ACTIVE_CSV, algo, key])
            sorted_rows = []
            for line in lines:
                parts = line.split(",")
                if parts[0] == "TIME_MS":
                    self.sort_kpi_time.set_value(f"{float(parts[1]):.4f} ms")
                else:
                    sorted_rows.append([
                        int(parts[0]),
                        float(parts[1]),
                        int(parts[2]),
                        int(parts[3]),
                        float(parts[4]),
                    ])

            self.last_sorted_rows = sorted_rows
            self.sort_kpi_algo.set_value(algo_label)
            self.sort_kpi_key.set_value("Price ($)" if key == "price" else "Expected Profit ($)")
            self.sort_kpi_count.set_value(f"{len(sorted_rows):,}")
            self.fill_product_table(self.sort_table, sorted_rows)
        except Exception as exc:
            messagebox.showerror("Sorting Error", str(exc))

    def on_query_type_changed(self, text):
        self.k_spin.set_enabled(text != "Median Product Price")
        self.sel_kpi_mode.set_value(text.replace(" Product", ""))

    def on_run_selection(self):
        if not self.products:
            messagebox.showwarning("No Data", "Please import a CSV or generate sample products first.")
            return
        try:
            self.save_active_csv()
            query = self.select_query_combo.get()
            method_label = self.select_method_combo.get()
            method = "mom" if "Median of Medians" in method_label else "random"

            self.sel_kpi_mode.set_value(query.replace(" Product", ""))
            self.sel_kpi_pivot.set_value("Median of Medians" if method == "mom" else "Randomized QuickSelect")
            self.sel_kpi_bound.set_value("O(n) Worst-Case" if method == "mom" else "O(n) Expected")

            t0 = time.perf_counter()
            if query == "Median Product Price":
                lines = run_cpp_command(["select", ACTIVE_CSV, method, "median", 1])
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                median_val = float(lines[0].split(",")[1])

                self.sel_res_title.configure(
                    text=f"Median Product Price ({method_label})  •  Completed in {elapsed_ms:.2f} ms"
                )
                self.sel_card_id.set_value("N/A (Median)")
                self.sel_card_price.set_value(f"${median_val:,.2f}")
                self.sel_card_weight.set_value("--")
                self.sel_card_prio.set_value("--")
                self.sel_card_profit.set_value("--")
            else:
                k = self.k_spin.get()
                mode = "cheapest" if query == "k-th Cheapest Product" else "profitable"
                lines = run_cpp_command(["select", ACTIVE_CSV, method, mode, k])
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                parts = lines[0].split(",")

                self.sel_res_title.configure(
                    text=f"{query} (k = {k}) via {method_label}  •  Completed in {elapsed_ms:.2f} ms"
                )
                self.sel_card_id.set_value(f"#{parts[1]}")
                self.sel_card_price.set_value(f"${float(parts[2]):,.2f}")
                self.sel_card_weight.set_value(f"{parts[3]} kg")
                self.sel_card_prio.set_value(f"P{parts[4]}")
                self.sel_card_profit.set_value(f"${float(parts[5]):,.2f}")
        except Exception as exc:
            messagebox.showerror("Selection Error", str(exc))

    def on_solve_knapsack(self):
        if not self.products:
            messagebox.showwarning("No Data", "Please import a CSV or generate sample products first.")
            return
        try:
            self.save_active_csv()
            capacity = self.capacity_spin.get()
            lines = run_cpp_command(["knapsack", ACTIVE_CSV, capacity])

            selected_rows = []
            dp_rows = []
            max_profit = 0.0
            total_weight = 0

            for line in lines:
                parts = line.split(",")
                if parts[0] == "SUMMARY":
                    max_profit = float(parts[1])
                    total_weight = int(parts[2])
                elif parts[0] == "SELECTED":
                    selected_rows.append([
                        int(parts[1]),
                        float(parts[2]),
                        int(parts[3]),
                        int(parts[4]),
                        float(parts[5]),
                    ])
                elif parts[0] == "DP_ROW":
                    dp_rows.append([float(v) for v in parts[1:]])

            self.last_knapsack_selected = selected_rows
            self.last_knapsack_dp = dp_rows

            self.ks_kpi_profit.set_value(f"${max_profit:,.2f}")
            self.ks_kpi_weight.set_value(f"{total_weight} / {capacity} kg")
            self.ks_kpi_items.set_value(f"{len(selected_rows)} of {len(self.products)} items")

            ratio = (total_weight / capacity) if capacity > 0 else 0.0
            self.capacity_bar.set(min(1.0, max(0.0, ratio)))

            self.fill_product_table(self.knapsack_table, selected_rows)

            for item in self.dp_table.get_children():
                self.dp_table.delete(item)

            if dp_rows:
                num_rows = len(dp_rows)
                num_cols = len(dp_rows[0])
                col_ids = ["item"] + [f"w{w}" for w in range(num_cols)]
                self.dp_table["columns"] = col_ids

                self.dp_table.heading("item", text="Item (i)")
                self.dp_table.column("item", width=90, anchor="center", stretch=False)

                for w in range(num_cols):
                    cid = f"w{w}"
                    self.dp_table.heading(cid, text=f"w={w}")
                    self.dp_table.column(cid, width=76, anchor="center", stretch=False)

                for i, row in enumerate(dp_rows):
                    formatted = [f"Item {i}"] + [f"{val:.1f}" for val in row]
                    if i == num_rows - 1:
                        tag = "optimal_row"
                    elif i > 0 and row[-1] > dp_rows[i - 1][-1]:
                        tag = "improved_row"
                    else:
                        tag = "normal_row"
                    self.dp_table.insert("", "end", values=formatted, tags=(tag,))

                self.dp_formula_pill.configure(
                    text=f"Optimal DP[{num_rows - 1}][{capacity}] = ${max_profit:,.2f} (Click any row to inspect)"
                )

        except Exception as exc:
            messagebox.showerror("Knapsack Error", str(exc))

    def on_run_benchmark(self):
        self.bench_btn.configure(state="disabled")
        self.bench_progress.pack(side="left", padx=(0, 12))
        self.bench_progress.start()

        def worker():
            try:
                lines = run_cpp_command(["benchmark"])
                parsed = []
                for line in lines:
                    parts = line.split(",")
                    if parts[0] == "BENCH":
                        n = int(parts[1])
                        key = parts[2]
                        m_ms = float(parts[3])
                        q_ms = float(parts[4])
                        faster = "QuickSort" if q_ms < m_ms else "Merge Sort"
                        parsed.append((n, key, m_ms, q_ms, faster))
                self.after(0, lambda: self.on_benchmark_finished(parsed))
            except Exception as exc:
                self.after(0, lambda: self.on_benchmark_failed(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def on_chart_key_changed(self, key: str):
        self.chart_widget.set_filter_key(key)

    def chart_widget_scale_changed(self, mode: str):
        self.chart_widget.set_scale_mode(mode)

    def on_benchmark_finished(self, rows):
        self.bench_btn.configure(state="normal")
        self.bench_progress.stop()
        self.bench_progress.pack_forget()
        self.last_benchmark_rows = rows

        for item in self.bench_table.get_children():
            self.bench_table.delete(item)

        for n, key, m_ms, q_ms, faster in rows:
            tag = "quick_win" if faster == "QuickSort" else "merge_win"
            self.bench_table.insert(
                "",
                "end",
                values=(f"{n:,}", key, f"{m_ms:.4f}", f"{q_ms:.4f}", faster),
                tags=(tag,),
            )

        self.chart_widget.set_data(rows, self.chart_key_combo.get())

    def on_benchmark_failed(self, error_msg):
        self.bench_btn.configure(state="normal")
        self.bench_progress.stop()
        self.bench_progress.pack_forget()
        messagebox.showerror("Benchmark Error", error_msg)


if __name__ == "__main__":
    app = ResourceAllocationCTkApp()
    app.mainloop()