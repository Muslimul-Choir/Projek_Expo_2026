"""Widget builder untuk halaman fokus dan timer Pomodoro melingkar."""
import tkinter as tk
from tkinter import ttk

from gui.animations import make_rounded_button
from gui.theme import (
    BG, WHITE, NAVY, BLUE, BLUE_HOVER, BLUE_ACCENT, BLUE_LIGHT, GREEN,
    MUTED, TEXT, SLATE_LIGHT, HOVER_LIGHT, FONT, make_card, page_header,
)


def build_focus_page(parent, app):
    page = tk.Frame(parent, bg=BG)
    page.columnconfigure(0, weight=3, uniform="focus")
    page.columnconfigure(1, weight=2, uniform="focus")
    page.rowconfigure(1, weight=1)

    page_header(
        page, "Mode fokus",
        "Selesaikan satu tugas prioritas dengan timer bebas distraksi",
    ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 14))

    left_col = tk.Frame(page, bg=BG)
    left_col.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
    left_col.columnconfigure(0, weight=1)

    card = make_card(left_col)
    card.grid(row=0, column=0, sticky="new")
    tk.Frame(card, bg=BLUE_ACCENT, height=6).pack(fill="x")
    body = tk.Frame(card, bg=WHITE)
    body.pack(fill="x", padx=28, pady=24)
    tk.Label(
        body, text="TUGAS PRIORITAS SAAT INI", font=(FONT, 9, "bold"),
        bg=BLUE_LIGHT, fg=BLUE, padx=8, pady=3,
    ).pack(anchor="w", pady=(0, 8))

    app.focus_done_icon = tk.Canvas(
        body, width=30, height=30, bg=WHITE, highlightthickness=0)
    app.focus_done_icon.create_oval(3, 3, 27, 27, fill=GREEN, outline="")
    app.focus_done_icon.create_line(9, 15, 13, 19, 21, 10, fill=WHITE, width=2)

    app.focus_title_label = tk.Label(
        body, text="", font=(FONT, 21, "bold"), bg=WHITE,
        fg=NAVY, wraplength=480, justify="left")
    app.focus_title_label.pack(anchor="w", pady=(4, 8))
    app.focus_info_label = tk.Label(
        body, text="", font=(FONT, 10), bg=WHITE, fg=TEXT,
        wraplength=480, justify="left")
    app.focus_info_label.pack(anchor="w")
    app.focus_priority_label = tk.Label(
        body, text="", font=(FONT, 11, "bold"), bg=WHITE)
    app.focus_priority_label.pack(anchor="w", pady=(10, 0))
    app.focus_time_left_label = tk.Label(
        body, text="", font=(FONT, 12, "bold"), bg=WHITE, fg=NAVY)
    app.focus_time_left_label.pack(anchor="w", pady=(6, 18))

    action_row = tk.Frame(body, bg=WHITE)
    action_row.pack(anchor="w")
    app.focus_button = ttk.Button(
        action_row, text="✓ Tandai selesai", style="Success.TButton",
        command=app.complete_focus_task,
    )
    app.focus_button.pack(side="left", padx=(0, 8))

    queue_card = make_card(left_col)
    queue_card.grid(row=1, column=0, sticky="new", pady=(12, 0))
    queue_body = tk.Frame(queue_card, bg=WHITE, padx=22, pady=16)
    queue_body.pack(fill="x")
    tk.Label(
        queue_body, text="Antrean berikutnya", font=(FONT, 11, "bold"),
        bg=WHITE, fg=NAVY,
    ).pack(anchor="w", pady=(0, 6))
    app.focus_queue_label = tk.Label(
        queue_body, text="-", font=(FONT, 9), bg=WHITE, fg=MUTED,
        justify="left", wraplength=480,
    )
    app.focus_queue_label.pack(anchor="w")

    right_col = tk.Frame(page, bg=BG)
    right_col.grid(row=1, column=1, sticky="nsew", padx=(10, 0))
    right_col.columnconfigure(0, weight=1)

    timer_card = make_card(right_col)
    timer_card.grid(row=0, column=0, sticky="new")
    tk.Frame(timer_card, bg=NAVY, height=6).pack(fill="x")
    timer_body = tk.Frame(timer_card, bg=WHITE, padx=24, pady=22)
    timer_body.pack(fill="x")

    tk.Label(
        timer_body, text="TIMER POMODORO", font=(FONT, 9, "bold"),
        bg=SLATE_LIGHT, fg=NAVY, padx=8, pady=3,
    ).pack(anchor="center")
    app.pomodoro_mode_label = tk.Label(
        timer_body, text="Sesi Fokus (25 menit)", font=(FONT, 10),
        bg=WHITE, fg=MUTED,
    )
    app.pomodoro_mode_label.pack(anchor="center", pady=(10, 8))

    app.pomodoro_ring_canvas = tk.Canvas(
        timer_body, width=186, height=186, bg=WHITE, highlightthickness=0,
    )
    app.pomodoro_ring_canvas.pack(anchor="center", pady=(0, 12))

    app.pomodoro_time_label = tk.Label(
        timer_body, text="25:00", font=(FONT, 11, "bold"),
        bg=WHITE, fg=MUTED,
    )
    app.pomodoro_time_label.pack_forget()

    preset_row = tk.Frame(timer_body, bg=WHITE)
    preset_row.pack(anchor="center", pady=(0, 14))
    for label_text, minutes, mode_name in (
        ("25m Fokus", 25, "Sesi Fokus (25 menit)"),
        ("15m Cepat", 15, "Sesi Cepat (15 menit)"),
        ("5m Rehat", 5, "Waktu Istirahat (5 menit)"),
    ):
        make_rounded_button(
            preset_row, label_text,
            lambda m=minutes, n=mode_name: app.set_pomodoro_duration(m, n),
            bg=SLATE_LIGHT, fg=NAVY, hover_bg=HOVER_LIGHT, parent_bg=WHITE,
            width=82, height=30, radius=9, font=(FONT, 8, "bold"),
        ).pack(side="left", padx=3)

    ctrl_row = tk.Frame(timer_body, bg=WHITE)
    ctrl_row.pack(anchor="center")
    app.pomodoro_toggle_button = ttk.Button(
        ctrl_row, text="Mulai", style="Primary.TButton",
        command=app.toggle_pomodoro,
    )
    app.pomodoro_toggle_button.pack(side="left", padx=(0, 8))
    make_rounded_button(
        ctrl_row, "Reset", app.reset_pomodoro,
        bg=SLATE_LIGHT, fg=NAVY, hover_bg=HOVER_LIGHT, parent_bg=WHITE,
        width=84, height=35, radius=10, font=(FONT, 10, "bold"),
    ).pack(side="left")

    tk.Label(
        page,
        text="Urutan rekomendasi: belum selesai, tenggat terdekat, lalu prioritas tertinggi.",
        font=(FONT, 9), bg=BG, fg=MUTED,
    ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))
    return page
