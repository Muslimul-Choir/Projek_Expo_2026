# Smart To-Do

Aplikasi desktop modern untuk mengatur tugas pribadi, pekerjaan, rumah, keuangan, dan kegiatan lainnya (Python + Tkinter). Tanpa database dan tanpa login — aplikasi langsung membuka ringkasan dengan tampilan **glossy premium**, mode gelap/terang, serta animasi interaktif.

> **Made by [ruchels](https://github.com/ruchels)**

## Menjalankan
```
python main.py
```
Butuh Python 3.10+ (Tkinter sudah termasuk di installer Windows). Tidak ada library tambahan.
Saat pertama dijalankan, 5 tugas contoh dimuat. Data disimpan otomatis di `data/tasks.json`. Jika ditemukan `tasks.json` lama di folder utama, isinya disalin ke lokasi baru dan file lama dibiarkan sebagai cadangan.
Python membuat folder `__pycache__` dan file `.pyc` secara otomatis sebagai cache bytecode; keduanya bukan source code, aman dihapus, dan diabaikan Git.

## Fitur Utama
- **UI Glossy Premium & Animasi**: Tombol pill dengan garis tepi kontras agar jelas pada mode terang maupun gelap, efek hover halus, notifikasi toast mengambang (*slide-in/out*), animasi konfeti saat tugas selesai, serta progres ring (*donut chart*) beranimasi.
- **Mode Gelap & Terang (*Dark / Light Mode*)**: Beralih tema secara instan melalui tombol di sidebar.
- **Dashboard & Tambah Cepat (Quick Add)**: Ringkasan statistik, progres penyelesaian, kalender tenggat interaktif, serta input tugas cepat dengan kategori yang dapat dikelola dan pilihan jam lengkap 00.00–23.00.
- **Pengelolaan Jenis Tugas**: Tambah, ubah nama, dan hapus kategori dari halaman khusus. Kategori disimpan di `data/tasks.json`; nama baru memperbarui tugas terkait dan kategori yang masih dipakai tidak dapat dihapus.
- **Daftar Tugas & Manajemen Lengkap**: Pencarian kata kunci, filter kategori/status/prioritas, modal detail tugas, buka kembali tugas selesai, bersihkan tugas selesai, serta ekspor ke CSV.
- **Form Tugas dengan Pemilih Tanggal & Jam**: Popup kalender (*Pilih tanggal*) dan pemilih jam interaktif (*Pilih jam* 00–23 & menit kelipatan 5) beserta tombol preset cepat.
- **Mode Fokus & Timer Pomodoro**: Rekomendasi tugas prioritas berikutnya, daftar antrean tugas, dan timer Pomodoro melingkar (*25m Fokus*, *15m Cepat*, *5m Rehat*).
- **Pengingat Otomatis**: Pemeriksaan berkala setiap 30 detik dengan daftar tugas mendekati tenggat dan terlambat, plus pintasan keyboard (`Ctrl+N`, `Ctrl+F`, `F5`).

## Alur Aplikasi
1. `main.py` membuat `SmartTodoApp`; aplikasi memuat `data/tasks.json` atau data contoh.
2. Halaman GUI membaca dan menampilkan tugas serta jenis tugas melalui `TaskManager`.
3. Saat tugas disimpan, `validate_task_form()` memeriksa input. `TaskManager` memperbarui data, menyimpannya ke JSON, lalu memberi tahu halaman untuk diperbarui.
4. Pengingat diperiksa berkala. `ReminderManager` hanya mengirim alert baru dan tidak mengulang alert untuk tugas dengan tenggat yang sama.

## Struktur
- `models/task.py` — `BaseTask` (parent) dan `Task` (child, override `describe()`).
- `core/task_manager.py` — CRUD tugas dan jenis tugas, statistik, tenggat, mode fokus, **pencarian ID rekursif** (`_binary_search`).
- `core/reminder_manager.py` — cek tenggat dan mencegah popup berulang.
- `gui/application.py` — pengendali aplikasi, navigasi, timer Pomodoro, tema, dan pengingat berkala.
- `gui/animations.py` — helper animasi Canvas, tombol pill glossy, toast notification, dan konfeti.
- `gui/` — pembangun halaman ringkasan, daftar tugas, jenis tugas, fokus, dan pengingat; kalender dan tema; halaman bukan class.
- `utils/validators.py` — validasi input form dan ID tugas.
- `main.py` — titik masuk aplikasi.
- `data/tasks.json` — penyimpanan tugas lokal.
- `tests/` — pengujian logika inti dan alur GUI.

Aplikasi memiliki tepat **5 class inti**: `BaseTask`, `Task`, `TaskManager`,
`ReminderManager`, dan `SmartTodoApp`. State internal memakai atribut berawalan
`_` dan diakses lewat property bila diperlukan; tidak ada class tambahan untuk
halaman GUI. Class yang hanya dipakai oleh test tidak termasuk hitungan class aplikasi.

## Pembagian Role
| Role | File utama |
|------|-----------|
| 01 Core Logic | `core/task_manager.py` |
| 02 OOP Design | `models/task.py`, `core/reminder_manager.py` |
| 03 GUI | `gui/*`, `main.py` |
| 04 Testing | `utils/validators.py`, `tests/` |
| 05 Design & Docs | `docs/*`, `README.md` |

## Pengujian
```
python -m unittest discover -s tests -p "test_core.py" -v
python -m unittest tests.test_gui_smoke -v
```
Test GUI membuka jendela nyata dan menekan tombol lewat kode (messagebox di-mock).
