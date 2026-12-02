"""Widget builder untuk pengelolaan jenis tugas."""
import tkinter as tk
from tkinter import ttk

from gui.animations import make_rounded_button
from gui.theme import (
    BG, WHITE, NAVY, BLUE, BLUE_HOVER, GREEN, RED, MUTED, FONT,
    BLUE_LIGHT, make_card, page_header,
)


def build_category_page(parent, app):
    page = tk.Frame(parent, bg=BG)
    page.columnconfigure(0, weight=1)
    page.rowconfigure(2, weight=1)

    page_header(
        page,
        "Jenis tugas",
        "Tambah, ubah nama, dan hapus kategori yang digunakan pada tugas.",
    ).grid(row=0, column=0, sticky="w", pady=(0, 14))

    editor = make_card(page)
    editor.grid(row=1, column=0, sticky="ew", pady=(0, 12))
    inner = tk.Frame(editor, bg=WHITE)
    inner.pack(fill="x", padx=18, pady=16)
    inner.columnconfigure(0, weight=1)

    tk.Label(
        inner, text="Tambah atau ubah jenis tugas",
        font=(FONT, 12, "bold"), bg=WHITE, fg=NAVY,
    ).grid(row=0, column=0, columnspan=4, sticky="w")
    tk.Label(
        inner, text="Pilih kategori dari daftar untuk mengubah atau menghapusnya.",
        font=(FONT, 9), bg=WHITE, fg=MUTED,
    ).grid(row=1, column=0, columnspan=4, sticky="w", pady=(2, 12))
    tk.Label(
        inner, text="NAMA JENIS TUGAS", font=(FONT, 8, "bold"),
        bg=WHITE, fg=MUTED,
    ).grid(row=2, column=0, columnspan=4, sticky="w", pady=(0, 5))
    app.category_name_var = tk.StringVar()
    app.category_name_entry = ttk.Entry(
        inner, textvariable=app.category_name_var,
    )
    app.category_name_entry.grid(
        row=3, column=0, sticky="ew", padx=(0, 10))
    make_rounded_button(
        inner, "+  Tambah", app.add_subject,
        bg=BLUE, fg=WHITE, hover_bg=BLUE_HOVER, parent_bg=WHITE,
        width=118, height=38, radius=10, font=(FONT, 9, "bold"),
    ).grid(row=3, column=1, padx=(0, 8))
    make_rounded_button(
        inner, "✎  Edit", app.rename_subject,
        bg=GREEN, fg=WHITE, hover_bg="#059669", parent_bg=WHITE,
        width=104, height=38, radius=10, font=(FONT, 9, "bold"),
    ).grid(row=3, column=2, padx=(0, 8))
    make_rounded_button(
        inner, "🗑  Hapus", app.delete_subject,
        bg=RED, fg=WHITE, hover_bg="#BE123C", parent_bg=WHITE,
        width=112, height=38, radius=10, font=(FONT, 9, "bold"),
    ).grid(row=3, column=3)

    card = make_card(page)
    card.grid(row=2, column=0, sticky="nsew")
    card.columnconfigure(0, weight=1)
    card.rowconfigure(2, weight=1)
    list_header = tk.Frame(card, bg=WHITE)
    list_header.grid(
        row=0, column=0, sticky="ew", padx=16, pady=(14, 10))
    list_header.columnconfigure(0, weight=1)
    tk.Label(
        list_header, text="Daftar jenis tugas", bg=WHITE, fg=NAVY,
        font=(FONT, 13, "bold"),
    ).grid(row=0, column=0, sticky="w")
    app.category_count_label = tk.Label(
        list_header, text="0 jenis", bg=BLUE_LIGHT, fg=BLUE,
        font=(FONT, 8, "bold"), padx=9, pady=4,
    )
    app.category_count_label.grid(row=0, column=1, sticky="e")
    tk.Label(
        card, text="Klik satu baris untuk memilih kategori.",
        bg=WHITE, fg=MUTED, font=(FONT, 9),
    ).grid(row=1, column=0, sticky="w", padx=16, pady=(0, 8))

    table_wrap = tk.Frame(card, bg=WHITE)
    table_wrap.grid(
        row=2, column=0, sticky="nsew", padx=12, pady=(0, 14))
    table_wrap.columnconfigure(0, weight=1)
    table_wrap.rowconfigure(0, weight=1)
    app.category_tree = ttk.Treeview(
        table_wrap, columns=("subject", "usage"), show="headings",
        selectmode="browse", height=8, style="Category.Treeview",
    )
    app.category_tree.heading("subject", text="JENIS TUGAS", anchor="w")
    app.category_tree.heading("usage", text="PENGGUNAAN", anchor="e")
    app.category_tree.column("subject", anchor="w", width=360, stretch=True)
    app.category_tree.column("usage", anchor="e", width=140, stretch=False)
    scrollbar = ttk.Scrollbar(
        table_wrap, orient="vertical", command=app.category_tree.yview,
    )
    app.category_tree.configure(yscrollcommand=scrollbar.set)
    app.category_tree.grid(row=0, column=0, sticky="nsew")
    scrollbar.grid(row=0, column=1, sticky="ns")
    app.category_tree.bind("<<TreeviewSelect>>", app.select_subject)
    app.category_tree.bind("<Double-1>", lambda _event: app.rename_subject())
    return page
