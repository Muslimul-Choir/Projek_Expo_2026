"""Widget builders untuk daftar tugas, detail tugas, dan form Add/Edit."""
import calendar
import tkinter as tk
from datetime import date, timedelta
from tkinter import ttk

from gui.animations import make_rounded_button
from gui.constants import MONTHS, WEEKDAYS
from gui.theme import (
    BG, WHITE, TEXT, MUTED, FONT, NAVY, BLUE, BLUE_HOVER, HOVER_LIGHT,
    BORDER, BUTTON_BORDER, DARK_BUTTON_BORDER, DARK_HOVER, DARK_SURFACE,
    DARK_TEXT, GREEN, RED, ORANGE, BLUE_LIGHT, GREEN_LIGHT, RED_LIGHT,
    ORANGE_LIGHT, SLATE_LIGHT,
    PRIORITY_COLORS, PRIORITY_LABELS, STATUS_LABELS,
    apply_widget_theme, make_card, make_badge, page_header, make_tree,
)
from models.task import PRIORITIES


def _open_date_picker(parent, app):
    if app._date_picker_window is not None and app._date_picker_window.winfo_exists():
        app._date_picker_window.lift()
        return

    today = date.today()
    selected_date = app.date_value or today
    if selected_date < today:
        selected_date = today
    displayed_year = selected_date.year
    displayed_month = selected_date.month
    popup = tk.Toplevel(parent)
    app._date_picker_window = popup
    popup.title("Pilih tanggal")
    popup.resizable(False, False)
    popup.transient(parent)
    popup.configure(bg=BG)

    def close():
        app._date_picker_window = None
        popup.destroy()

    popup.protocol("WM_DELETE_WINDOW", close)
    content = tk.Frame(popup, bg=WHITE, padx=14, pady=14)
    content.pack(fill="both", expand=True, padx=1, pady=1)
    header = tk.Frame(content, bg=WHITE)
    header.pack(fill="x", pady=(0, 10))
    header.columnconfigure(1, weight=1)
    month_label = tk.Label(
        header, text="", bg=WHITE, fg=NAVY, font=(FONT, 11, "bold"))
    month_label.grid(row=0, column=1, sticky="ew")

    def change_month(offset):
        nonlocal displayed_year, displayed_month
        month_index = displayed_month - 1 + offset
        target_year = displayed_year + month_index // 12
        target_month = month_index % 12 + 1
        if (target_year, target_month) < (today.year, today.month):
            return
        displayed_year = target_year
        displayed_month = target_month
        render_month()

    previous_button = ttk.Button(
        header, text="‹", width=3, style="Ghost.TButton",
        command=lambda: change_month(-1),
    )
    previous_button.grid(row=0, column=0, sticky="w")
    ttk.Button(
        header, text="›", width=3, style="Ghost.TButton",
        command=lambda: change_month(1),
    ).grid(row=0, column=2, sticky="e")

    grid = tk.Frame(content, bg=WHITE)
    grid.pack(fill="both", expand=True)
    for column, weekday in enumerate(WEEKDAYS):
        grid.columnconfigure(column, weight=1, uniform="weekday")
        tk.Label(grid, text=weekday, bg=WHITE, fg=MUTED,
                 font=(FONT, 8, "bold")).grid(
                     row=0, column=column, sticky="ew", pady=(0, 5))

    def choose_day(day):
        app.date_value = date(displayed_year, displayed_month, day)
        app.date_var.set(app.date_value.isoformat())
        close()

    def render_month():
        dark = app._dark_mode
        button_bg = DARK_SURFACE if dark else SLATE_LIGHT
        button_fg = DARK_TEXT if dark else NAVY
        button_hover = DARK_HOVER if dark else HOVER_LIGHT
        button_border = DARK_BUTTON_BORDER if dark else BUTTON_BORDER
        month_label.config(
            text=f"{MONTHS[displayed_month - 1]} {displayed_year}")
        previous_button.configure(
            state="disabled"
            if (displayed_year, displayed_month) <= (today.year, today.month)
            else "normal"
        )
        for widget in grid.grid_slaves():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()
        for row, week in enumerate(
                calendar.Calendar(firstweekday=calendar.MONDAY).monthdayscalendar(
                    displayed_year, displayed_month), start=1):
            for column, day in enumerate(week):
                if not day:
                    continue
                day_date = date(displayed_year, displayed_month, day)
                is_past = day_date < today
                is_selected = day_date == selected_date
                tk.Button(
                    grid, text=str(day), font=(FONT, 9), width=4, relief="flat",
                    bd=0, bg=BLUE if is_selected else button_bg,
                    fg=WHITE if is_selected else button_fg,
                    activebackground=BLUE_HOVER if is_selected else button_hover,
                    activeforeground=WHITE if is_selected else button_fg,
                    highlightthickness=1,
                    highlightbackground=button_border,
                    highlightcolor=button_border,
                    state="disabled" if is_past else "normal",
                    command=lambda selected_day=day: choose_day(selected_day),
                ).grid(row=row, column=column, sticky="nsew", padx=1, pady=1)

    render_month()
    popup.update_idletasks()
    popup_x = parent.winfo_rootx() + (
        parent.winfo_width() - popup.winfo_width()
    ) // 2
    popup_y = parent.winfo_rooty() + (
        parent.winfo_height() - popup.winfo_height()
    ) // 2
    popup.geometry(f"+{max(popup_x, 0)}+{max(popup_y, 0)}")
    if app._dark_mode:
        apply_widget_theme(popup, dark=True)


def _open_time_picker(parent, app):
    existing = getattr(app, "_time_picker_window", None)
    if existing is not None and existing.winfo_exists():
        existing.lift()
        return

    current_val = (app.time_var.get() or "23:59").strip()
    try:
        cur_h, cur_m = (int(part) for part in current_val.split(":"))
        if not (0 <= cur_h <= 23 and 0 <= cur_m <= 59):
            raise ValueError
    except ValueError:
        cur_h, cur_m = 23, 59

    selected = {"hour": cur_h, "minute": cur_m}
    popup = tk.Toplevel(parent)
    app._time_picker_window = popup
    popup.title("Pilih jam")
    popup.resizable(False, False)
    popup.transient(parent)
    popup.configure(bg=BG)

    def close():
        app._time_picker_window = None
        popup.destroy()

    popup.protocol("WM_DELETE_WINDOW", close)
    content = tk.Frame(popup, bg=WHITE, padx=16, pady=14)
    content.pack(fill="both", expand=True, padx=1, pady=1)

    preview = tk.Label(
        content, text=f"{cur_h:02d}:{cur_m:02d}",
        font=(FONT, 22, "bold"), bg=BLUE_LIGHT, fg=NAVY, padx=16, pady=6,
    )
    preview.pack(fill="x", pady=(0, 12))

    def sync_preview():
        formatted = f"{selected['hour']:02d}:{selected['minute']:02d}"
        preview.config(text=formatted)
        app.time_var.set(formatted)

    tk.Label(content, text="JAM (00 - 23)", font=(FONT, 8, "bold"),
             bg=WHITE, fg=MUTED).pack(anchor="w", pady=(0, 4))
    hour_grid = tk.Frame(content, bg=WHITE)
    hour_grid.pack(fill="x", pady=(0, 10))
    hour_buttons = {}

    def pick_hour(h):
        selected["hour"] = h
        button_bg = DARK_SURFACE if app._dark_mode else SLATE_LIGHT
        button_fg = DARK_TEXT if app._dark_mode else NAVY
        for hr, btn in hour_buttons.items():
            is_sel = hr == h
            btn.configure(
                bg=BLUE if is_sel else button_bg,
                fg=WHITE if is_sel else button_fg,
            )
        sync_preview()

    for h in range(24):
        r, c = divmod(h, 6)
        is_sel = h == selected["hour"]
        btn = tk.Button(
            hour_grid, text=f"{h:02d}", width=4, font=(FONT, 9, "bold"),
            relief="flat", bd=0, cursor="hand2", pady=4,
            highlightthickness=1, highlightbackground=BUTTON_BORDER,
            highlightcolor=BUTTON_BORDER,
            bg=BLUE if is_sel else SLATE_LIGHT,
            fg=WHITE if is_sel else NAVY,
            activebackground=HOVER_LIGHT,
            command=lambda hr=h: pick_hour(hr),
        )
        btn.grid(row=r, column=c, padx=2, pady=2)
        hour_buttons[h] = btn

    tk.Label(content, text="MENIT", font=(FONT, 8, "bold"),
             bg=WHITE, fg=MUTED).pack(anchor="w", pady=(0, 4))
    min_grid = tk.Frame(content, bg=WHITE)
    min_grid.pack(fill="x", pady=(0, 12))
    min_buttons = {}

    def pick_minute(m):
        selected["minute"] = m
        button_bg = DARK_SURFACE if app._dark_mode else SLATE_LIGHT
        button_fg = DARK_TEXT if app._dark_mode else NAVY
        for mn, btn in min_buttons.items():
            is_sel = mn == m
            btn.configure(
                bg=BLUE if is_sel else button_bg,
                fg=WHITE if is_sel else button_fg,
            )
        sync_preview()

    for idx, m in enumerate(range(0, 60, 5)):
        r, c = divmod(idx, 6)
        is_sel = m == selected["minute"]
        btn = tk.Button(
            min_grid, text=f"{m:02d}", width=4, font=(FONT, 9, "bold"),
            relief="flat", bd=0, cursor="hand2", pady=4,
            highlightthickness=1, highlightbackground=BUTTON_BORDER,
            highlightcolor=BUTTON_BORDER,
            bg=BLUE if is_sel else SLATE_LIGHT,
            fg=WHITE if is_sel else NAVY,
            activebackground=HOVER_LIGHT,
            command=lambda mn=m: pick_minute(mn),
        )
        btn.grid(row=r, column=c, padx=2, pady=2)
        min_buttons[m] = btn

    make_rounded_button(
        content, "Selesai", close,
        bg=BLUE, fg=WHITE, hover_bg=BLUE_HOVER, parent_bg=WHITE,
        width=120, height=34, radius=10,
    ).pack(anchor="e")

    popup.update_idletasks()
    px = parent.winfo_rootx() + (parent.winfo_width() - popup.winfo_width()) // 2
    py = parent.winfo_rooty() + (parent.winfo_height() - popup.winfo_height()) // 2
    popup.geometry(f"+{max(px, 0)}+{max(py, 0)}")
    if app._dark_mode:
        apply_widget_theme(popup, dark=True)


def build_task_page(parent, app):
    page = tk.Frame(parent, bg=BG)
    page.columnconfigure(0, weight=1)
    page.rowconfigure(2, weight=1)

    top_bar = tk.Frame(page, bg=BG)
    top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 14))
    top_bar.columnconfigure(0, weight=1)
    page_header(top_bar, "Daftar tugas", "Cari, filter, dan kelola tugasmu.").grid(
        row=0, column=0, sticky="w")
    top_actions = tk.Frame(top_bar, bg=BG)
    top_actions.grid(row=0, column=1, sticky="e")
    make_rounded_button(
        top_actions, "⇩  Ekspor CSV", app.export_tasks_csv,
        bg=SLATE_LIGHT, fg=NAVY, hover_bg=HOVER_LIGHT, parent_bg=BG,
        width=120, height=36, radius=10, font=(FONT, 9, "bold"),
        hover_enabled=False,
    ).pack(side="left", padx=(0, 8))
    make_rounded_button(
        top_actions, "✓  Bersihkan", app.clear_completed_tasks,
        bg=SLATE_LIGHT, fg=NAVY, hover_bg=HOVER_LIGHT, parent_bg=BG,
        width=124, height=36, radius=10, font=(FONT, 9, "bold"),
        hover_enabled=False,
    ).pack(side="left", padx=(0, 8))
    make_rounded_button(
        top_actions, "+  Tugas baru", app.add_task,
        bg=BLUE, fg=WHITE, hover_bg=BLUE_HOVER, parent_bg=BG,
        width=122, height=36, radius=10, font=(FONT, 9, "bold"),
        hover_enabled=False,
    ).pack(side="left")

    bar = make_card(page)
    bar.grid(row=1, column=0, sticky="ew")
    inner = tk.Frame(bar, bg=WHITE)
    inner.pack(fill="x", padx=14, pady=12)
    inner.columnconfigure(0, weight=1)

    app.search_filter_var = tk.StringVar()
    app.status_filter_var = tk.StringVar(value="Semua")
    app.priority_filter_var = tk.StringVar(value="Semua")
    app.subject_filter_var = tk.StringVar(value="Semua")

    app.search_entry = ttk.Entry(inner, textvariable=app.search_filter_var, width=22)
    app.subject_filter_combo = ttk.Combobox(
        inner, textvariable=app.subject_filter_var,
        values=["Semua"], state="readonly", width=12,
    )
    fields = (
        ("CARI TUGAS", app.search_entry),
        ("KATEGORI", app.subject_filter_combo),
        ("STATUS", ttk.Combobox(
            inner, textvariable=app.status_filter_var,
            values=["Semua", "Belum selesai", "Selesai"],
            state="readonly", width=13,
        )),
        ("PRIORITAS", ttk.Combobox(
            inner, textvariable=app.priority_filter_var,
            values=[
                "Semua",
                *(PRIORITY_LABELS[priority] for priority in PRIORITIES),
            ],
            state="readonly", width=11,
        )),
    )
    for column, (field_label, widget) in enumerate(fields):
        tk.Label(inner, text=field_label, bg=WHITE, fg=MUTED,
                 font=(FONT, 8, "bold")).grid(
                     row=0, column=column, sticky="w", pady=(0, 5), padx=(0, 10))
        widget.grid(row=1, column=column, sticky="ew" if column == 0 else "w",
                    padx=(0, 10))

    app.reset_filters_button = make_rounded_button(
        inner, "↺  Reset", app.reset_filters,
        bg=SLATE_LIGHT, fg=NAVY, hover_bg=HOVER_LIGHT, parent_bg=WHITE,
        width=92, height=34, radius=9, font=(FONT, 8, "bold"),
        hover_enabled=False,
    )
    app.reset_filters_button.grid(row=1, column=4, sticky="s", pady=2)

    for variable in (
        app.search_filter_var,
        app.subject_filter_var,
        app.status_filter_var,
        app.priority_filter_var,
    ):
        variable.trace_add("write", lambda *_args: app._refresh_tasks())

    card = make_card(page)
    card.grid(row=2, column=0, sticky="nsew", pady=(10, 0))
    card.columnconfigure(0, weight=1)
    card.rowconfigure(1, weight=1)
    tk.Label(card, text="Daftar tugas tersimpan", bg=WHITE, fg=NAVY,
             font=(FONT, 13, "bold")).grid(
                 row=0, column=0, sticky="w", padx=14, pady=(12, 0))
    app.task_count_label = tk.Label(
        card, text="", bg=BLUE_LIGHT, fg=BLUE, font=(FONT, 8, "bold"),
        padx=9, pady=4,
    )
    app.task_count_label.grid(
        row=0, column=1, sticky="e", padx=14, pady=(12, 0))
    columns = [
        ("title", "Judul"), ("subject", "Kategori"),
        ("deadline", "Tenggat"), ("priority", "Prioritas"), ("status", "Status"),
        ("alert", "Penanda"),
    ]
    table_frame, app.task_tree = make_tree(
        card, columns, [180, 95, 118, 75, 95, 80], height=10)
    table_frame.grid(
        row=1, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)
    app.task_tree.configure(style="TaskList.Treeview")
    for priority, color in PRIORITY_COLORS.items():
        app.task_tree.tag_configure(f"p_{priority}", foreground=color)
    app.task_tree.bind("<Double-1>", lambda _event: app.view_selected_task())
    app.task_tree.bind("<Delete>", lambda _event: app.delete_selected_task())

    buttons = tk.Frame(page, bg=BG)
    buttons.grid(row=3, column=0, sticky="ew", pady=(10, 0))
    actions = (
        ("+  Tambah", BLUE, BLUE_HOVER, WHITE, 94, app.add_task),
        ("✎  Ubah", NAVY, "#1E3A5F", WHITE, 86, app.edit_selected_task),
        ("◉  Lihat", SLATE_LIGHT, HOVER_LIGHT, NAVY, 86, app.view_selected_task),
        ("✓  Selesai", GREEN, "#059669", WHITE, 100, app.complete_selected_task),
        ("↶  Buka lagi", SLATE_LIGHT, HOVER_LIGHT, NAVY, 106, app.reopen_selected_task),
        ("🗑  Hapus", RED, "#BE123C", WHITE, 92, app.delete_selected_task),
    )
    for text, color, hover, foreground, width, command in actions:
        make_rounded_button(
            buttons, text, command, bg=color, fg=foreground, hover_bg=hover,
            parent_bg=BG, width=width, height=36, radius=10,
            font=(FONT, 8, "bold"),
            hover_enabled=False,
        ).pack(side="left", padx=(0, 7))
    return page


def build_task_form_window(parent, app):
    window = tk.Toplevel(parent)
    window.title("Tambah tugas")
    window.geometry("580x560")
    window.minsize(540, 520)
    window.resizable(False, False)
    window.configure(bg=BG)
    window.columnconfigure(0, weight=1)
    window.rowconfigure(1, weight=1)

    app.form_title_label = tk.Label(
        window, text="Tambah tugas", font=(FONT, 19, "bold"), bg=BG, fg=NAVY)
    app.form_title_label.grid(
        row=0, column=0, sticky="w", padx=20, pady=(16, 10))
    card = make_card(window)
    card.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 18))
    card.columnconfigure(1, weight=1)

    app.title_var = tk.StringVar()
    app.subject_var = tk.StringVar()
    app.date_var = tk.StringVar()
    app.time_var = tk.StringVar()
    app.form_priority_var = tk.StringVar(value=PRIORITY_LABELS["Medium"])
    app.date_value = None
    app._date_picker_window = None
    app._time_picker_window = None

    def add_row(row, label, widget):
        tk.Label(card, text=label, bg=WHITE, fg=TEXT, font=(FONT, 10, "bold")).grid(
            row=row, column=0, sticky="nw", padx=(20, 12), pady=7)
        widget.grid(row=row, column=1, sticky="ew", padx=(0, 20), pady=7)

    app.title_entry = ttk.Entry(card, textvariable=app.title_var)
    add_row(0, "Judul *", app.title_entry)
    app.description_text = tk.Text(
        card, height=4, font=(FONT, 10), relief="solid", borderwidth=1,
        highlightthickness=1, highlightbackground=BORDER,
    )
    add_row(1, "Deskripsi", app.description_text)

    app.subject_form_combo = ttk.Combobox(
        card, textvariable=app.subject_var, values=app.manager.subjects(),
        state="readonly",
    )
    add_row(2, "Kategori", app.subject_form_combo)

    date_container = tk.Frame(card, bg=WHITE)
    date_container.columnconfigure(0, weight=1)
    date_field = tk.Frame(date_container, bg=WHITE)
    date_field.grid(row=0, column=0, sticky="ew")
    date_field.columnconfigure(0, weight=1)
    app.date_entry = ttk.Entry(
        date_field, textvariable=app.date_var, state="readonly")
    app.date_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
    app.date_picker_button = ttk.Button(
        date_field, text="Pilih tanggal", style="Ghost.TButton",
        command=lambda: _open_date_picker(app._form_window, app),
    )
    app.date_picker_button.grid(row=0, column=1, sticky="e")

    date_presets = tk.Frame(date_container, bg=WHITE)
    date_presets.grid(row=1, column=0, sticky="w", pady=(5, 0))

    def set_preset_date(days_offset):
        chosen = date.today() + timedelta(days=days_offset)
        app.date_value = chosen
        app.date_var.set(chosen.isoformat())

    for label_text, offset in (("Hari ini", 0), ("Besok", 1), ("+7 hari", 7)):
        ttk.Button(
            date_presets, text=label_text, style="SmallGhost.TButton",
            command=lambda d=offset: set_preset_date(d),
        ).pack(side="left", padx=(0, 6))
    add_row(3, "Tanggal *", date_container)

    time_container = tk.Frame(card, bg=WHITE)
    time_container.columnconfigure(0, weight=1)
    time_top = tk.Frame(time_container, bg=WHITE)
    time_top.grid(row=0, column=0, sticky="ew")
    time_top.columnconfigure(0, weight=1)
    ttk.Entry(time_top, textvariable=app.time_var).grid(
        row=0, column=0, sticky="ew", padx=(0, 8))
    app.time_picker_button = ttk.Button(
        time_top, text="Pilih jam", style="Ghost.TButton",
        command=lambda: _open_time_picker(app._form_window, app),
    )
    app.time_picker_button.grid(row=0, column=1, sticky="e")
    time_presets = tk.Frame(time_container, bg=WHITE)
    time_presets.grid(row=1, column=0, sticky="w", pady=(5, 0))
    for preset_time in ("09:00", "12:00", "17:00", "23:59"):
        ttk.Button(
            time_presets, text=preset_time, style="SmallGhost.TButton",
            command=lambda t=preset_time: app.time_var.set(t),
        ).pack(side="left", padx=(0, 6))
    add_row(4, "Jam (HH:MM) *", time_container)

    add_row(5, "Prioritas *", ttk.Combobox(
        card,
        textvariable=app.form_priority_var,
        values=[PRIORITY_LABELS[priority] for priority in PRIORITIES],
        state="readonly",
    ))

    buttons = tk.Frame(card, bg=WHITE)
    buttons.grid(row=6, column=1, sticky="w", pady=16)
    ttk.Button(buttons, text="✓  Simpan", style="Primary.TButton", command=app.save_task).pack(
        side="left", padx=(0, 8))
    ttk.Button(buttons, text="×  Batal", style="Ghost.TButton", command=app.cancel_form).pack(
        side="left")
    window.bind("<Escape>", lambda _event: app.cancel_form())
    return window


def build_task_detail_window(parent, app, task):
    window = tk.Toplevel(parent)
    window.title(f"Detail Tugas #{task.task_id}")
    window.geometry("500x410")
    window.resizable(False, False)
    window.configure(bg=BG)
    window.transient(parent)

    card = make_card(window)
    card.pack(fill="both", expand=True, padx=18, pady=18)

    priority_bg_map = {"High": RED_LIGHT, "Medium": ORANGE_LIGHT, "Low": GREEN_LIGHT}
    accent_color = GREEN if task.is_completed() else PRIORITY_COLORS[task.priority]
    tk.Frame(card, bg=accent_color, height=5).pack(fill="x")

    body = tk.Frame(card, bg=WHITE, padx=22, pady=18)
    body.pack(fill="both", expand=True)

    badges = tk.Frame(body, bg=WHITE)
    badges.pack(fill="x", pady=(0, 10))
    make_badge(
        badges, f"Prioritas: {PRIORITY_LABELS[task.priority]}",
        priority_bg_map[task.priority], PRIORITY_COLORS[task.priority],
    ).pack(side="left", padx=(0, 6))
    make_badge(
        badges, STATUS_LABELS[task.status],
        GREEN_LIGHT if task.is_completed() else BLUE_LIGHT,
        GREEN if task.is_completed() else BLUE,
    ).pack(side="left", padx=(0, 6))
    make_badge(badges, task.subject, SLATE_LIGHT, NAVY).pack(side="left")

    tk.Label(
        body, text=task.title, font=(FONT, 17, "bold"), bg=WHITE, fg=NAVY,
        wraplength=420, justify="left",
    ).pack(anchor="w", pady=(2, 8))

    meta_text = (
        f"Tenggat : {task.deadline_text()}  ({task.time_left_text()})\n"
        f"Dibuat  : {task.created.strftime('%Y-%m-%d %H:%M')}"
    )
    tk.Label(
        body, text=meta_text, font=(FONT, 9), bg=WHITE, fg=MUTED, justify="left",
    ).pack(anchor="w", pady=(0, 12))

    desc_box = tk.Frame(body, bg=SLATE_LIGHT, padx=12, pady=10)
    desc_box.pack(fill="both", expand=True, pady=(0, 14))
    tk.Label(
        desc_box, text="DESKRIPSI", font=(FONT, 8, "bold"),
        bg=SLATE_LIGHT, fg=MUTED,
    ).pack(anchor="w")
    tk.Label(
        desc_box, text=task.description or "Tidak ada deskripsi tambahan.",
        font=(FONT, 10), bg=SLATE_LIGHT, fg=TEXT, wraplength=400, justify="left",
    ).pack(anchor="w", pady=(4, 0))

    actions = tk.Frame(body, bg=WHITE)
    actions.pack(fill="x")

    def toggle_status():
        window.destroy()
        if task.is_completed():
            app.manager.reopen_task(task.task_id)
        else:
            app._complete_task(task, f"Tugas '{task.title}' ditandai selesai.")

    def edit_this():
        window.destroy()
        app.open_form(task)

    ttk.Button(
        actions,
        text="↶  Buka kembali" if task.is_completed() else "✓  Tandai selesai",
        style="Ghost.TButton" if task.is_completed() else "Success.TButton",
        command=toggle_status,
    ).pack(side="left", padx=(0, 8))
    ttk.Button(
        actions, text="✎  Ubah", style="Navy.TButton", command=edit_this,
    ).pack(side="left", padx=(0, 8))
    ttk.Button(
        actions, text="×  Tutup", style="Ghost.TButton", command=window.destroy,
    ).pack(side="right")

    window.bind("<Escape>", lambda _event: window.destroy())
    window.update_idletasks()
    x = parent.winfo_rootx() + (parent.winfo_width() - window.winfo_width()) // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - window.winfo_height()) // 2
    window.geometry(f"+{max(x, 0)}+{max(y, 0)}")
    window.grab_set()
    return window
