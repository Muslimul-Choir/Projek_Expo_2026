"""Helper animasi dan widget rounded modern berbasis Tkinter Canvas (tanpa class tambahan)."""
import random
import tkinter as tk

from gui.theme import (
    BUTTON_BORDER, SLATE_LIGHT, theme_button_color, theme_color,
    theme_foreground,
)


def hex_to_rgb(hex_color):
    value = hex_color.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    r, g, b = (max(0, min(255, int(channel))) for channel in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def lerp_color(start_hex, end_hex, t):
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = hex_to_rgb(start_hex)
    r2, g2, b2 = hex_to_rgb(end_hex)
    return rgb_to_hex((
        r1 + (r2 - r1) * t,
        g1 + (g2 - g1) * t,
        b1 + (b2 - b1) * t,
    ))


def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def draw_rounded_rect(canvas, x1, y1, x2, y2, radius=14, **kwargs):
    """Gambar persegi panjang bersudut membulat halus pada Canvas."""
    r = min(radius, max(0, (x2 - x1) / 2), max(0, (y2 - y1) / 2))
    points = (
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    )
    return canvas.create_polygon(points, smooth=True, splinesteps=24, **kwargs)


def make_rounded_button(
    parent, text, command, bg, fg="#FFFFFF", hover_bg=None,
    parent_bg="#FFFFFF", width=136, height=36, radius=11,
    font=("Segoe UI", 10, "bold"), hover_enabled=True,
):
    """Tombol pill glossy modern dengan kilau atas dan animasi hover halus."""
    hover_bg = hover_bg or lerp_color(bg, "#000000", 0.16)
    gloss_color = lerp_color(bg, "#FFFFFF", 0.28)
    gloss_hover = lerp_color(hover_bg, "#FFFFFF", 0.34)
    rim_color = (
        BUTTON_BORDER
        if bg == SLATE_LIGHT
        else lerp_color(bg, "#FFFFFF", 0.48)
    )
    shadow_color = lerp_color(parent_bg, "#0F172A", 0.14)

    canvas = tk.Canvas(
        parent, width=width, height=height, bg=parent_bg,
        highlightthickness=0, cursor="hand2",
    )
    shadow_id = draw_rounded_rect(
        canvas, 2, 3, width - 1, height, radius=radius, fill=shadow_color, outline="",
    )
    rect_id = draw_rounded_rect(
        canvas, 1, 1, width - 2, height - 2, radius=radius, fill=bg, outline=rim_color, width=1,
    )
    gloss_id = draw_rounded_rect(
        canvas, 3, 2, width - 4, max(10, int((height - 2) * 0.48)),
        radius=max(4, radius - 3), fill=gloss_color, outline="",
    )
    text_id = canvas.create_text(
        width // 2, (height - 1) // 2, text=text, fill=fg, font=font,
    )
    state = {"step": 0, "after_id": None, "hover": False}
    palette = {
        "bg": bg,
        "hover": hover_bg,
        "gloss": gloss_color,
        "gloss_hover": gloss_hover,
    }

    def animate_step():
        state["after_id"] = None
        target = 6 if state["hover"] else 0
        if state["step"] == target:
            return
        state["step"] += 1 if state["step"] < target else -1
        t = state["step"] / 6.0
        color = lerp_color(palette["bg"], palette["hover"], t)
        g_color = lerp_color(palette["gloss"], palette["gloss_hover"], t)
        try:
            canvas.itemconfigure(rect_id, fill=color)
            canvas.itemconfigure(gloss_id, fill=g_color)
        except tk.TclError:
            return
        if state["step"] != target:
            state["after_id"] = canvas.after(16, animate_step)

    def on_enter(_event):
        state["hover"] = True
        if state["after_id"] is None:
            animate_step()

    def on_leave(_event):
        state["hover"] = False
        if state["after_id"] is None:
            animate_step()

    def on_click(_event):
        try:
            canvas.move(text_id, 0, 1)
            canvas.after(90, lambda: canvas.move(text_id, 0, -1))
        except tk.TclError:
            pass
        if command:
            command()

    def apply_theme(dark):
        button_bg = theme_button_color(bg, dark)
        button_hover = theme_button_color(hover_bg, dark)
        button_gloss = lerp_color(button_bg, "#FFFFFF", 0.28)
        button_gloss_hover = lerp_color(button_hover, "#FFFFFF", 0.34)
        button_rim = (
            theme_color(BUTTON_BORDER, dark)
            if bg == SLATE_LIGHT
            else lerp_color(button_bg, "#FFFFFF", 0.48)
        )
        parent_surface = theme_color(parent_bg, dark) if dark else parent_bg
        palette.update(
            bg=button_bg,
            hover=button_hover,
            gloss=button_gloss,
            gloss_hover=button_gloss_hover,
        )
        progress = state["step"] / 6.0
        canvas.configure(bg=parent_surface)
        canvas.itemconfigure(
            rect_id,
            fill=lerp_color(button_bg, button_hover, progress),
            outline=button_rim,
        )
        canvas.itemconfigure(
            gloss_id,
            fill=lerp_color(button_gloss, button_gloss_hover, progress),
        )
        text_color = theme_foreground(fg, dark) if dark else fg
        canvas.itemconfigure(text_id, fill=text_color)
        canvas.itemconfigure(
            shadow_id, fill=lerp_color(parent_surface, "#0F172A", 0.14))

    canvas._apply_theme = apply_theme
    if hover_enabled:
        canvas.bind("<Enter>", on_enter)
        canvas.bind("<Leave>", on_leave)
    canvas.bind("<Button-1>", on_click)
    return canvas


def animate_count(widget, target_value, duration_ms=360):
    """Animasi angka count-up dengan easing halus."""
    try:
        current_text = str(widget.cget("text")).strip()
        start_value = int(current_text) if current_text.isdigit() else 0
    except (tk.TclError, ValueError):
        start_value = 0

    prev_after = getattr(widget, "_count_after_id", None)
    if prev_after is not None:
        try:
            widget.after_cancel(prev_after)
        except tk.TclError:
            pass

    if start_value == target_value:
        widget.config(text=str(target_value))
        return

    steps = max(1, duration_ms // 20)

    def step(index):
        try:
            if not widget.winfo_exists():
                return
            t = ease_out_cubic(index / steps)
            val = round(start_value + (target_value - start_value) * t)
            widget.config(text=str(val))
            if index < steps:
                widget._count_after_id = widget.after(20, lambda: step(index + 1))
            else:
                widget._count_after_id = None
                widget.config(text=str(target_value))
        except tk.TclError:
            pass

    step(1)


def show_toast(app, message, kind="success", duration_ms=2600):
    """Tampilkan notifikasi toast mengambang dengan animasi slide-in/out."""
    if getattr(app, "_closing", False):
        return
    palette = {
        "success": ("#065F46", "#D1FAE5", "#10B981", "✓"),
        "info": ("#1E3A8A", "#DBEAFE", "#3B82F6", "ℹ"),
        "warning": ("#92400E", "#FEF3C7", "#F59E0B", "!"),
    }
    fg, bg, accent, icon = palette.get(kind, palette["info"])

    existing_after = getattr(app, "_toast_after", None)
    if existing_after is not None:
        try:
            app.after_cancel(existing_after)
        except tk.TclError:
            pass
        app._toast_after = None

    existing = getattr(app, "_toast_frame", None)
    if existing is not None:
        try:
            if existing.winfo_exists():
                existing.destroy()
        except tk.TclError:
            pass

    toast = tk.Frame(
        app, bg=bg, highlightbackground=accent, highlightthickness=1,
        padx=14, pady=10,
    )
    app._toast_frame = toast
    tk.Label(
        toast, text=icon, font=("Segoe UI", 10, "bold"),
        bg=accent, fg="#FFFFFF", width=2, pady=1,
    ).pack(side="left", padx=(0, 10))
    tk.Label(
        toast, text=message, font=("Segoe UI", 10, "bold"),
        bg=bg, fg=fg,
    ).pack(side="left")

    app.update_idletasks()
    win_w = max(app.winfo_width(), 900)
    req_w = toast.winfo_reqwidth()
    target_x = max(20, win_w - req_w - 26)
    start_x = win_w + 20
    y_pos = 20

    def slide_in(step=0):
        try:
            if getattr(app, "_closing", False) or not toast.winfo_exists():
                return
            t = ease_out_cubic(step / 10.0)
            x = int(start_x + (target_x - start_x) * t)
            toast.place(x=x, y=y_pos)
            toast.lift()
            if step < 10:
                app._toast_after = app.after(16, lambda: slide_in(step + 1))
            else:
                app._toast_after = app.after(duration_ms, lambda: slide_out(0))
        except tk.TclError:
            pass

    def slide_out(step=0):
        try:
            if getattr(app, "_closing", False) or not toast.winfo_exists():
                return
            t = ease_out_cubic(step / 8.0)
            x = int(target_x + (start_x - target_x) * t)
            toast.place(x=x, y=y_pos)
            if step < 8:
                app._toast_after = app.after(16, lambda: slide_out(step + 1))
            else:
                app._toast_after = None
                toast.destroy()
        except tk.TclError:
            pass

    slide_in(0)


def launch_confetti(app):
    """Animasi partikel konfeti melayang tanpa menutupi latar belakang UI."""
    if getattr(app, "_closing", False):
        return
    try:
        app.update_idletasks()
        width = app.winfo_width()
        height = app.winfo_height()
        if width < 200 or height < 200:
            return
    except tk.TclError:
        return

    colors = ("#3B82F6", "#10B981", "#F59E0B", "#EC4899", "#8B5CF6", "#06B6D4")
    particles = []
    center_x = width // 2
    for _ in range(22):
        px = center_x + random.randint(-220, 220)
        py = random.randint(15, 55)
        vx = random.uniform(-5.0, 5.0)
        vy = random.uniform(-3.0, 2.5)
        size = random.randint(6, 10)
        dot = tk.Frame(app, width=size, height=size, bg=random.choice(colors))
        dot.place(x=px, y=py)
        dot.lift()
        particles.append([dot, float(px), float(py), vx, vy])

    def tick(frame=0):
        try:
            if getattr(app, "_closing", False) or not app.winfo_exists():
                for dot, *_ in particles:
                    dot.destroy()
                return
            if frame >= 24:
                app._confetti_after = None
                for dot, *_ in particles:
                    dot.destroy()
                return
            for p in particles:
                dot, px, py, vx, vy = p
                vy += 0.45
                px += vx
                py += vy
                p[1], p[2], p[4] = px, py, vy
                if dot.winfo_exists():
                    dot.place(x=int(px), y=int(py))
            app._confetti_after = app.after(22, lambda: tick(frame + 1))
        except tk.TclError:
            pass

    tick(0)
