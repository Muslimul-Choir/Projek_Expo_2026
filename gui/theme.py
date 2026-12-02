"""Tema warna dan helper widget bersama (Role 03)."""
import tkinter as tk
from tkinter import ttk

NAVY, BLUE, BG, WHITE = "#0F294A", "#2563EB", "#F3F6FC", "#FFFFFF"
GREEN, RED, ORANGE = "#10B981", "#E11D48", "#D97706"
TEXT, MUTED, BORDER = "#1E293B", "#64748B", "#E2E8F0"
PURPLE_LIGHT, ORANGE_LIGHT = "#EFF6FF", "#FEF3C7"
BLUE_LIGHT = "#EFF6FF"
RED_LIGHT, HOVER_LIGHT = "#FFE4E6", "#E0ECFF"
GREEN_LIGHT, SLATE_LIGHT = "#D1FAE5", "#F1F5F9"
BLUE_HOVER = "#1D4ED8"
BLUE_ACCENT, ORANGE_DARK = "#3B82F6", "#92400E"
SIDEBAR_ACTIVE, SIDEBAR_HOVER = "#1E3A5F", "#163154"
SIDEBAR_DIVIDER = "#274770"
SIDEBAR_TEXT, SIDEBAR_MUTED = "#F1F5F9", "#94B3D8"
PRIORITY_COLORS = {"High": RED, "Medium": ORANGE, "Low": GREEN}
PRIORITY_LABELS = {"High": "Tinggi", "Medium": "Sedang", "Low": "Rendah"}
STATUS_LABELS = {"Pending": "Belum selesai", "Completed": "Selesai"}
DEFAULT_CATEGORIES = ("Pekerjaan", "Pribadi", "Rumah", "Keuangan", "Belajar", "Kesehatan")
DARK_BG, DARK_CARD, DARK_TEXT, DARK_MUTED, DARK_BORDER = (
    "#0B1120", "#131C31", "#F1F5F9", "#94A3B8", "#22304A"
)
FONT = "Segoe UI"


def setup_styles(root, dark=False):
    style = ttk.Style(root)
    style.theme_use("clam")

    bg_surface = DARK_CARD if dark else WHITE
    fg_text = DARK_TEXT if dark else TEXT
    fg_muted = DARK_MUTED if dark else MUTED
    border_col = DARK_BORDER if dark else BORDER
    heading_bg = "#1A2640" if dark else SLATE_LIGHT
    sel_bg = "#1E3A8A" if dark else BLUE_LIGHT
    sel_fg = WHITE if dark else NAVY

    style.configure(
        "Treeview",
        rowheight=34,
        font=(FONT, 10),
        background=bg_surface,
        fieldbackground=bg_surface,
        foreground=fg_text,
        borderwidth=0,
    )
    style.configure(
        "TaskList.Treeview",
        rowheight=40,
        font=(FONT, 10),
        background=bg_surface,
        fieldbackground=bg_surface,
        foreground=fg_text,
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        font=(FONT, 9, "bold"),
        background=heading_bg,
        foreground=fg_muted,
        relief="flat",
        padding=(10, 9),
    )
    style.map("Treeview.Heading", background=[("active", border_col)])
    style.map(
        "Treeview",
        background=[("selected", sel_bg)],
        foreground=[("selected", sel_fg)],
    )

    style.configure(
        "TEntry",
        fieldbackground=bg_surface,
        foreground=fg_text,
        bordercolor=border_col,
        lightcolor=BLUE,
        darkcolor=border_col,
        padding=(10, 7),
        font=(FONT, 10),
    )
    style.configure(
        "TCombobox",
        fieldbackground=bg_surface,
        background=bg_surface,
        foreground=fg_text,
        bordercolor=border_col,
        arrowcolor=fg_muted,
        padding=(8, 6),
        font=(FONT, 10),
    )
    style.map("TCombobox", fieldbackground=[("readonly", bg_surface)])

    button_styles = (
        ("Primary", BLUE, BLUE_HOVER),
        ("Success", GREEN, "#059669"),
        ("Danger", RED, "#BE123C"),
        ("Navy", NAVY, "#1E3A5F"),
        ("Warning", ORANGE, "#B45309"),
    )
    for name, color, hover in button_styles:
        style.configure(
            f"{name}.TButton",
            background=color,
            foreground=WHITE,
            font=(FONT, 10, "bold"),
            padding=(14, 7),
            borderwidth=0,
            focusthickness=0,
        )
        style.map(
            f"{name}.TButton",
            background=[("disabled", BORDER), ("active", hover)],
            foreground=[("disabled", MUTED), ("active", WHITE)],
        )

    style.configure(
        "Ghost.TButton",
        background=SLATE_LIGHT,
        foreground=TEXT,
        font=(FONT, 10, "bold"),
        padding=(14, 7),
        borderwidth=0,
        focusthickness=0,
    )
    style.map(
        "Ghost.TButton",
        background=[("disabled", BG), ("active", HOVER_LIGHT)],
        foreground=[("disabled", MUTED)],
    )

    style.configure(
        "SmallGhost.TButton",
        background=SLATE_LIGHT,
        foreground=NAVY,
        font=(FONT, 9, "bold"),
        padding=(10, 4),
        borderwidth=0,
        focusthickness=0,
    )
    style.map("SmallGhost.TButton", background=[("active", HOVER_LIGHT)])


def make_card(parent, **frame_options):
    return tk.Frame(
        parent,
        bg=WHITE,
        highlightbackground=BORDER,
        highlightthickness=1,
        **frame_options,
    )


def make_badge(parent, text, bg, fg, **pack_or_grid_unused):
    return tk.Label(
        parent,
        text=text,
        font=(FONT, 8, "bold"),
        bg=bg,
        fg=fg,
        padx=8,
        pady=3,
    )


def page_header(parent, title, subtitle=""):
    header_frame = tk.Frame(parent, bg=BG)
    tk.Label(
        header_frame, text=title, font=(FONT, 22, "bold"), bg=BG, fg=NAVY
    ).pack(anchor="w")
    if subtitle:
        tk.Label(
            header_frame, text=subtitle, font=(FONT, 10), bg=BG, fg=MUTED
        ).pack(anchor="w", pady=(2, 0))
    return header_frame


def make_tree(parent, columns, widths, height=6):
    """columns: list (id, judul). Mengembalikan (frame, tree)."""
    frame = tk.Frame(parent, bg=WHITE)
    column_ids = [column_id for column_id, _label in columns]
    tree = ttk.Treeview(
        frame,
        columns=column_ids,
        show="headings",
        height=height,
        selectmode="browse",
    )
    for (column_id, label), column_width in zip(columns, widths):
        tree.heading(column_id, text=label)
        tree.column(
            column_id, width=column_width, minwidth=40, anchor="w", stretch=True
        )
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    tree.grid(row=0, column=0, sticky="nsew")
    scrollbar.grid(row=0, column=1, sticky="ns")
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)
    tree.tag_configure("overdue", background=RED_LIGHT, foreground=RED)
    tree.tag_configure("soon", background=ORANGE_LIGHT, foreground=ORANGE_DARK)
    tree.tag_configure("done", foreground=MUTED)
    return frame, tree
