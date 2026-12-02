"""Pengendali aplikasi Smart To-Do."""
import csv
import os
import tkinter as tk
from calendar import monthrange
from datetime import datetime
from tkinter import filedialog, messagebox

from core.reminder_manager import ReminderManager
from core.task_manager import TaskManager
from gui.animations import launch_confetti, show_toast
from gui.category_page import build_category_page
from gui.constants import MONTHS_SHORT
from gui.dashboard import build_dashboard, render_calendar, render_progress_ring
from gui.focus_page import build_focus_page
from gui.reminder_page import build_reminder_page
from gui.sidebar import build_sidebar, set_active_sidebar_item, update_sidebar_badges
from gui.task_page import (
    build_task_detail_window, build_task_form_window, build_task_page,
)
from gui.theme import (
    BG, BLUE, BORDER, DARK_BG, DARK_CARD, DARK_TEXT, FONT,
    GREEN, MUTED, NAVY, PRIORITY_COLORS, PRIORITY_LABELS, STATUS_LABELS,
    WHITE, apply_widget_theme, setup_styles,
)
from utils.validators import ValidationError, validate_task_form, validate_task_id

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_DIR, "data")
DATA_FILE = os.path.join(DATA_DIR, "tasks.json")
LEGACY_DATA_FILE = os.path.join(PROJECT_DIR, "tasks.json")


class SmartTodoApp(tk.Tk):
    CHECK_INTERVAL_MS = 30_000

    def __init__(self):
        super().__init__()
        self.title("Smart To-Do | Pengelola Tugas")
        self.geometry("1180x740")
        self.minsize(960, 640)
        self.configure(bg=BG)
        setup_styles(self)

        self.manager = TaskManager()
        self._form_window = None
        self._detail_window = None
        self._date_picker_window = None
        self._time_picker_window = None
        self.date_value = None
        self.editing_id = None

        self._pomodoro_total_seconds = 25 * 60
        self._pomodoro_remaining_seconds = 25 * 60
        self._pomodoro_running = False
        self._pomodoro_after = None
        self._dark_mode = False

        self._load_data()
        self.reminder = ReminderManager(self.manager)
        self.manager.add_listener(self._on_data_changed)

        self._build_layout()
        self.pages = {
            "dashboard": build_dashboard(self.content, self),
            "tasks": build_task_page(self.content, self),
            "categories": build_category_page(self.content, self),
            "focus": build_focus_page(self.content, self),
            "reminder": build_reminder_page(self.content, self),
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self.bind("<Control-n>", lambda _event: self.add_task())
        self.bind("<Control-f>", lambda _event: self._focus_search())
        self.bind("<F5>", lambda _event: self.check_now())

        self.show_page("dashboard")
        self._render_pomodoro()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._closing = False
        self._reminder_after = self.after(1500, self._reminder_tick)

    def _load_data(self):
        try:
            if os.path.exists(DATA_FILE):
                self.manager.load_json(DATA_FILE)
            elif os.path.exists(LEGACY_DATA_FILE):
                self.manager.load_json(LEGACY_DATA_FILE)
                self._save_data()
            else:
                self.manager.load_sample_data()
        except (OSError, ValueError, TypeError, KeyError) as error:
            messagebox.showerror(
                "Gagal memuat data",
                f"File data tidak bisa dibaca ({error}). Memulai dari kosong.",
            )
            self.manager = TaskManager()

    def _save_data(self):
        try:
            self.manager.save_json(DATA_FILE)
        except OSError as error:
            messagebox.showerror("Gagal menyimpan", f"Data tidak bisa disimpan: {error}")

    def _on_data_changed(self):
        self._save_data()
        if hasattr(self, "pages"):
            self.refresh_all()

    def _on_close(self):
        self._closing = True
        self.cancel_form()
        if self._detail_window is not None:
            try:
                if self._detail_window.winfo_exists():
                    self._detail_window.destroy()
            except tk.TclError:
                pass
            self._detail_window = None
        for timer_attr in ("_reminder_after", "_pomodoro_after"):
            timer_id = getattr(self, timer_attr, None)
            if timer_id is not None:
                try:
                    self.after_cancel(timer_id)
                except tk.TclError:
                    pass
                setattr(self, timer_attr, None)
        self._save_data()
        try:
            self.destroy()
        except tk.TclError:
            pass

    def _build_layout(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        sidebar = build_sidebar(self, self)
        sidebar.grid(row=0, column=0, sticky="ns")

        self.content = tk.Frame(self, bg=BG)
        self.content.grid(row=0, column=1, sticky="nsew", padx=22, pady=20)
        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(0, weight=1)

    def show_page(self, page_name):
        self._refresh_page(page_name)
        self.pages[page_name].tkraise()
        set_active_sidebar_item(self, page_name)

    def _focus_search(self):
        self.show_page("tasks")
        if hasattr(self, "search_entry"):
            self.search_entry.focus_set()

    def quick_add_task(self):
        title = self.quick_title_var.get().strip()
        if not title:
            messagebox.showerror("Input tidak valid", "Judul tugas tidak boleh kosong.")
            return
        target_date = getattr(self, "_calendar_selected_date", datetime.now().date())
        try:
            validated = validate_task_form(
                title,
                "",
                self.quick_subject_var.get(),
                target_date,
                self.quick_time_var.get(),
                self.quick_priority_var.get(),
            )
            self.manager.add_task(**validated)
        except ValidationError as error:
            messagebox.showerror("Input tidak valid", str(error))
            return
        self.quick_title_var.set("")
        show_toast(self, f"Tugas '{title}' ditambahkan!", "success")

    def select_subject(self, _event=None):
        selected = self.category_tree.selection()
        if selected:
            subject = self.category_tree.item(selected[0], "values")[0]
            self.category_name_var.set(subject)

    def add_subject(self):
        try:
            self.manager.add_subject(self.category_name_var.get())
        except ValueError as error:
            messagebox.showerror("Jenis tugas tidak valid", str(error))
            return
        self.category_name_var.set("")
        show_toast(self, "Jenis tugas berhasil ditambahkan.", "success")

    def rename_subject(self):
        selected = self.category_tree.selection()
        if not selected:
            messagebox.showerror("Gagal", "Pilih jenis tugas yang ingin diubah.")
            return
        current_subject = self.category_tree.item(selected[0], "values")[0]
        try:
            self.manager.rename_subject(
                current_subject, self.category_name_var.get())
        except (KeyError, ValueError) as error:
            messagebox.showerror("Gagal mengubah jenis tugas", str(error))
            return
        self.category_name_var.set("")
        show_toast(self, "Jenis tugas berhasil diperbarui.", "success")

    def delete_subject(self):
        selected = self.category_tree.selection()
        if not selected:
            messagebox.showerror("Gagal", "Pilih jenis tugas yang ingin dihapus.")
            return
        subject = self.category_tree.item(selected[0], "values")[0]
        if not messagebox.askyesno(
            "Konfirmasi", f"Hapus jenis tugas '{subject}'?"
        ):
            return
        try:
            self.manager.delete_subject(subject)
        except (KeyError, ValueError) as error:
            messagebox.showerror("Gagal menghapus jenis tugas", str(error))
            return
        self.category_name_var.set("")
        show_toast(self, "Jenis tugas berhasil dihapus.", "success")

    def toggle_theme(self):
        self._dark_mode = not self._dark_mode
        setup_styles(self, dark=self._dark_mode)
        app_bg = DARK_BG if self._dark_mode else BG
        self.configure(bg=app_bg)
        self.content.configure(bg=app_bg)
        apply_widget_theme(self.content, dark=self._dark_mode)
        for window_attr in (
            "_form_window", "_detail_window",
            "_date_picker_window", "_time_picker_window",
        ):
            window = getattr(self, window_attr, None)
            if window is not None and window.winfo_exists():
                apply_widget_theme(window, dark=self._dark_mode)
        self.theme_toggle_btn.config(
            text="☀  Mode Terang" if self._dark_mode else "☾  Mode Gelap"
        )
        self.refresh_all()
        self._render_pomodoro()
        show_toast(
            self,
            "Mode Gelap diaktifkan" if self._dark_mode else "Mode Terang diaktifkan",
            "info",
        )

    def open_form(self, task=None):
        if self._form_window is None or not self._form_window.winfo_exists():
            self._form_window = build_task_form_window(self, self)
            apply_widget_theme(self._form_window, dark=self._dark_mode)
            self._form_window.transient(self)
            self._form_window.protocol("WM_DELETE_WINDOW", self.cancel_form)

        self.editing_id = task.task_id if task else None
        self._form_window.title("Ubah tugas" if task else "Tambah tugas")
        self.form_title_label.config(text="Ubah tugas" if task else "Tambah tugas")
        self.title_var.set(task.title if task else "")
        self.description_text.delete("1.0", "end")
        self.description_text.insert("1.0", task.description if task else "")
        self.subject_var.set(task.subject if task else "")
        self.date_value = task.deadline.date() if task else None
        self.date_var.set(self.date_value.isoformat() if self.date_value else "")
        self.time_var.set(task.deadline.strftime("%H:%M") if task else "23:59")
        self.form_priority_var.set(
            PRIORITY_LABELS[task.priority] if task else PRIORITY_LABELS["Medium"])
        self._form_window.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - self._form_window.winfo_width()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - self._form_window.winfo_height()) // 2
        self._form_window.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        self._form_window.lift()
        self._form_window.grab_set()
        self.title_entry.focus_set()

    def add_task(self):
        self.open_form()

    def save_task(self):
        try:
            date_value = self.date_value
            if date_value is None or self.date_var.get() != date_value.isoformat():
                date_value = self.date_var.get()
            validated_task_data = validate_task_form(
                self.title_var.get(),
                self.description_text.get("1.0", "end"),
                self.subject_var.get(),
                date_value,
                self.time_var.get(),
                self.form_priority_var.get(),
            )
            if self.editing_id is None:
                self.manager.add_task(**validated_task_data)
                success_message = "Tugas baru berhasil ditambahkan."
            else:
                self.manager.edit_task(self.editing_id, **validated_task_data)
                success_message = "Tugas berhasil diperbarui."
        except ValidationError as error:
            messagebox.showerror("Input tidak valid", str(error))
            return
        except KeyError as error:
            messagebox.showerror("Gagal", str(error))
            return
        show_toast(self, success_message, "success")
        self.cancel_form()

    def cancel_form(self):
        form_window, self._form_window = self._form_window, None
        self.editing_id = None
        self.date_value = None
        if self._date_picker_window is not None:
            self._date_picker_window.destroy()
            self._date_picker_window = None
        if self._time_picker_window is not None:
            self._time_picker_window.destroy()
            self._time_picker_window = None
        if form_window is None:
            return
        try:
            if form_window.winfo_exists():
                form_window.grab_release()
                form_window.destroy()
        except tk.TclError:
            pass

    def _selected_id(self):
        selected_rows = self.task_tree.selection()
        if not selected_rows:
            return None
        return validate_task_id(selected_rows[0])

    def _selected_task(self):
        try:
            task_id = self._selected_id()
            if task_id is None:
                raise ValidationError("Pilih salah satu tugas dulu di tabel.")
            task = self.manager.find_by_id(task_id)
            if task is None:
                raise ValidationError(f"Tugas dengan ID {task_id} tidak ditemukan.")
            return task
        except ValidationError as error:
            messagebox.showerror("Gagal", str(error))
            return None

    def edit_selected_task(self):
        task = self._selected_task()
        if task is not None:
            self.open_form(task)

    def view_selected_task(self):
        task = self._selected_task()
        if task is not None:
            self.view_task(task)

    def view_task(self, task):
        if self._detail_window is not None:
            try:
                if self._detail_window.winfo_exists():
                    self._detail_window.destroy()
            except tk.TclError:
                pass
        self._detail_window = build_task_detail_window(self, self, task)
        apply_widget_theme(self._detail_window, dark=self._dark_mode)

    def complete_selected_task(self):
        task = self._selected_task()
        if task is None:
            return
        if task.is_completed():
            messagebox.showinfo("Info", "Tugas ini sudah ditandai selesai.")
            return
        self._complete_task(task, f"Tugas '{task.title}' ditandai selesai.")

    def reopen_selected_task(self):
        task = self._selected_task()
        if task is None:
            return
        if not task.is_completed():
            messagebox.showinfo("Info", "Tugas ini masih berstatus belum selesai.")
            return
        self.manager.reopen_task(task.task_id)
        show_toast(self, f"Tugas '{task.title}' dibuka kembali.", "info")

    def _complete_task(self, task, success_message):
        try:
            self.manager.complete_task(task.task_id)
        except KeyError as error:
            messagebox.showerror("Gagal", f"Tidak bisa menyelesaikan tugas: {error}")
            return
        launch_confetti(self)
        show_toast(self, success_message, "success")

    def delete_selected_task(self):
        task = self._selected_task()
        if task is None or not messagebox.askyesno("Konfirmasi", f"Hapus tugas '{task.title}'?"):
            return
        try:
            self.manager.delete_task(task.task_id)
        except KeyError as error:
            messagebox.showerror("Gagal", f"Tidak bisa menghapus tugas: {error}")
            return
        messagebox.showinfo("Berhasil", "Tugas berhasil dihapus.")

    def clear_completed_tasks(self):
        completed_count = self.manager.statistics()["completed"]
        if completed_count == 0:
            messagebox.showinfo("Info", "Tidak ada tugas selesai untuk dibersihkan.")
            return
        if not messagebox.askyesno(
            "Konfirmasi",
            f"Hapus {completed_count} tugas yang sudah selesai?",
        ):
            return
        removed = self.manager.clear_completed()
        messagebox.showinfo("Berhasil", f"{removed} tugas selesai berhasil dibersihkan.")

    def export_tasks_csv(self):
        tasks = self.manager.sorted_by_deadline()
        if not tasks:
            messagebox.showinfo("Info", "Belum ada tugas untuk diekspor.")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile="smart_todo_tasks.csv",
            title="Ekspor daftar tugas ke CSV",
        )
        if not file_path:
            return
        try:
            with open(file_path, "w", newline="", encoding="utf-8-sig") as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(["ID", "Judul", "Deskripsi", "Kategori", "Tenggat", "Prioritas", "Status"])
                for task in tasks:
                    writer.writerow([
                        task.task_id, task.title, task.description, task.subject,
                        task.deadline_text(), PRIORITY_LABELS[task.priority],
                        STATUS_LABELS[task.status],
                    ])
            messagebox.showinfo("Berhasil", f"Daftar tugas diekspor ke:\n{file_path}")
        except OSError as error:
            messagebox.showerror("Gagal mengekspor", f"File tidak bisa disimpan: {error}")

    def reset_filters(self):
        self.search_filter_var.set("")
        self.subject_filter_var.set("Semua")
        self.status_filter_var.set("Semua")
        self.priority_filter_var.set("Semua")

    def refresh_all(self):
        for page_name in ("dashboard", "tasks", "categories", "focus", "reminder"):
            self._refresh_page(page_name)

    def _refresh_page(self, page_name):
        refreshers = {
            "dashboard": self._refresh_dashboard,
            "tasks": self._refresh_tasks,
            "categories": self._refresh_categories,
            "focus": self._refresh_focus,
            "reminder": self._refresh_reminders,
        }
        refreshers[page_name]()
        self._update_badges()

    def _refresh_categories(self):
        subjects = self.manager.subjects()
        for combo_name, variable_name in (
            ("quick_subject_combo", "quick_subject_var"),
            ("subject_form_combo", "subject_var"),
        ):
            combo = getattr(self, combo_name, None)
            variable = getattr(self, variable_name, None)
            if (
                combo is None
                or variable is None
                or not combo.winfo_exists()
            ):
                continue
            combo.configure(values=subjects)
            if variable.get() not in subjects:
                variable.set(subjects[0] if subjects else "")

        selected_subject = None
        if hasattr(self, "category_tree"):
            selected = self.category_tree.selection()
            if selected:
                selected_subject = self.category_tree.item(
                    selected[0], "values")[0]
            self.category_tree.delete(*self.category_tree.get_children())
            self.category_count_label.config(text=f"{len(subjects)} jenis")
            for index, subject in enumerate(subjects):
                item_id = str(index)
                usage_count = sum(
                    1 for task in self.manager.tasks
                    if task.subject == subject
                )
                usage_text = (
                    f"{usage_count} tugas"
                    if usage_count != 1
                    else "1 tugas"
                )
                self.category_tree.insert(
                    "", "end", iid=item_id, values=(subject, usage_text))
                if subject == selected_subject:
                    self.category_tree.selection_set(item_id)

    def _update_badges(self):
        stats = self.manager.statistics()
        alert_count = len(self.reminder.get_overdue()) + len(self.reminder.get_due_soon())
        update_sidebar_badges(self, stats["pending"], alert_count)

    def _refresh_dashboard(self):
        task_statistics = self.manager.statistics()
        task_statistics["due_soon"] = len(self.manager.due_soon(hours=24))
        for statistic_name, statistic_label in self._stat_labels.items():
            statistic_label.config(text=str(task_statistics[statistic_name]))

        render_progress_ring(
            self,
            task_statistics["completed"],
            task_statistics["total"],
            task_statistics["overdue"],
        )

        self.upcoming_tree.delete(*self.upcoming_tree.get_children())
        for task in self.manager.upcoming(limit=5):
            self.upcoming_tree.insert(
                "", "end", iid=str(task.task_id),
                values=(task.title, task.subject, task.deadline_text()),
            )
        render_calendar(self)
        self._refresh_calendar_tasks()

    def _change_calendar_month(self, month_offset):
        target_month_index = (
            self._calendar_displayed_month.month - 1 + month_offset)
        target_year = (
            self._calendar_displayed_month.year + target_month_index // 12)
        target_month = target_month_index % 12 + 1
        selected_day = min(
            self._calendar_selected_date.day,
            monthrange(target_year, target_month)[1],
        )
        self._calendar_displayed_month = self._calendar_displayed_month.replace(
            year=target_year, month=target_month, day=1)
        self._calendar_selected_date = self._calendar_selected_date.replace(
            year=target_year, month=target_month, day=selected_day)
        render_calendar(self)
        self._refresh_calendar_tasks()

    def _select_calendar_date(self, selected_date):
        self._calendar_selected_date = selected_date
        self._calendar_displayed_month = selected_date.replace(day=1)
        render_calendar(self)
        self._refresh_calendar_tasks()

    def _refresh_calendar_tasks(self):
        selected_date = self._calendar_selected_date
        section_title = (
            "Tugas hari ini"
            if selected_date == datetime.now().date()
            else f"Tugas {selected_date.day} {MONTHS_SHORT[selected_date.month - 1]}"
        )
        self._day_tasks_title_label.config(text=section_title)
        self.day_task_tree.delete(*self.day_task_tree.get_children())
        tasks_on_selected_date = [
            task for task in self.manager.tasks
            if task.deadline.date() == selected_date
        ]
        for task in self.manager.sorted_by_deadline(tasks_on_selected_date):
            self.day_task_tree.insert(
                "", "end", iid=str(task.task_id),
                values=(task.title, task.subject, task.deadline.strftime("%H:%M")),
                tags=("done",) if task.is_completed() else (),
            )
        self._day_tasks_empty_label.config(
            text="" if tasks_on_selected_date else "Tidak ada tugas pada tanggal ini.")

    def _refresh_tasks(self):
        if hasattr(self, "subject_filter_combo"):
            subject_options = ["Semua", *self.manager.subjects()]
            self.subject_filter_combo.configure(values=subject_options)
            if self.subject_filter_var.get() not in subject_options:
                self.subject_filter_var.set("Semua")

        selected_rows = self.task_tree.selection()
        selected_task_id = int(selected_rows[0]) if selected_rows else None
        self.task_tree.delete(*self.task_tree.get_children())
        status_filter = {
            "Semua": "All",
            "Belum selesai": "Pending",
            "Selesai": "Completed",
        }[self.status_filter_var.get()]
        priority_filter = {
            "Semua": "All",
            **{
                localized_priority: priority_name
                for priority_name, localized_priority in PRIORITY_LABELS.items()
            },
        }[self.priority_filter_var.get()]
        subject_filter = (
            "All" if self.subject_filter_var.get() == "Semua"
            else self.subject_filter_var.get()
        )
        tasks = self.manager.search(
            self.search_filter_var.get(),
            status_filter,
            priority_filter,
            subject_filter,
        )
        for task in tasks:
            alert = task.alert_label(hours=self.reminder.soon_hours)
            alert_text = "Terlambat" if alert == "Overdue" else alert
            task_tag = (
                "done" if task.is_completed()
                else "overdue" if alert == "Overdue"
                else "soon" if alert in ("Hari ini", "Segera")
                else f"p_{task.priority}"
            )
            self.task_tree.insert(
                "", "end", iid=str(task.task_id), tags=(task_tag,),
                values=(
                    task.title, task.subject, task.deadline_text(),
                    PRIORITY_LABELS[task.priority], STATUS_LABELS[task.status], alert_text,
                ),
            )
        self.task_count_label.config(text=f"{len(tasks)} tugas")
        if (
            selected_task_id is not None
            and self.task_tree.exists(str(selected_task_id))
        ):
            self.task_tree.selection_set(str(selected_task_id))

    def _refresh_focus(self):
        focus_task = self._focus_current_task = self.manager.recommend_next()
        pending_sorted = self.manager.sorted_by_deadline(
            [t for t in self.manager.tasks if not t.is_completed()]
        )
        if focus_task is None:
            self.focus_done_icon.pack(anchor="w", pady=(0, 4))
            self.focus_title_label.config(text="Semua tugas sudah selesai")
            self.focus_info_label.config(
                text="Tidak ada tugas yang perlu diselesaikan. Tambahkan tugas baru atau beristirahat dulu.")
            self.focus_priority_label.config(text="")
            self.focus_time_left_label.config(text="")
            self.focus_button.state(["disabled"])
            self.focus_queue_label.config(text="Tidak ada antrean tugas.")
            return

        self.focus_button.state(["!disabled"])
        self.focus_done_icon.pack_forget()
        self.focus_title_label.config(text=focus_task.title)
        self.focus_info_label.config(
            text=f"Kategori      : {focus_task.subject}\n"
            f"Tenggat waktu: {focus_task.deadline_text()}\n"
            f"Deskripsi: {focus_task.description or '-'}")
        self.focus_priority_label.config(
            text=f"Prioritas: {PRIORITY_LABELS[focus_task.priority]}",
            fg=PRIORITY_COLORS[focus_task.priority])
        self.focus_time_left_label.config(text=focus_task.time_left_text())

        next_tasks = [t for t in pending_sorted if t.task_id != focus_task.task_id][:3]
        if next_tasks:
            queue_lines = [
                f"• {t.title} ({t.subject}, {t.deadline_text()})"
                for t in next_tasks
            ]
            self.focus_queue_label.config(text="\n".join(queue_lines))
        else:
            self.focus_queue_label.config(text="Ini tugas terakhir yang tersisa!")

    def complete_focus_task(self):
        if self._focus_current_task is None:
            messagebox.showinfo("Info", "Tidak ada tugas yang direkomendasikan.")
            return
        task = self.manager.find_by_id(self._focus_current_task.task_id)
        if task is None:
            messagebox.showinfo("Info", "Tidak ada tugas yang direkomendasikan.")
            return
        self._complete_task(task, f"Mantap! '{task.title}' selesai.")

    def set_pomodoro_duration(self, minutes, mode_name):
        self._pomodoro_running = False
        if self._pomodoro_after is not None:
            try:
                self.after_cancel(self._pomodoro_after)
            except tk.TclError:
                pass
            self._pomodoro_after = None
        self._pomodoro_total_seconds = minutes * 60
        self._pomodoro_remaining_seconds = minutes * 60
        self.pomodoro_mode_label.config(text=mode_name)
        self.pomodoro_toggle_button.config(text="Mulai")
        self._render_pomodoro()

    def toggle_pomodoro(self):
        if self._pomodoro_running:
            self._pomodoro_running = False
            if self._pomodoro_after is not None:
                try:
                    self.after_cancel(self._pomodoro_after)
                except tk.TclError:
                    pass
                self._pomodoro_after = None
            self.pomodoro_toggle_button.config(text="Lanjutkan")
            self._render_pomodoro()
        else:
            if self._pomodoro_remaining_seconds <= 0:
                self._pomodoro_remaining_seconds = self._pomodoro_total_seconds
            self._pomodoro_running = True
            self.pomodoro_toggle_button.config(text="Jeda")
            self._render_pomodoro()
            self._pomodoro_after = self.after(1000, self._pomodoro_tick)

    def reset_pomodoro(self):
        self._pomodoro_running = False
        if self._pomodoro_after is not None:
            try:
                self.after_cancel(self._pomodoro_after)
            except tk.TclError:
                pass
            self._pomodoro_after = None
        self._pomodoro_remaining_seconds = self._pomodoro_total_seconds
        self.pomodoro_toggle_button.config(text="Mulai")
        self._render_pomodoro()

    def _pomodoro_tick(self):
        if self._closing or not self._pomodoro_running:
            return
        self._pomodoro_remaining_seconds = max(0, self._pomodoro_remaining_seconds - 1)
        self._render_pomodoro()
        if self._pomodoro_remaining_seconds == 0:
            self._pomodoro_running = False
            self._pomodoro_after = None
            self.pomodoro_toggle_button.config(text="Mulai")
            messagebox.showinfo(
                "Timer Selesai",
                "Sesi fokus selesai! Ambil jeda sejenak atau tandai tugas selesai.",
            )
            return
        self._pomodoro_after = self.after(1000, self._pomodoro_tick)

    def _render_pomodoro(self):
        mins, secs = divmod(self._pomodoro_remaining_seconds, 60)
        time_text = f"{mins:02d}:{secs:02d}"
        self.pomodoro_time_label.config(text=time_text)
        canvas = getattr(self, "pomodoro_ring_canvas", None)
        if canvas is None:
            return
        surface = DARK_CARD if self._dark_mode else WHITE
        text_fg = DARK_TEXT if self._dark_mode else NAVY
        track_fg = "#22304A" if self._dark_mode else BORDER
        canvas.configure(bg=surface)
        canvas.delete("all")
        canvas.create_oval(14, 14, 172, 172, outline=track_fg, width=10)
        total = max(1, self._pomodoro_total_seconds)
        remaining_ratio = self._pomodoro_remaining_seconds / total
        if remaining_ratio > 0:
            ring_color = GREEN if self._pomodoro_remaining_seconds == 0 else BLUE
            extent = -min(359.9, remaining_ratio * 360.0)
            canvas.create_arc(
                14, 14, 172, 172, start=90, extent=extent,
                style="arc", outline=ring_color, width=10,
            )
        status_txt = (
            "SELESAI" if self._pomodoro_remaining_seconds == 0
            else "BERJALAN" if self._pomodoro_running
            else "SIAP"
        )
        canvas.create_text(
            93, 82, text=time_text, font=(FONT, 28, "bold"), fill=text_fg,
        )
        canvas.create_text(
            93, 118, text=status_txt, font=(FONT, 8, "bold"),
            fill=GREEN if self._pomodoro_running else MUTED,
        )

    def _refresh_reminders(self):
        tasks_due_soon = self.reminder.get_due_soon()
        overdue_tasks = self.reminder.get_overdue()
        self.reminder_info_label.config(
            text=f"Pemeriksaan otomatis setiap {self.CHECK_INTERVAL_MS // 1000} detik. "
            f"Pengingat muncul saat tenggat kurang dari {self.reminder.soon_hours} jam lagi.")
        self.soon_title_label.config(
            text=f"Mendekati tenggat ({len(tasks_due_soon)})")
        self.overdue_title_label.config(
            text=f"Terlambat ({len(overdue_tasks)})")
        for task_tree, task_list, row_tag in (
            (self.soon_tree, tasks_due_soon, "soon"),
            (self.over_tree, overdue_tasks, "overdue"),
        ):
            task_tree.delete(*task_tree.get_children())
            for task in task_list:
                task_tree.insert(
                    "", "end", iid=str(task.task_id),
                    values=(task.title, task.subject, task.deadline_text(), task.time_left_text()),
                    tags=(row_tag,),
                )

    def view_reminder_task(self, tree):
        selected = tree.selection()
        if not selected:
            return
        task = self.manager.find_by_id(int(selected[0]))
        if task is not None:
            self.view_task(task)

    def complete_reminder_task(self):
        selected_id = None
        for tree in (self.over_tree, self.soon_tree):
            sel = tree.selection()
            if sel:
                selected_id = int(sel[0])
                break
        if selected_id is None:
            messagebox.showerror("Gagal", "Pilih salah satu tugas dulu di tabel pengingat.")
            return
        task = self.manager.find_by_id(selected_id)
        if task is not None:
            self._complete_task(task, f"Tugas '{task.title}' ditandai selesai.")

    def check_now(self):
        self._refresh_reminders()
        self.reminder.reset()
        self.run_reminder_check(force_info=True)

    def run_reminder_check(self, force_info=False):
        overdue_tasks, soon_tasks = self.reminder.collect_new_alerts()
        if overdue_tasks or soon_tasks:
            messagebox.showwarning(
                "Pengingat tenggat",
                ReminderManager.build_message(overdue_tasks, soon_tasks),
            )
        elif force_info:
            messagebox.showinfo(
                "Pengingat",
                "Tidak ada tugas yang mendekati tenggat atau terlambat.",
            )
        self._refresh_reminders()

    def _reminder_tick(self):
        if self._closing:
            return
        try:
            self.run_reminder_check()
        except (OSError, ValueError, KeyError, tk.TclError) as error:
            messagebox.showerror("Pengingat", f"Pengecekan pengingat gagal: {error}")
        if not self._closing:
            self._reminder_after = self.after(self.CHECK_INTERVAL_MS, self._reminder_tick)
