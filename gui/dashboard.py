"""Halaman Ringkasan (Dashboard): statistik dan daftar tugas mendatang."""
import tkinter as tk  # Modul GUI standar Python

from gui.theme import (  # Impor warna, font, dan helper komponen UI bersama
    BG, BLUE, BLUE_ACCENT, BLUE_LIGHT, FONT, NAVY, TEXT, WHITE,
    make_card, make_tree, page_header,
)

STAT_CARDS = (  # Konfigurasi 4 kartu statistik: (kunci_statistik, judul_kartu, warna_latar, warna_garis)
    ("due_today", "Hari ini", BLUE_LIGHT, BLUE),
    ("due_soon", "Segera", "#F2F7FF", BLUE_ACCENT),
    ("completed", "Selesai", "#E7F0FF", BLUE),
    ("total", "Semua tugas", "#F2F7FF", BLUE_ACCENT),
)


def build_dashboard(parent, app):
    page = tk.Frame(parent, bg=BG)  # Buat frame utama untuk halaman Ringkasan
    page.columnconfigure(0, weight=1)  # Izinkan kolom 0 melebar mengikuti ukuran jendela
    page.rowconfigure(2, weight=1)  # Izinkan baris 2 (tabel tugas mendatang) memanjang ke bawah

    page_header(page, "Ringkasan aktivitasmu", "Pantau tenggat dan progres tugasmu di satu tempat").grid(
        row=0, column=0, sticky="w", pady=(0, 14))  # Tampilkan judul & subjudul di baris 0

    stats_row = tk.Frame(page, bg=BG)  # Buat wadah horizontal untuk 4 kartu statistik
    stats_row.grid(row=1, column=0, sticky="ew", pady=(0, 14))  # Tempatkan di baris 1 dan penuhi lebar layar
    stats_row.columnconfigure((0, 1, 2, 3), weight=1, uniform="stats")  # Bagi 4 kolom dengan lebar sama rata

    app._stat_labels = {}  # Simpan referensi label angka agar bisa diperbarui otomatis oleh SmartTodoApp
    for col, (key, title, tint, accent) in enumerate(STAT_CARDS):  # Ulangi untuk setiap kartu statistik
        card = tk.Frame(stats_row, bg=tint, padx=14, pady=12)  # Buat kotak kartu dengan warna latar masing-masing
        card.grid(row=0, column=col, sticky="nsew", padx=(0, 10) if col < 3 else 0)  # Beri jarak kanan kecuali kartu terakhir
        value_label = tk.Label(card, text="0", font=(FONT, 22, "bold"), bg=tint, fg=NAVY)  # Label angka besar (awal "0")
        value_label.pack(anchor="w")  # Rata kiri
        tk.Label(card, text=title, font=(FONT, 9), bg=tint, fg=TEXT).pack(anchor="w")  # Label keterangan kartu di bawah angka
        tk.Frame(card, bg=accent, height=3).pack(fill="x", pady=(8, 0))  # Garis aksen tipis di bagian bawah kartu
        app._stat_labels[key] = value_label  # Simpan label angka berdasarkan key ("due_today", "due_soon", dll.)

    upcoming = make_card(page)  # Buat kartu putih berbingkai untuk daftar tugas mendatang
    upcoming.grid(row=2, column=0, sticky="nsew")  # Tempatkan di baris 2 dan penuhi sisa ruang
    upcoming.columnconfigure(0, weight=1)  # Kolom tabel melebar penuh
    upcoming.rowconfigure(1, weight=1)  # Baris tabel memanjang penuh
    tk.Label(upcoming, text="Tugas mendatang", font=(FONT, 12, "bold"),
             bg=WHITE, fg=NAVY).grid(row=0, column=0, sticky="w", padx=14, pady=(12, 6))  # Judul tabel

    frame, app.upcoming_tree = make_tree(  # Buat tabel Treeview + scrollbar lewat helper make_tree
        upcoming, [("title", "Tugas"), ("subject", "Kategori"), ("deadline", "Tenggat")],
        [280, 160, 160], height=10)
    frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))  # Pasang tabel di dalam kartu
    app.upcoming_tree.bind("<Double-1>", lambda _e: _open_selected_task(app))  # Klik 2x baris tabel untuk lihat detail tugas
    return page  # Kembalikan frame halaman Ringkasan ke SmartTodoApp


def _open_selected_task(app):
    selected = app.upcoming_tree.selection()  # Ambil ID baris yang sedang dipilih di tabel
    if selected:  # Pastikan ada baris yang dipilih
        task = app.manager.find_by_id(int(selected[0]))  # Cari objek Task memakai TaskManager.find_by_id (binary search)
        if task is not None:  # Jika tugas ditemukan, tampilkan popup detail tugas
            app.view_task(task)
