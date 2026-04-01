import os
import glob
import datetime
import tkinter as tk
from PIL import Image, ImageTk, ImageDraw, ImageGrab
from tkinter import messagebox


def capture_screen(root, on_capture_done):
    root.withdraw()
    root.after(500, lambda: _perform_capture(root, on_capture_done))


def _perform_capture(root, on_capture_done):
    try:
        img = ImageGrab.grab()
    except Exception as e:
        messagebox.showerror("Capture Error", str(e))
        root.deiconify()
        return
    root.deiconify()
    show_annotation_window(root, img, on_capture_done)


def show_annotation_window(root, img, on_capture_done):
    top = tk.Toplevel(root)
    top.attributes('-fullscreen', True)
    top.attributes("-topmost", True)
    top.configure(background='black')

    canvas = tk.Canvas(top, cursor="cross", bg="black", highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    top.tk_img = ImageTk.PhotoImage(image=img)
    canvas.create_image(0, 0, image=top.tk_img, anchor="nw")

    drawings = []
    current_shape = None
    start_x = start_y = None
    current_line = []
    current_line_ids = []

    def on_mouse_down(event):
        nonlocal start_x, start_y, current_shape
        start_x, start_y = event.x, event.y
        current_shape = canvas.create_rectangle(start_x, start_y, start_x, start_y, outline="red", width=4)

    def on_mouse_drag(event):
        if current_shape:
            canvas.coords(current_shape, start_x, start_y, event.x, event.y)

    def on_mouse_up(event):
        nonlocal current_shape
        if current_shape:
            coords = canvas.coords(current_shape)
            if abs(coords[2] - coords[0]) > 5 and abs(coords[3] - coords[1]) > 5:
                drawings.append(('rect', coords, [current_shape]))
            else:
                canvas.delete(current_shape)
            current_shape = None

    def on_right_down(event):
        current_line.clear()
        current_line_ids.clear()
        current_line.extend([event.x, event.y])

    def on_right_drag(event):
        if current_line:
            line_id = canvas.create_line(current_line[-2], current_line[-1], event.x, event.y, fill="yellow", width=16, capstyle=tk.ROUND)
            current_line_ids.append(line_id)
            current_line.extend([event.x, event.y])

    def on_right_up(event):
        if len(current_line) > 4:
            drawings.append(('line', list(current_line), list(current_line_ids)))
        else:
            for lid in current_line_ids:
                canvas.delete(lid)

    def undo_last(event=None):
        if drawings:
            shape_type, coords, canvas_ids = drawings.pop()
            for cid in canvas_ids:
                canvas.delete(cid)

    def on_enter(event):
        top.destroy()
        on_capture_done(img, drawings)

    def on_esc(event):
        top.destroy()

    canvas.bind("<ButtonPress-1>", on_mouse_down)
    canvas.bind("<B1-Motion>", on_mouse_drag)
    canvas.bind("<ButtonRelease-1>", on_mouse_up)
    canvas.bind("<ButtonPress-3>", on_right_down)
    canvas.bind("<B3-Motion>", on_right_drag)
    canvas.bind("<ButtonRelease-3>", on_right_up)
    top.bind("<Return>", on_enter)
    top.bind("<Escape>", on_esc)
    top.bind("<Control-z>", undo_last)
    canvas.bind("<Return>", on_enter)
    canvas.bind("<Escape>", on_esc)
    canvas.bind("<Control-z>", undo_last)

    top.focus_force()

    b_frame = tk.Frame(top, bg="black")
    b_frame.place(relx=0.5, y=50, anchor="center")
    tk.Label(b_frame, text="Left-Click: Red Box  | Right-Click: Highlight  |  Ctrl+Z: Undo\n[ENTER] to Save  |  [ESC] to Cancel",
             fg="yellow", bg="black", font=("Arial", 10, "bold"), justify="center").pack()


def save_screenshot(img, drawings, temp_dir, tc, current_idx):
    if drawings:
        img = img.convert("RGBA")
        draw = ImageDraw.Draw(img)
        overlay = Image.new("RGBA", img.size, (255, 255, 255, 0))
        overlay_draw = ImageDraw.Draw(overlay)

        for item in drawings:
            shape_type = item[0]
            coords = item[1]
            if shape_type == 'rect':
                x1, y1, x2, y2 = coords
                safe_coords = [min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)]
                draw.rectangle(safe_coords, outline="red", width=6)
            elif shape_type == 'line':
                overlay_draw.line(coords, fill=(255, 255, 0, 100), width=20, joint="curve")

        img = Image.alpha_composite(img, overlay).convert("RGB")

    tc_num_clean = "".join(c for c in str(tc['TC#']) if c.isalnum() or c in "_-").strip()
    if not tc_num_clean:
        tc_num_clean = f"TC_{current_idx + 1}"

    timestamp = datetime.datetime.now().strftime("%H%M%S")
    filepath = os.path.join(temp_dir, f"{tc_num_clean}_{timestamp}.png")
    img = img.convert("RGB")
    img.save(filepath)

    return filepath
