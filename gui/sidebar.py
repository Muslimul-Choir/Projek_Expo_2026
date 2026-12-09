"""Pembangun dan penata navigasi sidebar dengan tombol pill & animasi hover."""
import tkinter as tk

from gui.animations import lerp_color, make_rounded_button
from gui.theme import (
    BLUE, BLUE_HOVER, FONT, NAVY, RED, SIDEBAR_ACTIVE, SIDEBAR_HOVER,
    SIDEBAR_MUTED, SIDEBAR_DIVIDER, SIDEBAR_TEXT, WHITE,
)

NAV_ITEMS = (
    ("dashboard", "Ringkasan"),
    ("tasks", "Daftar tugas"),
    ("categories", "Jenis tugas"),
    ("focus", "Mode fokus"),
    ("reminder", "Pengingat"),
)


def build_sidebar(parent, app):
    sidebar = tk.Frame(parent, bg=NAVY, width=238)
    sidebar.grid_propagate(False)
    sidebar.rowconfigure(4, weight=1)

    brand = tk.Frame(sidebar, bg=NAVY)
    brand.grid(row=0, column=0, sticky="ew", padx=20, pady=(24, 16))
    logo = tk.Canvas(brand, width=42, height=42, bg=NAVY, highlightthickness=0)
    logo.pack(side="left", padx=(0, 12))
    _draw_logo(logo)
    brand_text = tk.Frame(brand, bg=NAVY)
    brand_text.pack(side="left", fill="y")
    tk.Label(
        brand_text, text="Smart To-Do", font=(FONT, 15, "bold"),
        bg=NAVY, fg=WHITE,
    ).pack(anchor="w", pady=(1, 0))
    tk.Label(
        brand_text, text="Produktivitas harian", font=(FONT, 8),
        bg=NAVY, fg=SIDEBAR_MUTED,
    ).pack(anchor="w")

    cta_wrap = tk.Frame(sidebar, bg=NAVY)
    cta_wrap.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 18))
    make_rounded_button(
        cta_wrap, "+  Tugas Baru", app.add_task,
        bg=BLUE, fg=WHITE, hover_bg=BLUE_HOVER, parent_bg=NAVY,
        width=202, height=40, radius=12, font=(FONT, 10, "bold"),
    ).pack(fill="x")

    tk.Frame(sidebar, bg=SIDEBAR_DIVIDER, height=1).grid(
        row=2, column=0, sticky="ew", padx=18)
    tk.Label(
        sidebar, text="MENU UTAMA", font=(FONT, 8, "bold"),
        bg=NAVY, fg=SIDEBAR_MUTED,
    ).grid(row=3, column=0, sticky="w", padx=22, pady=(18, 8))

    navigation = tk.Frame(sidebar, bg=NAVY)
    navigation.grid(row=4, column=0, sticky="new", padx=12)
    app.nav_buttons = {}
    for key, title in NAV_ITEMS:
        row = tk.Frame(navigation, bg=NAVY, height=44, cursor="hand2")
        row.pack(fill="x", pady=3)
        row.pack_propagate(False)
        indicator = tk.Frame(row, bg=NAVY, width=3)
        indicator.pack(side="left", fill="y", padx=(0, 8))
        content = tk.Frame(row, bg=NAVY)
        content.pack(side="left", fill="both", expand=True)
        icon = tk.Canvas(content, width=22, height=22, bg=NAVY, highlightthickness=0)
        icon.pack(side="left", padx=(8, 11))
        label = tk.Label(
            content, text=title, font=(FONT, 10, "bold"),
            bg=NAVY, fg=SIDEBAR_TEXT,
        )
        label.pack(side="left")
        badge = tk.Label(
            content, text="", font=(FONT, 8, "bold"),
            bg=NAVY, fg=WHITE, padx=6, pady=1,
        )
        badge.pack(side="right", padx=(0, 10))
        app.nav_buttons[key] = {
            "row": row,
            "indicator": indicator,
            "content": content,
            "icon": icon,
            "label": label,
            "badge": badge,
            "hover_step": 0,
            "hover_after": None,
        }

        for widget in (row, indicator, content, icon, label, badge):
            widget.bind("<Button-1>", lambda event, name=key: _navigate(event, app, name))
            widget.bind("<Enter>", lambda _event, name=key: _hover_item(app, name, True))
            widget.bind("<Leave>", lambda _event, name=key: _hover_item(app, name, False))

    footer = tk.Frame(sidebar, bg=NAVY)
    footer.grid(row=5, column=0, sticky="sew", padx=18, pady=18)
    tk.Frame(footer, bg=SIDEBAR_DIVIDER, height=1).pack(fill="x", pady=(0, 12))

    app.theme_toggle_btn = tk.Button(
        footer, text="☾  Mode Gelap", font=(FONT, 9, "bold"),
        bg=SIDEBAR_ACTIVE, fg=SIDEBAR_TEXT,
        activebackground=SIDEBAR_HOVER, activeforeground=WHITE,
        relief="flat", bd=0, pady=7, cursor="hand2",
        highlightthickness=1, highlightbackground=SIDEBAR_DIVIDER,
        highlightcolor=SIDEBAR_DIVIDER,
        command=app.toggle_theme,
    )
    app.theme_toggle_btn.pack(fill="x", pady=(0, 10))

    tk.Label(
        footer, text="Pintasan: Ctrl+N • Ctrl+F • F5", font=(FONT, 8),
        bg=NAVY, fg=SIDEBAR_MUTED,
    ).pack(anchor="w")
    return sidebar


def set_active_sidebar_item(app, active_key):
    app._active_page = active_key
    for key, item in app.nav_buttons.items():
        if item["hover_after"] is not None:
            try:
                item["row"].after_cancel(item["hover_after"])
            except tk.TclError:
                pass
            item["hover_after"] = None
        active = key == active_key
        background = SIDEBAR_ACTIVE if active else NAVY
        item["hover_step"] = 0
        item["row"].configure(bg=background)
        item["indicator"].configure(bg=BLUE if active else NAVY)
        item["content"].configure(bg=background)
        item["icon"].configure(bg=background)
        item["label"].configure(bg=background, fg=WHITE if active else SIDEBAR_TEXT)
        if not item["badge"].cget("text"):
            item["badge"].configure(bg=background)
        _draw_nav_icon(item["icon"], key, WHITE if active else SIDEBAR_MUTED)


def update_sidebar_badges(app, pending_count, alert_count):
    if not hasattr(app, "nav_buttons"):
        return
    badge_specs = {
        "tasks": (pending_count, BLUE),
        "reminder": (alert_count, RED),
    }
    for key, (count, pill_bg) in badge_specs.items():
        item = app.nav_buttons.get(key)
        if not item:
            continue
        if count > 0:
            item["badge"].configure(text=str(count), bg=pill_bg, fg=WHITE)
        else:
            row_bg = item["row"].cget("bg")
            item["badge"].configure(text="", bg=row_bg)


def _hover_item(app, key, hovering):
    if key == getattr(app, "_active_page", None):
        return
    item = app.nav_buttons[key]
    target = 5 if hovering else 0
    if item["hover_after"] is not None:
        try:
            item["row"].after_cancel(item["hover_after"])
        except tk.TclError:
            pass
        item["hover_after"] = None

    def step():
        item["hover_after"] = None
        if key == getattr(app, "_active_page", None):
            return
        if item["hover_step"] == target:
            return
        item["hover_step"] += 1 if item["hover_step"] < target else -1
        bg = lerp_color(NAVY, SIDEBAR_HOVER, item["hover_step"] / 5.0)
        try:
            item["row"].configure(bg=bg)
            item["content"].configure(bg=bg)
            item["icon"].configure(bg=bg)
            item["label"].configure(bg=bg)
            if not item["badge"].cget("text"):
                item["badge"].configure(bg=bg)
        except tk.TclError:
            return
        if item["hover_step"] != target:
            item["hover_after"] = item["row"].after(18, step)

    step()


def _navigate(_event, app, key):
    app.show_page(key)
    return "break"


def _draw_logo(canvas):
    canvas.create_oval(2, 2, 40, 40, fill=BLUE, outline="#60A5FA", width=1.2)
    canvas.create_arc(
        5, 4, 37, 26, start=15, extent=150,
        style="chord", fill="#60A5FA", outline="",
    )
    canvas.create_line(12, 14, 15, 17, 20, 11, fill=WHITE, width=2.2)
    canvas.create_line(24, 14, 31, 14, fill=WHITE, width=2.2)
    canvas.create_line(12, 27, 15, 30, 20, 24, fill=WHITE, width=2.2)
    canvas.create_line(24, 27, 31, 27, fill=WHITE, width=2.2)


def _draw_nav_icon(canvas, key, color):
    canvas.delete("all")
    if key == "dashboard":
        for x, y in ((3, 3), (13, 3), (3, 13), (13, 13)):
            canvas.create_rectangle(x, y, x + 6, y + 6, outline=color, width=1.6)
    elif key == "tasks":
        for y in (5, 11, 17):
            canvas.create_rectangle(3, y - 2, 6, y + 1, outline=color, width=1.4)
            canvas.create_line(10, y, 20, y, fill=color, width=1.6)
    elif key == "focus":
        for radius in (8, 5, 2):
            canvas.create_oval(
                11 - radius, 11 - radius, 11 + radius, 11 + radius,
                outline=color, width=1.5,
            )
    elif key == "categories":
        canvas.create_polygon(
            3, 5, 12, 5, 20, 11, 12, 18, 3, 18,
            fill="", outline=color, width=1.6,
        )
        canvas.create_oval(6, 8, 9, 11, outline=color, width=1.3)
    else:
        canvas.create_line(6, 16, 16, 16, 19, 19, 3, 19, 6, 16,
                          fill=color, width=1.6, joinstyle="round")
        canvas.create_arc(5, 2, 17, 16, start=0, extent=180,
                          style="arc", outline=color, width=1.6)
        canvas.create_line(5, 9, 5, 16, fill=color, width=1.6)
        canvas.create_line(17, 9, 17, 16, fill=color, width=1.6)
        canvas.create_oval(9, 20, 13, 22, fill=color, outline=color)
