"""Widget builder untuk dashboard overview, kalender, dan tugas harian."""
import calendar
import tkinter as tk
from datetime import date, datetime
from tkinter import ttk

from gui.animations import ease_out_cubic, make_rounded_button
from gui.constants import MONTHS, MONTHS_SHORT, WEEKDAYS
from gui.theme import (
    BG, WHITE, NAVY, BLUE, BLUE_ACCENT, GREEN, ORANGE, RED, MUTED, TEXT,
    BORDER, BUTTON_BORDER, SLATE_LIGHT, PURPLE_LIGHT, BLUE_LIGHT, HOVER_LIGHT,
    BLUE_HOVER,
    ORANGE_LIGHT, GREEN_LIGHT, RED_LIGHT, FONT,
    PRIORITY_LABELS, DARK_CARD, DARK_TEXT, DARK_BORDER, DARK_BUTTON_BORDER,
    DARK_SURFACE, DARK_BLUE_LIGHT,
    DARK_HOVER, make_card, make_tree,
)
from models.task import PRIORITIES

CARD_TINTS = (WHITE, WHITE, WHITE, WHITE)
CARD_ACCENTS = (BLUE, ORANGE, GREEN, NAVY)


def _greeting_text(now=None):
    hour = (now or datetime.now()).hour
    if 4 <= hour < 11:
        return "Selamat pagi!"
    if 11 <= hour < 15:
        return "Selamat siang!"
    if 15 <= hour < 18:
        return "Selamat sore!"
    return "Selamat malam!"


def build_dashboard(parent, app):
    page = tk.Frame(parent, bg=BG)
    page.columnconfigure(0, weight=1)
    page.rowconfigure(2, weight=1)

    heading = tk.Frame(page, bg=BG)
    heading.grid(row=0, column=0, sticky="ew", pady=(0, 12))
    heading.columnconfigure(0, weight=1)

    today_now = datetime.now()
    weekday_name = WEEKDAYS[today_now.weekday()]
    date_subtitle = (
        f"{weekday_name}, {today_now.day} {MONTHS_SHORT[today_now.month - 1]} "
        f"{today_now.year} • {_greeting_text(today_now)}"
    )
    app._dashboard_greeting_label = tk.Label(
        heading, text=date_subtitle, font=(FONT, 10), bg=BG, fg=MUTED)
    app._dashboard_greeting_label.grid(row=0, column=0, sticky="w")
    tk.Label(
        heading, text="Ringkasan aktivitasmu", font=(FONT, 22, "bold"),
        bg=BG, fg=NAVY,
    ).grid(row=1, column=0, sticky="w")

    header_actions = tk.Frame(heading, bg=BG)
    header_actions.grid(row=0, column=1, rowspan=2, sticky="e")
    make_rounded_button(
        header_actions, "Mode Fokus", lambda: app.show_page("focus"),
        bg=SLATE_LIGHT, fg=NAVY, hover_bg=HOVER_LIGHT, parent_bg=BG,
        width=118, height=36, radius=10,
    ).pack(side="left")

    quick_card = make_card(page)
    quick_card.grid(row=1, column=0, sticky="ew", pady=(0, 14))
    quick_inner = tk.Frame(quick_card, bg=WHITE)
    quick_inner.pack(fill="x", padx=16, pady=12)

    quick_header = tk.Frame(quick_inner, bg=WHITE)
    quick_header.pack(fill="x")
    tk.Label(
        quick_header, text="Tambah tugas cepat", font=(FONT, 11, "bold"),
        bg=WHITE, fg=NAVY,
    ).pack(side="left")
    make_rounded_button(
        quick_header, "Atur jenis tugas", lambda: app.show_page("categories"),
        bg=SLATE_LIGHT, fg=NAVY, hover_bg=HOVER_LIGHT, parent_bg=WHITE,
        width=132, height=30, radius=9, font=(FONT, 8, "bold"),
    ).pack(side="right")

    app.quick_title_var = tk.StringVar()
    app.quick_subject_var = tk.StringVar(
        value=app.manager.subjects()[0] if app.manager.subjects() else "")
    app.quick_time_var = tk.StringVar(value="23:00")
    app.quick_priority_var = tk.StringVar(value=PRIORITY_LABELS["Medium"])

    quick_entry = ttk.Entry(quick_inner, textvariable=app.quick_title_var)
    quick_entry.pack(fill="x", pady=(8, 10))
    quick_entry.bind("<Return>", lambda _event: app.quick_add_task())

    quick_controls = tk.Frame(quick_inner, bg=WHITE)
    quick_controls.pack(fill="x")
    quick_controls.columnconfigure(3, weight=1)
    app.quick_subject_combo = ttk.Combobox(
        quick_controls, textvariable=app.quick_subject_var,
        values=app.manager.subjects(), state="readonly", width=15,
    )
    app.quick_subject_combo.grid(row=0, column=0, sticky="w", padx=(0, 8))
    app.quick_time_combo = ttk.Combobox(
        quick_controls, textvariable=app.quick_time_var,
        values=tuple(f"{hour:02d}:00" for hour in range(24)),
        state="readonly", width=7,
    )
    app.quick_time_combo.grid(row=0, column=1, sticky="w", padx=(0, 8))
    ttk.Combobox(
        quick_controls, textvariable=app.quick_priority_var,
        values=[PRIORITY_LABELS[p] for p in PRIORITIES],
        state="readonly", width=10,
    ).grid(row=0, column=2, sticky="w", padx=(0, 8))
    make_rounded_button(
        quick_controls, "Tambah", app.quick_add_task,
        bg=BLUE, fg=WHITE, hover_bg=BLUE_HOVER, parent_bg=WHITE,
        width=96, height=34, radius=10,
    ).grid(row=0, column=4, sticky="e")

    content = tk.Frame(page, bg=BG)
    content.grid(row=2, column=0, sticky="nsew")
    content.columnconfigure(0, weight=1, uniform="dashboard")
    content.columnconfigure(1, weight=1, uniform="dashboard")
    content.rowconfigure(0, weight=1)

    _build_overview(content, app)
    _build_calendar_and_day_tasks(content, app)
    app._calendar_displayed_month = date.today().replace(day=1)
    app._calendar_selected_date = date.today()
    return page


def _build_overview(parent, app):
    overview = tk.Frame(parent, bg=BG)
    overview.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
    overview.columnconfigure((0, 1), weight=1, uniform="stats")
    overview.rowconfigure(3, weight=1)

    app._stat_labels = {}
    stat_cards = (
        ("due_today", "Hari ini", BLUE_LIGHT, BLUE),
        ("due_soon", "Segera (24j)", ORANGE_LIGHT, ORANGE),
        ("completed", "Selesai", GREEN_LIGHT, GREEN),
        ("total", "Total tugas", SLATE_LIGHT, NAVY),
    )
    for index, (key, title, badge_bg, accent) in enumerate(stat_cards):
        row, column = divmod(index, 2)
        card = make_card(overview)
        card.grid(
            row=row, column=column, sticky="nsew",
            padx=(0, 6) if column == 0 else (6, 0), pady=(0, 10),
        )
        tk.Frame(card, bg=accent, height=4).pack(fill="x")
        tk.Frame(card, bg=badge_bg, height=3).pack(fill="x")
        body = tk.Frame(card, bg=WHITE, padx=14, pady=10)
        body.pack(fill="both", expand=True)
        top_row = tk.Frame(body, bg=WHITE)
        top_row.pack(fill="x")
        tk.Label(top_row, text=title, font=(FONT, 9, "bold"), bg=WHITE, fg=MUTED).pack(side="left")
        tk.Label(top_row, text="●", font=(FONT, 8), bg=badge_bg, fg=accent, padx=5, pady=1).pack(side="right")
        value = tk.Label(body, text="0", font=(FONT, 22, "bold"), bg=WHITE, fg=NAVY)
        value.pack(anchor="w", pady=(2, 0))
        app._stat_labels[key] = value

    progress_card = make_card(overview)
    progress_card.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 10))
    progress_inner = tk.Frame(progress_card, bg=WHITE, padx=14, pady=10)
    progress_inner.pack(fill="x")
    app._progress_canvas = tk.Canvas(
        progress_inner, width=68, height=68, bg=WHITE, highlightthickness=0,
    )
    app._progress_canvas.pack(side="left", padx=(0, 14))
    progress_text = tk.Frame(progress_inner, bg=WHITE)
    progress_text.pack(side="left", fill="both", expand=True)
    tk.Label(
        progress_text, text="Progres penyelesaian", font=(FONT, 11, "bold"),
        bg=WHITE, fg=NAVY,
    ).pack(anchor="w")
    app._progress_summary_label = tk.Label(
        progress_text, text="0 dari 0 tugas selesai", font=(FONT, 9),
        bg=WHITE, fg=MUTED,
    )
    app._progress_summary_label.pack(anchor="w", pady=(2, 0))
    app._progress_overdue_label = tk.Label(
        progress_text, text="", font=(FONT, 9, "bold"),
        bg=WHITE, fg=RED,
    )
    app._progress_overdue_label.pack(anchor="w", pady=(2, 0))

    upcoming = make_card(overview)
    upcoming.grid(row=3, column=0, columnspan=2, sticky="nsew")
    upcoming.columnconfigure(0, weight=1)
    upcoming.rowconfigure(1, weight=1)
    upcoming_header = tk.Frame(upcoming, bg=WHITE)
    upcoming_header.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 4))
    upcoming_header.columnconfigure(0, weight=1)
    tk.Label(
        upcoming_header, text="Tugas mendatang", font=(FONT, 12, "bold"),
        bg=WHITE, fg=NAVY,
    ).grid(row=0, column=0, sticky="w")
    tk.Button(
        upcoming_header, text="Lihat semua →", font=(FONT, 9, "bold"),
        bg=SLATE_LIGHT, fg=BLUE, relief="flat", bd=0, cursor="hand2",
        highlightthickness=1, highlightbackground=BUTTON_BORDER,
        highlightcolor=BUTTON_BORDER,
        activebackground=HOVER_LIGHT, activeforeground=BLUE_HOVER,
        command=lambda: app.show_page("tasks"),
    ).grid(row=0, column=1, sticky="e")

    upcoming_table_frame, app.upcoming_tree = make_tree(
        upcoming,
        [("title", "Tugas"), ("subject", "Kategori"), ("deadline", "Tenggat")],
        [160, 100, 115],
        height=4,
    )
    upcoming_table_frame.grid(
        row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
    app.upcoming_tree.bind(
        "<Double-1>",
        lambda _event: _open_selected_task(app, app.upcoming_tree),
    )


def _build_calendar_and_day_tasks(parent, app):
    panel = tk.Frame(parent, bg=BG)
    panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
    panel.columnconfigure(0, weight=1)
    panel.rowconfigure(1, weight=1)

    calendar_card = make_card(panel)
    calendar_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
    calendar_card.columnconfigure(0, weight=1)
    controls = tk.Frame(calendar_card, bg=WHITE)
    controls.grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 6))
    controls.columnconfigure(1, weight=1)
    tk.Button(
        controls, text="‹", font=(FONT, 14), width=3, relief="flat",
        bg=SLATE_LIGHT, fg=NAVY, activebackground=PURPLE_LIGHT, cursor="hand2",
        highlightthickness=1, highlightbackground=BUTTON_BORDER,
        highlightcolor=BUTTON_BORDER,
        command=lambda: app._change_calendar_month(-1),
    ).grid(row=0, column=0, sticky="w")
    app._calendar_month_label = tk.Label(
        controls, text="", font=(FONT, 12, "bold"), bg=WHITE, fg=NAVY)
    app._calendar_month_label.grid(row=0, column=1)
    tk.Button(
        controls, text="›", font=(FONT, 14), width=3, relief="flat",
        bg=SLATE_LIGHT, fg=NAVY, activebackground=PURPLE_LIGHT, cursor="hand2",
        highlightthickness=1, highlightbackground=BUTTON_BORDER,
        highlightcolor=BUTTON_BORDER,
        command=lambda: app._change_calendar_month(1),
    ).grid(row=0, column=2, sticky="e")

    app._calendar_grid = tk.Frame(calendar_card, bg=WHITE)
    app._calendar_grid.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
    for column, weekday in enumerate(WEEKDAYS):
        app._calendar_grid.columnconfigure(column, weight=1, uniform="weekday")
        tk.Label(app._calendar_grid, text=weekday, font=(FONT, 9, "bold"),
                 bg=WHITE, fg=MUTED).grid(row=0, column=column, sticky="ew", pady=(2, 4))

    day_card = make_card(panel)
    day_card.grid(row=1, column=0, sticky="nsew")
    day_card.columnconfigure(0, weight=1)
    day_card.rowconfigure(1, weight=1)
    day_header = tk.Frame(day_card, bg=WHITE)
    day_header.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 6))
    day_header.columnconfigure(0, weight=1)
    app._day_tasks_title_label = tk.Label(
        day_header, text="Tugas hari ini", font=(FONT, 13, "bold"), bg=WHITE, fg=NAVY)
    app._day_tasks_title_label.grid(row=0, column=0, sticky="w")
    day_tasks_table_frame, app.day_task_tree = make_tree(
        day_card,
        [("title", "Tugas"), ("subject", "Kategori"), ("time", "Jam")],
        [155, 95, 70],
        height=5,
    )
    day_tasks_table_frame.grid(
        row=1, column=0, sticky="nsew", padx=10, pady=(0, 6))
    app.day_task_tree.bind(
        "<Double-1>",
        lambda _event: _open_selected_task(app, app.day_task_tree),
    )
    app._day_tasks_empty_label = tk.Label(
        day_card, text="", font=(FONT, 9), bg=WHITE, fg=MUTED)
    app._day_tasks_empty_label.grid(
        row=2, column=0, sticky="w", padx=14, pady=(0, 10))


def render_progress_ring(app, completed, total, overdue):
    canvas = getattr(app, "_progress_canvas", None)
    if canvas is None:
        return
    target_pct = int((completed / total) * 100) if total > 0 else 0
    start_pct = getattr(app, "_last_progress_pct", 0)
    app._last_progress_pct = target_pct

    prev_after = getattr(app, "_ring_anim_after", None)
    if prev_after is not None:
        try:
            app.after_cancel(prev_after)
        except tk.TclError:
            pass
        app._ring_anim_after = None

    app._progress_summary_label.config(
        text=f"{completed} dari {total} tugas telah diselesaikan"
    )
    if overdue > 0:
        app._progress_overdue_label.config(
            text=f"{overdue} tugas melewati tenggat!", fg=RED
        )
    else:
        app._progress_overdue_label.config(
            text="Semua tenggat terkendali", fg=GREEN
        )

    dark = getattr(app, "_dark_mode", False)
    surface = DARK_CARD if dark else WHITE
    track_color = DARK_BORDER if dark else BORDER
    text_color = DARK_TEXT if dark else NAVY

    def draw_frame(pct_val):
        try:
            if not canvas.winfo_exists():
                return
            canvas.configure(bg=surface)
            canvas.delete("all")
            canvas.create_oval(6, 6, 62, 62, outline=track_color, width=7)
            if pct_val > 0:
                extent = -min(359.9, (pct_val / 100.0) * 360.0)
                ring_color = GREEN if pct_val >= 70 else BLUE
                canvas.create_arc(
                    6, 6, 62, 62, start=90, extent=extent,
                    style="arc", outline=ring_color, width=7,
                )
            canvas.create_text(
                34, 34, text=f"{int(round(pct_val))}%",
                font=(FONT, 11, "bold"), fill=text_color,
            )
        except tk.TclError:
            pass

    if start_pct == target_pct:
        draw_frame(target_pct)
        return

    steps = 14

    def animate(step=1):
        if getattr(app, "_closing", False):
            return
        t = ease_out_cubic(step / steps)
        current = start_pct + (target_pct - start_pct) * t
        draw_frame(current)
        if step < steps:
            app._ring_anim_after = app.after(18, lambda: animate(step + 1))
        else:
            app._ring_anim_after = None

    animate(1)


def render_calendar(app):
    calendar_month = app._calendar_displayed_month
    dark = getattr(app, "_dark_mode", False)
    surface = DARK_SURFACE if dark else SLATE_LIGHT
    button_border = DARK_BUTTON_BORDER if dark else BUTTON_BORDER
    text_color = DARK_TEXT if dark else NAVY
    today_bg = DARK_BLUE_LIGHT if dark else PURPLE_LIGHT
    hover_bg = DARK_HOVER if dark else HOVER_LIGHT
    app._calendar_month_label.config(
        text=f"{MONTHS[calendar_month.month - 1]} {calendar_month.year}")
    for widget in app._calendar_grid.grid_slaves():
        if int(widget.grid_info()["row"]) > 0:
            widget.destroy()

    deadlines = {task.deadline.date() for task in app.manager.tasks}
    calendar_weeks = calendar.monthcalendar(
        calendar_month.year, calendar_month.month)
    for week_index, week in enumerate(calendar_weeks, start=1):
        for column, day in enumerate(week):
            if not day:
                continue
            selected_date = date(calendar_month.year, calendar_month.month, day)
            is_selected = selected_date == app._calendar_selected_date
            is_today = selected_date == date.today()
            has_tasks = selected_date in deadlines
            text = f"{day}\n{'•' if has_tasks else ' '}"
            background = BLUE if is_selected else surface
            foreground = WHITE if is_selected else text_color
            if is_today and not is_selected:
                background = today_bg
                foreground = BLUE_HOVER if not dark else "#93C5FD"
            button = tk.Button(
                app._calendar_grid, text=text, font=(FONT, 9, "bold"),
                width=4, height=2, relief="flat", bd=0, cursor="hand2",
                highlightthickness=1, highlightbackground=button_border,
                highlightcolor=button_border,
                bg=background, fg=foreground, activebackground=hover_bg,
                activeforeground=text_color,
                command=lambda chosen_date=selected_date: app._select_calendar_date(chosen_date),
            )
            button.grid(row=week_index, column=column, sticky="nsew", padx=2, pady=1)


def _open_selected_task(app, task_tree):
    selected_rows = task_tree.selection()
    if not selected_rows:
        return

    task = app.manager.find_by_id(int(selected_rows[0]))
    if task is not None:
        app.view_task(task)
