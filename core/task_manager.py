"""TaskManager: kelola daftar tugas (CRUD, cari, urutkan, statistik, Focus Mode, JSON)."""
import json  # Modul bawaan Python untuk membaca dan menulis file format JSON
import os  # Modul bawaan Python untuk mengelola folder dan jalur (path) file
from datetime import datetime, timedelta  # Untuk mengolah tanggal, jam, dan selisih waktu

from models.task import Task, PRIORITY_RANK  # Impor class Task dan peta bobot prioritas (High=0, Medium=1, Low=2)


class TaskManager:
    def __init__(self):
        self._tasks = []  # List penyimpan seluruh objek Task di memori
        self._next_id = 1  # Penghitung ID otomatis agar setiap tugas punya ID unik dan terus bertambah
        self._listeners = []  # Daftar fungsi callback (observer) yang dipanggil tiap data berubah

    def add_listener(self, callback):
        self._listeners.append(callback)  # Daftarkan fungsi (misalnya refresh GUI & simpan JSON)

    def _notify(self):
        for callback in self._listeners:  # Jalankan semua fungsi listener yang sudah terdaftar
            callback()

    # ---------- pencarian biner rekursif ----------
    @staticmethod
    def _binary_search(tasks, task_id, low, high):
        """Cari tugas berdasarkan ID secara rekursif (list selalu urut ID)."""
        if low > high:  # Base case: batas kiri melewati batas kanan, artinya ID tidak ditemukan
            return None
        mid = (low + high) // 2  # Ambil indeks tengah dari rentang pencarian saat ini
        mid_task = tasks[mid]  # Ambil objek Task pada posisi tengah tersebut
        if mid_task.task_id == task_id:  # Jika ID di tengah cocok dengan yang dicari, langsung kembalikan
            return mid_task
        if mid_task.task_id < task_id:  # Jika ID tengah lebih kecil, cari lagi di separuh kanan (rekursif)
            return TaskManager._binary_search(tasks, task_id, mid + 1, high)
        return TaskManager._binary_search(tasks, task_id, low, mid - 1)  # Jika lebih besar, cari di separuh kiri

    def find_by_id(self, task_id):
        return self._binary_search(self._tasks, task_id, 0, len(self._tasks) - 1)  # Mulai binary search dari indeks 0 sampai akhir

    # ---------- CRUD ----------
    @property
    def tasks(self):
        return list(self._tasks)  # Kembalikan salinan list agar list asli _tasks tidak diubah sembarangan dari luar

    def add_task(self, title, description, subject, deadline, priority):
        task = Task(self._next_id, title, description, subject, deadline, priority)  # Buat objek Task baru dengan ID saat ini
        self._next_id += 1  # Naikkan ID berikutnya untuk tugas selanjutnya
        self._tasks.append(task)  # Masukkan tugas baru ke dalam list _tasks
        self._notify()  # Beri tahu listener (otomatis simpan JSON dan perbarui tampilan GUI)
        return task  # Kembalikan objek tugas yang baru dibuat

    def _get_or_raise(self, task_id):
        task = self.find_by_id(task_id)  # Cari tugas menggunakan binary search rekursif
        if task is None:  # Jika tidak ditemukan, lempar error KeyError agar bisa ditangani try/except
            raise KeyError(f"Tugas dengan ID {task_id} tidak ditemukan.")
        return task  # Kembalikan objek tugas jika ditemukan

    def edit_task(self, task_id, title, description, subject, deadline, priority):
        task = self._get_or_raise(task_id)  # Ambil tugas berdasarkan ID (error jika tidak ada)
        task.title = title  # Perbarui judul (otomatis divalidasi oleh setter di Task)
        task.description = description  # Perbarui deskripsi
        task.subject = subject  # Perbarui kategori
        task.deadline = deadline  # Perbarui tenggat waktu
        task.priority = priority  # Perbarui prioritas
        self._notify()  # Simpan perubahan dan perbarui GUI
        return task

    def delete_task(self, task_id):
        self._tasks.remove(self._get_or_raise(task_id))  # Cari tugasnya lalu hapus dari list _tasks
        self._notify()  # Simpan perubahan dan perbarui GUI

    def complete_task(self, task_id):
        task = self._get_or_raise(task_id)  # Ambil tugas berdasarkan ID
        task.complete()  # Ubah status tugas menjadi "Completed"
        self._notify()  # Simpan perubahan dan perbarui GUI
        return task

    # ---------- urutkan, cari, dan filter ----------
    def sorted_by_deadline(self, tasks=None):
        items = self._tasks if tasks is None else tasks  # Pakai semua tugas jika parameter tasks tidak diisi
        return sorted(items, key=lambda t: (t.deadline, PRIORITY_RANK[t.priority]))  # Urutkan: tenggat terdekat dulu, lalu prioritas tertinggi

    def search(self, keyword="", status="All", priority="All"):
        kw = (keyword or "").strip().lower()  # Bersihkan spasi dan ubah kata kunci ke huruf kecil
        result = []  # Siapkan list kosong untuk menampung hasil pencarian
        for t in self._tasks:  # Periksa setiap tugas satu per satu
            if status != "All" and t.status != status:  # Lewati jika filter status tidak cocok
                continue
            if priority != "All" and t.priority != priority:  # Lewati jika filter prioritas tidak cocok
                continue
            if kw and kw not in t.title.lower() and kw not in t.subject.lower() and kw not in t.description.lower():
                continue  # Lewati jika kata kunci tidak ada di judul, kategori, maupun deskripsi
            result.append(t)  # Jika lolos semua filter, tambahkan ke hasil
        return self.sorted_by_deadline(result)  # Kembalikan hasil yang sudah diurutkan

    # ---------- deteksi deadline ----------
    def overdue_tasks(self, now=None):
        now = now or datetime.now()  # Gunakan waktu sekarang jika parameter now tidak diberikan
        return self.sorted_by_deadline([t for t in self._tasks if t.is_overdue(now)])  # Ambil tugas yang terlambat lalu urutkan

    def due_soon(self, now=None, hours=24):
        now = now or datetime.now()  # Gunakan waktu sekarang jika parameter now tidak diberikan
        return self.sorted_by_deadline([t for t in self._tasks if t.is_due_soon(now, hours)])  # Ambil tugas yang jatuh tempo dalam <= 24 jam

    def upcoming(self, now=None, limit=5):
        now = now or datetime.now()  # Gunakan waktu sekarang jika parameter now tidak diberikan
        items = [t for t in self._tasks if not t.is_completed() and t.deadline >= now]  # Filter tugas belum selesai yang tenggatnya belum lewat
        return self.sorted_by_deadline(items)[:limit]  # Urutkan dan batasi maksimal 5 tugas teratas

    # ---------- statistik ----------
    def statistics(self, now=None):
        now = now or datetime.now()  # Gunakan waktu sekarang sebagai patokan perhitungan
        pending = [t for t in self._tasks if not t.is_completed()]  # Kumpulkan semua tugas yang belum selesai
        return {
            "total": len(self._tasks),  # Jumlah seluruh tugas
            "completed": len(self._tasks) - len(pending),  # Jumlah tugas yang sudah selesai
            "pending": len(pending),  # Jumlah tugas yang belum selesai
            "overdue": sum(1 for t in pending if t.is_overdue(now)),  # Hitung tugas belum selesai yang sudah lewat tenggat
            "due_today": sum(1 for t in pending if t.is_due_today(now)),  # Hitung tugas belum selesai yang jatuh tempo hari ini
            "priority": {p: sum(1 for t in pending if t.priority == p) for p in PRIORITY_RANK},  # Hitung jumlah tugas per prioritas
        }

    # ---------- Focus Mode ----------
    def recommend_next(self):
        """Pilih 1 tugas belum selesai dengan tenggat terdekat & prioritas tertinggi."""
        pending = [t for t in self._tasks if not t.is_completed()]  # Ambil hanya tugas yang belum selesai
        if not pending:  # Jika semua tugas sudah selesai, tidak ada yang direkomendasikan
            return None
        return min(pending, key=lambda t: (t.deadline, PRIORITY_RANK[t.priority]))  # Pilih 1 tugas paling mendesak

    # ---------- simpan & muat JSON ----------
    def save_json(self, path):
        data = {
            "next_id": self._next_id,  # Simpan nilai _next_id agar ID tidak bentrok saat dimuat ulang
            "tasks": [t.to_dict() for t in self._tasks],  # Ubah setiap objek Task menjadi dictionary
        }
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)  # Buat folder tujuan jika belum ada
        with open(path, "w", encoding="utf-8") as file:  # Buka file untuk menulis data JSON
            json.dump(data, file, indent=2, ensure_ascii=False)  # Tulis dictionary ke file dengan format rapi

    def load_json(self, path):
        with open(path, "r", encoding="utf-8") as file:  # Buka file JSON untuk dibaca
            data = json.load(file)  # Ubah isi JSON menjadi dictionary Python
        tasks = sorted((Task.from_dict(d) for d in data["tasks"]), key=lambda t: t.task_id)  # Ubah tiap dict ke objek Task & urutkan berdasarkan ID
        self._tasks = tasks  # Simpan list tugas yang berhasil dimuat
        last_id = tasks[-1].task_id + 1 if tasks else 1  # Hitung ID aman berikutnya berdasarkan ID terbesar
        self._next_id = max(int(data.get("next_id", 1)), last_id)  # Pastikan _next_id tidak lebih kecil dari ID terakhir
        self._notify()  # Perbarui tampilan GUI setelah data dimuat

    def load_sample_data(self):
        now = datetime.now().replace(second=0, microsecond=0)  # Ambil waktu sekarang (detik & mikrodetik dinolkan)
        samples = [  # Daftar 5 tugas contoh awal jika file tasks.json belum tersedia
            ("Kirim proposal", "Periksa lampiran sebelum dikirim", "Pekerjaan", now + timedelta(hours=5), "High"),
            ("Belanja kebutuhan", "Beli kebutuhan mingguan", "Pribadi", now + timedelta(days=1), "Medium"),
            ("Periksa kendaraan", "Cek oli dan tekanan ban", "Rumah", now + timedelta(days=2), "Low"),
            ("Bayar tagihan internet", "Jatuh tempo pembayaran bulanan", "Keuangan", now + timedelta(days=3), "Medium"),
            ("Rencanakan akhir pekan", "Tentukan kegiatan dan jadwal", "Pribadi", now + timedelta(days=6), "Low"),
        ]
        for args in samples:  # Tambahkan masing-masing tugas contoh ke TaskManager
            self.add_task(*args)
