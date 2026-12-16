"""Tema warna dan helper widget bersama (Role 03)."""
import tkinter as tk
from tkinter import ttk

NAVY, BLUE, BG, WHITE = "#0F294A", "#2563EB", "#F3F6FC", "#FFFFFF"
GREEN, RED, ORANGE = "#10B981", "#E11D48", "#D97706"
TEXT, MUTED, BORDER = "#1E293B", "#64748B", "#E2E8F0"
BUTTON_BORDER = "#7C8BA1"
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
DARK_BG, DARK_CARD, DARK_TEXT, DARK_BODY, DARK_MUTED, DARK_BORDER = (
    "#0B1120", "#131C31", "#F1F5F9", "#CBD5E1", "#94A3B8", "#22304A"
)
DARK_BUTTON_BORDER = "#64748B"
DARK_NAVY_BUTTON, DARK_NAVY_BUTTON_HOVER = "#1E3A5F", "#274770"
DARK_SURFACE, DARK_BLUE_LIGHT, DARK_HOVER = "#1A2740", "#162847", "#243653"
DARK_RED_LIGHT, DARK_ORANGE_LIGHT, DARK_GREEN_LIGHT = (
    "#3F2431", "#3D321E", "#1D3A32"
)
DARK_ORANGE, DARK_ORANGE_DARK = "#FBBF24", "#FCD34D"
FONT = "Segoe UI"

_LIGHT_DARK_COLORS = {
    BG: DARK_BG,
    WHITE: DARK_CARD,
    NAVY: DARK_TEXT,
    TEXT: DARK_BODY,
    MUTED: DARK_MUTED,
    BORDER: DARK_BORDER,
    BUTTON_BORDER: DARK_BUTTON_BORDER,
    SLATE_LIGHT: DARK_SURFACE,
    BLUE_LIGHT: DARK_BLUE_LIGHT,
    PURPLE_LIGHT: DARK_BLUE_LIGHT,
    HOVER_LIGHT: DARK_HOVER,
    RED_LIGHT: DARK_RED_LIGHT,
    ORANGE_LIGHT: DARK_ORANGE_LIGHT,
    GREEN_LIGHT: DARK_GREEN_LIGHT,
    ORANGE: DARK_ORANGE,
    ORANGE_DARK: DARK_ORANGE_DARK,
}
_DARK_LIGHT_COLORS = {
    dark_color: light_color
    for light_color, dark_color in _LIGHT_DARK_COLORS.items()
}
_COLOR_OPTIONS = (
    "background", "foreground", "activebackground", "activeforeground",
    "highlightbackground", "highlightcolor", "insertbackground",
    "selectbackground", "selectforeground", "disabledforeground",
)
_FOREGROUND_OPTIONS = {
    "foreground", "activeforeground", "selectforeground", "disabledforeground",
}


def theme_color(color, dark=False):
    color_map = _LIGHT_DARK_COLORS if dark else _DARK_LIGHT_COLORS
    return color_map.get(color, color)


def theme_button_color(color, dark=False):
    if not dark:
        return color
    if color == NAVY:
        return DARK_NAVY_BUTTON
    if color == SIDEBAR_ACTIVE:
        return DARK_NAVY_BUTTON_HOVER
    return theme_color(color, dark)


def theme_foreground(color, dark=False):
    if dark and color == WHITE:
        return WHITE
    return theme_color(color, dark)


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
        "Category.Treeview",
        rowheight=46,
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
    style.map(
        "Category.Treeview",
        background=[("selected", sel_bg)],
        foreground=[("selected", sel_fg)],
    )
    style.configure(
        "Category.Treeview.Heading",
        font=(FONT, 9, "bold"),
        background=heading_bg,
        foreground=fg_muted,
        relief="flat",
        padding=(12, 10),
    )
    style.map(
        "Category.Treeview.Heading",
        background=[("active", border_col)],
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
            borderwidth=1,
            bordercolor=hover,
            lightcolor=hover,
            darkcolor=hover,
            focusthickness=0,
        )
        style.map(
            f"{name}.TButton",
            background=[
                ("disabled", border_col),
                ("active", theme_color(hover, dark)),
            ],
            foreground=[("disabled", fg_muted), ("active", WHITE)],
        )

    style.configure(
        "Ghost.TButton",
        background=DARK_SURFACE if dark else SLATE_LIGHT,
        foreground=fg_text,
        font=(FONT, 10, "bold"),
        padding=(14, 7),
        borderwidth=1,
        bordercolor=theme_color(BUTTON_BORDER, dark),
        lightcolor=theme_color(BUTTON_BORDER, dark),
        darkcolor=theme_color(BUTTON_BORDER, dark),
        focusthickness=0,
    )
    style.map(
        "Ghost.TButton",
        background=[
            ("disabled", theme_color(BG, dark)),
            ("active", theme_color(HOVER_LIGHT, dark)),
        ],
        foreground=[("disabled", fg_muted)],
    )

    style.configure(
        "SmallGhost.TButton",
        background=DARK_SURFACE if dark else SLATE_LIGHT,
        foreground=fg_text,
        font=(FONT, 9, "bold"),
        padding=(10, 4),
        borderwidth=1,
        bordercolor=theme_color(BUTTON_BORDER, dark),
        lightcolor=theme_color(BUTTON_BORDER, dark),
        darkcolor=theme_color(BUTTON_BORDER, dark),
        focusthickness=0,
    )
    style.map(
        "SmallGhost.TButton",
        background=[("active", theme_color(HOVER_LIGHT, dark))],
    )


def apply_widget_theme(widget, dark=False):
    theme_callback = getattr(widget, "_apply_theme", None)
    if theme_callback is not None:
        theme_callback(dark)

    if isinstance(widget, ttk.Treeview):
        if dark:
            widget.tag_configure(
                "overdue", background=DARK_RED_LIGHT, foreground="#FDA4AF")
            widget.tag_configure(
                "soon", background=DARK_ORANGE_LIGHT,
                foreground=DARK_ORANGE_DARK)
            widget.tag_configure("done", foreground=DARK_MUTED)
        else:
            widget.tag_configure(
                "overdue", background=RED_LIGHT, foreground=RED)
            widget.tag_configure(
                "soon", background=ORANGE_LIGHT, foreground=ORANGE_DARK)
            widget.tag_configure("done", foreground=MUTED)

    if not isinstance(widget, ttk.Widget):
        available_options = set(widget.keys())
        updates = {}
        for option in _COLOR_OPTIONS:
            if option not in available_options:
                continue
            current_color = widget.cget(option)
            updated_color = (
                theme_foreground(current_color, dark)
                if option in _FOREGROUND_OPTIONS
                else theme_color(current_color, dark)
            )
            if updated_color != current_color:
                updates[option] = updated_color
        if updates:
            widget.configure(**updates)

    for child in widget.winfo_children():
        apply_widget_theme(child, dark)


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
