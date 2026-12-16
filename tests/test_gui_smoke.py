"""Smoke test GUI: buat jendela, navigasi semua halaman, uji alur CRUD lewat widget.
Butuh display (di Linux: xvfb-run python -m unittest tests.test_gui_smoke)."""
import os
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta
from tkinter import ttk
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gui.application as app_module
import main as entrypoint
from gui.constants import MONTHS
from gui.theme import (
    BG, BLUE, BUTTON_BORDER, DARK_BG, DARK_BUTTON_BORDER, DARK_CARD,
    DARK_NAVY_BUTTON, DARK_SURFACE, DARK_TEXT, NAVY, SIDEBAR_ACTIVE,
    SLATE_LIGHT, TEXT,
)


class TestSmartTodoGUI(unittest.TestCase):
    def setUp(self):
        temp_dir = tempfile.mkdtemp()
        app_module.DATA_FILE = os.path.join(temp_dir, "data", "tasks.json")
        app_module.LEGACY_DATA_FILE = os.path.join(temp_dir, "legacy.json")
        messagebox_methods = ("showinfo", "showerror", "showwarning", "askyesno")
        self.messagebox_mocks = {
            method_name: mock.patch.object(
                app_module.messagebox, method_name, return_value=True
            ).start()
            for method_name in messagebox_methods
        }
        self.app = app_module.SmartTodoApp()
        self.app.update()

    def tearDown(self):
        if not self.app._closing:
            self.app._on_close()
        mock.patch.stopall()

    def test_dashboard_first_and_navigation(self):
        self.assertIs(entrypoint.SmartTodoApp, app_module.SmartTodoApp)
        self.assertNotIn("form", self.app.pages)
        self.assertEqual(self.app.pages["dashboard"].winfo_manager(), "grid")
        dashboard_nav = self.app.nav_buttons["dashboard"]
        self.assertEqual(dashboard_nav["indicator"].cget("bg"), BLUE)
        self.assertGreater(len(dashboard_nav["icon"].find_all()), 0)
        category_icon = self.app.nav_buttons["categories"]["icon"]
        reminder_icon = self.app.nav_buttons["reminder"]["icon"]
        self.assertIn(
            "polygon",
            tuple(category_icon.type(item) for item in category_icon.find_all()),
        )
        self.assertIn(
            "arc",
            tuple(reminder_icon.type(item) for item in reminder_icon.find_all()),
        )
        for key in ("dashboard", "tasks", "categories", "focus", "reminder"):
            self.app.show_page(key)
            self.app.update()
        self.assertEqual(self.app.nav_buttons["reminder"]["row"].cget("bg"), SIDEBAR_ACTIVE)
        self.assertEqual(self.app.nav_buttons["dashboard"]["row"].cget("bg"), NAVY)

    def test_legacy_data_migrates_to_data_folder(self):
        temp_dir = tempfile.mkdtemp()
        legacy_path = os.path.join(temp_dir, "tasks.json")
        data_path = os.path.join(temp_dir, "data", "tasks.json")
        original_paths = app_module.DATA_FILE, app_module.LEGACY_DATA_FILE
        legacy_manager = app_module.TaskManager()
        legacy_manager.add_task(
            "Legacy task", "", "Personal", datetime(2030, 1, 1), "Low")
        legacy_manager.save_json(legacy_path)
        try:
            app_module.DATA_FILE = data_path
            app_module.LEGACY_DATA_FILE = legacy_path
            self.app.manager = app_module.TaskManager()
            self.app._load_data()
            self.assertTrue(os.path.isfile(data_path))
            self.assertEqual(self.app.manager.tasks[0].title, "Legacy task")
        finally:
            app_module.DATA_FILE, app_module.LEGACY_DATA_FILE = original_paths

    def test_add_validation_and_crud(self):
        task_manager = self.app.manager
        initial_task_count = len(task_manager.tasks)
        self.app.open_form(None)
        form_window = self.app._form_window
        self.assertTrue(form_window.winfo_exists())
        self.assertLess(form_window.winfo_width(), self.app.winfo_width())
        self.app.title_var.set("")
        self.app.save_task()
        self.messagebox_mocks["showerror"].assert_called()
        self.assertEqual(len(task_manager.tasks), initial_task_count)
        self.app.title_var.set("Tugas Uji")
        self.app.date_var.set("2026-02-30")
        self.app.save_task()
        self.assertEqual(len(task_manager.tasks), initial_task_count)
        self.app.date_var.set("2030-01-01")
        self.app.time_var.set("10:00")
        self.app.save_task()
        self.assertEqual(len(task_manager.tasks), initial_task_count + 1)
        self.assertIsNone(self.app._form_window)

        self.app._refresh_tasks()
        new_task_id = task_manager.tasks[-1].task_id
        self.app.task_tree.selection_set(str(new_task_id))
        self.app.edit_selected_task()
        self.app.title_var.set("Tugas Uji 2")
        self.app.save_task()
        self.assertEqual(
            task_manager.find_by_id(new_task_id).title, "Tugas Uji 2")
        self.app.task_tree.selection_set(str(new_task_id))
        self.app.complete_selected_task()
        self.assertTrue(task_manager.find_by_id(new_task_id).is_completed())
        self.app.task_tree.selection_set(str(new_task_id))
        self.app.delete_selected_task()
        self.assertIsNone(task_manager.find_by_id(new_task_id))

    def test_no_selection_error_and_dashboard_autoupdate(self):
        self.app.task_tree.selection_set(())
        self.app.delete_selected_task()
        self.messagebox_mocks["showerror"].assert_called()
        previous_task_count = self.app._stat_labels["total"].cget("text")
        self.app.manager.add_task(
            "Baru", "", "Course", datetime(2030, 1, 1), "Low")
        self.assertEqual(
            int(self.app._stat_labels["total"].cget("text")),
            int(previous_task_count) + 1,
        )

    def test_focus_and_reminder(self):
        self.app._refresh_focus()
        recommended_task = self.app.manager.recommend_next()
        self.assertEqual(
            self.app.focus_title_label.cget("text"), recommended_task.title)
        self.assertEqual(self.app.focus_done_icon.winfo_manager(), "")
        self.app.complete_focus_task()
        self.assertTrue(recommended_task.is_completed())
        self.app.run_reminder_check()
        self.messagebox_mocks["showwarning"].assert_called_once()
        self.app.run_reminder_check()
        self.messagebox_mocks["showwarning"].assert_called_once()
        self.app.check_now()

    def test_completed_state_uses_check_icon(self):
        for task in self.app.manager.tasks:
            self.app.manager.complete_task(task.task_id)
        self.app._refresh_focus()
        self.assertEqual(
            self.app.focus_title_label.cget("text"),
            "Semua tugas sudah selesai",
        )
        self.assertEqual(self.app.focus_done_icon.winfo_manager(), "pack")

    def test_search_filter_widgets(self):
        widgets = list(self.app.pages["tasks"].winfo_children())
        while widgets:
            widget = widgets.pop()
            if (
                isinstance(widget, app_module.tk.Canvas)
                and widget.cget("cursor") == "hand2"
            ):
                self.assertFalse(widget.bind("<Enter>"))
                self.assertFalse(widget.bind("<Leave>"))
            widgets.extend(widget.winfo_children())

        reset_shape = self.app.reset_filters_button.find_all()[1]
        self.assertEqual(
            self.app.reset_filters_button.itemcget(reset_shape, "fill"),
            SLATE_LIGHT,
        )
        self.app.toggle_theme()
        self.assertEqual(
            self.app.reset_filters_button.itemcget(reset_shape, "fill"),
            DARK_SURFACE.lower(),
        )
        self.app.toggle_theme()

        self.app.search_filter_var.set("proposal")
        self.app.update()
        self.assertEqual(len(self.app.task_tree.get_children()), 1)
        self.assertEqual(self.app.task_count_label.cget("text"), "1 tugas")
        self.app.search_filter_var.set("")
        self.app.priority_filter_var.set("Tinggi")
        self.app.update()
        self.assertTrue(all(
            self.app.task_tree.set(item, "priority") == "Tinggi"
            for item in self.app.task_tree.get_children()
        ))

    def test_dashboard_buttons_restore_colors_after_theme_toggle(self):
        button_canvases = {}

        def find_dashboard_buttons(widget):
            if isinstance(widget, app_module.tk.Canvas):
                labels = [
                    widget.itemcget(item, "text")
                    for item in widget.find_all()
                    if widget.type(item) == "text"
                ]
                for label in ("Mode Fokus", "Atur jenis tugas"):
                    if label in labels:
                        button_canvases[label] = widget
            for child in widget.winfo_children():
                find_dashboard_buttons(child)

        find_dashboard_buttons(self.app.pages["dashboard"])
        self.assertEqual(
            set(button_canvases), {"Mode Fokus", "Atur jenis tugas"})
        original_fills = {
            label: canvas.itemcget(canvas.find_all()[1], "fill").lower()
            for label, canvas in button_canvases.items()
        }

        self.app.toggle_theme()
        self.app.update()
        self.assertTrue(self.app._dark_mode)
        self.assertTrue(all(
            canvas.itemcget(canvas.find_all()[1], "fill") != original_fills[label]
            for label, canvas in button_canvases.items()
        ))

        self.app.toggle_theme()
        self.app.update()
        self.assertFalse(self.app._dark_mode)
        self.assertEqual(
            {
                label: canvas.itemcget(
                    canvas.find_all()[1], "fill").lower()
                for label, canvas in button_canvases.items()
            },
            original_fills,
        )

    def test_neutral_buttons_keep_visible_edges_in_both_themes(self):
        rounded_shape = self.app.reset_filters_button.find_all()[1]
        self.assertEqual(
            self.app.reset_filters_button.itemcget(
                rounded_shape, "outline").lower(),
            BUTTON_BORDER.lower(),
        )
        calendar_button = next(
            widget for widget in self.app._calendar_grid.winfo_children()
            if isinstance(widget, app_module.tk.Button)
        )
        self.assertEqual(
            calendar_button.cget("highlightbackground").lower(),
            BUTTON_BORDER.lower(),
        )

        calendar_backgrounds = [
            widget.cget("bg").lower()
            for widget in self.app._calendar_grid.winfo_children()
            if isinstance(widget, app_module.tk.Button)
        ]
        self.assertIn(SLATE_LIGHT.lower(), calendar_backgrounds)

        self.app.toggle_theme()
        self.app.update()
        rounded_shape = self.app.reset_filters_button.find_all()[1]
        self.assertEqual(
            self.app.reset_filters_button.itemcget(
                rounded_shape, "outline").lower(),
            DARK_BUTTON_BORDER.lower(),
        )
        self.assertEqual(
            ttk.Style(self.app).lookup("Ghost.TButton", "bordercolor").lower(),
            DARK_BUTTON_BORDER.lower(),
        )
        calendar_button = next(
            widget for widget in self.app._calendar_grid.winfo_children()
            if isinstance(widget, app_module.tk.Button)
        )
        self.assertEqual(
            calendar_button.cget("highlightbackground").lower(),
            DARK_BUTTON_BORDER.lower(),
        )
        calendar_backgrounds = [
            widget.cget("bg").lower()
            for widget in self.app._calendar_grid.winfo_children()
            if isinstance(widget, app_module.tk.Button)
        ]
        self.assertIn(DARK_SURFACE.lower(), calendar_backgrounds)

        self.app.toggle_theme()
        self.app.update()
        rounded_shape = self.app.reset_filters_button.find_all()[1]
        self.assertEqual(
            self.app.reset_filters_button.itemcget(
                rounded_shape, "outline").lower(),
            BUTTON_BORDER.lower(),
        )
        self.assertEqual(
            ttk.Style(self.app).lookup("Ghost.TButton", "bordercolor").lower(),
            BUTTON_BORDER.lower(),
        )

    def test_task_form_ghost_buttons_have_contrast_in_both_themes(self):
        self.app.open_form()
        form_buttons = []

        def collect_buttons(widget):
            if isinstance(widget, ttk.Button):
                form_buttons.append(widget)
            for child in widget.winfo_children():
                collect_buttons(child)

        collect_buttons(self.app._form_window)
        button_styles = {
            button.cget("style") for button in form_buttons
        }
        self.assertIn("Ghost.TButton", button_styles)
        self.assertIn("SmallGhost.TButton", button_styles)

        style = ttk.Style(self.app)
        for dark, expected_background, expected_foreground in (
            (False, SLATE_LIGHT, TEXT),
            (True, DARK_SURFACE, DARK_TEXT),
            (False, SLATE_LIGHT, TEXT),
        ):
            if self.app._dark_mode != dark:
                self.app.toggle_theme()
            self.assertEqual(
                style.lookup("Ghost.TButton", "background").lower(),
                expected_background.lower(),
            )
            self.assertEqual(
                style.lookup("Ghost.TButton", "foreground").lower(),
                expected_foreground.lower(),
            )
            self.assertEqual(
                style.lookup("SmallGhost.TButton", "background").lower(),
                expected_background.lower(),
            )
            self.assertEqual(
                style.lookup("SmallGhost.TButton", "foreground").lower(),
                expected_foreground.lower(),
            )

        self.app.cancel_form()

    def test_edit_button_keeps_contrast_in_dark_theme(self):
        edit_button = None

        def find_edit_button(widget):
            nonlocal edit_button
            if isinstance(widget, app_module.tk.Canvas):
                labels = [
                    widget.itemcget(item, "text")
                    for item in widget.find_all()
                    if widget.type(item) == "text"
                ]
                if "✎  Ubah" in labels:
                    edit_button = widget
            for child in widget.winfo_children():
                find_edit_button(child)

        find_edit_button(self.app.pages["tasks"])
        self.assertIsNotNone(edit_button)

        shape_id = edit_button.find_all()[1]
        text_id = next(
            item for item in edit_button.find_all()
            if edit_button.type(item) == "text"
        )
        self.assertEqual(edit_button.itemcget(shape_id, "fill").lower(), NAVY.lower())
        self.assertEqual(edit_button.itemcget(text_id, "fill").lower(), "#ffffff")

        self.app.toggle_theme()
        self.app.update()
        self.assertEqual(
            edit_button.itemcget(shape_id, "fill").lower(),
            DARK_NAVY_BUTTON.lower(),
        )
        self.assertEqual(edit_button.itemcget(text_id, "fill").lower(), "#ffffff")

    def test_date_picker_buttons_follow_the_selected_theme(self):
        self.app.open_form()
        self.app.date_picker_button.invoke()
        popup = self.app._date_picker_window
        grid = popup.winfo_children()[0].winfo_children()[1]
        day_buttons = [
            widget for widget in grid.winfo_children()
            if isinstance(widget, app_module.tk.Button)
        ]
        self.assertIn(
            SLATE_LIGHT.lower(),
            [button.cget("bg").lower() for button in day_buttons],
        )

        self.app.toggle_theme()
        self.app.update()
        self.assertIn(
            DARK_SURFACE.lower(),
            [button.cget("bg").lower() for button in day_buttons],
        )
        self.app.cancel_form()

    def test_localized_priority_stays_compatible_with_model(self):
        self.app.open_form()
        self.app.title_var.set("Tugas umum")
        self.app.date_var.set("2030-01-01")
        self.app.time_var.set("10:00")
        self.app.form_priority_var.set("Tinggi")
        self.app.save_task()
        self.assertEqual(self.app.manager.tasks[-1].priority, "High")
        self.assertIsNone(self.app._form_window)

    def test_cancel_closes_form_popup_without_saving(self):
        task_count = len(self.app.manager.tasks)
        self.app.open_form()
        popup = self.app._form_window
        self.app.cancel_form()
        self.assertFalse(popup.winfo_exists())
        self.assertIsNone(self.app._form_window)
        self.assertEqual(len(self.app.manager.tasks), task_count)

    def test_date_picker_selects_date_value(self):
        self.app.open_form()
        self.assertEqual(str(self.app.date_entry.cget("state")), "readonly")
        self.app.date_picker_button.invoke()
        popup = self.app._date_picker_window
        content = popup.winfo_children()[0]
        header, grid = content.winfo_children()
        today = date.today()
        previous_button = next(
            widget for widget in header.winfo_children()
            if widget.cget("text") == "‹"
        )
        self.assertEqual(str(previous_button.cget("state")), "disabled")
        if today.day > 1:
            yesterday_button = next(
                widget for widget in grid.winfo_children()
                if isinstance(widget, app_module.tk.Button)
                and widget.cget("text") == str(today.day - 1)
            )
            self.assertEqual(str(yesterday_button.cget("state")), "disabled")
        today_button = next(
            widget for widget in grid.winfo_children()
            if isinstance(widget, app_module.tk.Button)
            and widget.cget("text") == str(today.day)
        )
        today_button.invoke()
        self.assertEqual(self.app.date_value, today)
        self.assertEqual(self.app.date_var.get(), today.isoformat())
        self.assertFalse(popup.winfo_exists())

    def test_date_picker_for_past_task_starts_at_today(self):
        yesterday = datetime.combine(date.today() - timedelta(days=1), datetime.min.time())
        task = self.app.manager.add_task("Tugas lama", "", "Study", yesterday, "High")
        self.app.open_form(task)
        self.app.date_picker_button.invoke()
        popup = self.app._date_picker_window
        content = popup.winfo_children()[0]
        header, _grid = content.winfo_children()
        month_label = next(
            widget for widget in header.winfo_children()
            if isinstance(widget, app_module.tk.Label)
        )
        self.assertIn(str(date.today().year), month_label.cget("text"))
        self.assertIn(
            MONTHS[date.today().month - 1],
            month_label.cget("text"),
        )
        self.app.cancel_form()

    def test_calendar_selects_deadline_tasks(self):
        deadline = datetime.now() + timedelta(days=8)
        task = self.app.manager.add_task("Calendar task", "", "Study", deadline, "High")
        self.app._select_calendar_date(deadline.date())
        self.assertIn(str(task.task_id), self.app.day_task_tree.get_children())
        self.assertEqual(
            self.app._calendar_displayed_month,
            deadline.date().replace(day=1),
        )
        self.app._change_calendar_month(1)
        self.assertNotEqual(
            self.app._calendar_displayed_month,
            deadline.date().replace(day=1),
        )

    def test_close_cancels_reminder_timer(self):
        self.assertIsNotNone(self.app._reminder_after)
        self.app._on_close()
        self.assertIsNone(self.app._reminder_after)
        self.assertTrue(self.app._closing)

    def test_quick_add_subject_filter_and_pomodoro(self):
        initial_count = len(self.app.manager.tasks)
        self.app.quick_title_var.set("Beli kopi")
        self.app.quick_subject_var.set("Pribadi")
        self.app.quick_priority_var.set("Tinggi")
        self.app.quick_add_task()
        self.assertEqual(len(self.app.manager.tasks), initial_count + 1)
        self.assertEqual(self.app.quick_title_var.get(), "")

        self.app.subject_filter_var.set("Pribadi")
        self.app.update()
        self.assertTrue(all(
            self.app.task_tree.set(item, "subject") == "Pribadi"
            for item in self.app.task_tree.get_children()
        ))
        self.app.reset_filters()
        self.assertEqual(self.app.subject_filter_var.get(), "Semua")

        self.app.set_pomodoro_duration(15, "Sesi Cepat (15 menit)")
        self.assertEqual(self.app.pomodoro_time_label.cget("text"), "15:00")
        self.app.toggle_pomodoro()
        self.assertTrue(self.app._pomodoro_running)
        self.app.reset_pomodoro()
        self.assertFalse(self.app._pomodoro_running)
        self.assertEqual(self.app.pomodoro_time_label.cget("text"), "15:00")

        self.app.toggle_theme()
        self.assertTrue(self.app._dark_mode)
        self.assertTrue(all(
            page.cget("bg") == DARK_BG for page in self.app.pages.values()
        ))
        self.assertEqual(
            ttk.Style(self.app).lookup(
                "Category.Treeview", "fieldbackground"),
            DARK_CARD,
        )
        category_editor = (
            self.app.pages["categories"].winfo_children()[1].winfo_children()[0]
        )
        icon_button = next(
            widget for widget in category_editor.winfo_children()
            if hasattr(widget, "_apply_theme")
        )
        text_item = next(
            item for item in icon_button.find_all()
            if icon_button.type(item) == "text"
        )
        self.assertEqual(icon_button.itemcget(text_item, "fill"), "#FFFFFF")
        self.app.open_form()
        self.assertEqual(self.app._form_window.cget("bg"), DARK_BG)
        self.assertEqual(self.app.form_title_label.cget("fg"), DARK_TEXT)
        self.app.date_picker_button.invoke()
        date_popup = self.app._date_picker_window
        self.assertEqual(date_popup.cget("bg"), DARK_BG)
        self.app.toggle_theme()
        self.assertFalse(self.app._dark_mode)
        self.assertTrue(all(
            page.cget("bg") == BG for page in self.app.pages.values()
        ))
        self.assertEqual(date_popup.cget("bg"), BG)
        self.app.cancel_form()

    def test_quick_add_custom_time_and_time_picker(self):
        self.app.quick_title_var.set("Meeting pagi")
        self.app.quick_time_var.set("09:30")
        self.app.quick_add_task()
        self.assertEqual(self.app.manager.tasks[-1].deadline.strftime("%H:%M"), "09:30")

        self.app.open_form()
        self.app.time_picker_button.invoke()
        self.assertIsNotNone(self.app._time_picker_window)
        self.assertTrue(self.app._time_picker_window.winfo_exists())
        self.app.cancel_form()
        self.assertIsNone(self.app._time_picker_window)

    def test_quick_add_has_all_hours_and_category_management(self):
        self.assertEqual(
            self.app.quick_subject_combo.cget("values"),
            tuple(self.app.manager.subjects()),
        )
        self.assertEqual(
            tuple(self.app.quick_time_combo.cget("values")),
            tuple(f"{hour:02d}:00" for hour in range(24)),
        )
        self.app.quick_time_var.set("00:00")
        self.app.quick_title_var.set("Pilihan jam pertama")
        self.app.quick_add_task()
        self.assertEqual(
            self.app.manager.tasks[-1].deadline.strftime("%H:%M"), "00:00")

        self.app.category_name_var.set("Acara")
        self.app.add_subject()
        category_item = next(
            item for item in self.app.category_tree.get_children()
            if self.app.category_tree.item(item, "values")[0] == "Acara"
        )
        self.app.category_tree.selection_set(category_item)
        self.app.category_name_var.set("Kegiatan")
        self.app.rename_subject()
        self.assertIn("Kegiatan", self.app.quick_subject_combo.cget("values"))

        renamed_item = next(
            item for item in self.app.category_tree.get_children()
            if self.app.category_tree.item(item, "values")[0] == "Kegiatan"
        )
        self.app.category_tree.selection_set(renamed_item)
        self.app.delete_subject()
        self.assertNotIn("Kegiatan", self.app.manager.subjects())

        used_category = next(
            item for item in self.app.category_tree.get_children()
            if self.app.category_tree.item(item, "values")[0] == "Pribadi"
        )
        self.app.category_tree.selection_set(used_category)
        self.app.delete_subject()
        self.messagebox_mocks["showerror"].assert_called()
        self.assertIn("Pribadi", self.app.manager.subjects())


if __name__ == "__main__":
    unittest.main()
