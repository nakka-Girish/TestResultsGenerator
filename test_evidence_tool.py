import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
from PIL import Image, ImageTk, ImageDraw, ImageGrab
import os
import glob
from docx import Document
from docx.shared import Inches
import datetime

class TestEvidenceTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Test Evidence Automator (Safe Mode)")
        self.root.geometry("450x380")
        self.root.attributes("-topmost", True)
        
        self.test_cases = []
        self.current_idx = -1
        self.base_temp_dir = "temp_screenshots"
        self.temp_dir = self.base_temp_dir
        
        if not os.path.exists(self.base_temp_dir):
            os.makedirs(self.base_temp_dir)
            
        self.setup_ui()

        # Local hotkey when the window is in focus
        self.root.bind('<Alt-c>', lambda e: self.capture_and_annotate())
        self.root.bind('<Alt-C>', lambda e: self.capture_and_annotate())

    def setup_ui(self):
        self.frame = tk.Frame(self.root, padx=15, pady=15)
        self.frame.pack(fill=tk.BOTH, expand=True)

        self.btn_load = tk.Button(self.frame, text="1. Load Excel File", command=self.load_excel, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.btn_load.pack(fill=tk.X, pady=5)

        self.lbl_status = tk.Label(self.frame, text="No file loaded.", fg="gray")
        self.lbl_status.pack(pady=5)

        # TC Info Display
        self.tc_frame = tk.LabelFrame(self.frame, text="Current Test Case", padx=10, pady=10)
        self.tc_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.lbl_tc_num = tk.Label(self.tc_frame, text="TC#: --", font=("Arial", 14, "bold"))
        self.lbl_tc_num.pack(anchor="w")

        self.lbl_tc_desc = tk.Label(self.tc_frame, text="Description: --", wraplength=380, justify="left", font=("Arial", 10))
        self.lbl_tc_desc.pack(anchor="w", pady=5)

        # Navigation
        nav_frame = tk.Frame(self.frame)
        nav_frame.pack(fill=tk.X, pady=5)

        self.btn_prev = tk.Button(nav_frame, text="<< Prev", command=self.prev_tc, state=tk.DISABLED)
        self.btn_prev.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        self.btn_next = tk.Button(nav_frame, text="Next >>", command=self.next_tc, state=tk.DISABLED)
        self.btn_next.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        # BIG SAFE CAPTURE BUTTON instead of global keyboard hooks
        capture_frame = tk.Frame(self.frame)
        capture_frame.pack(fill=tk.X, pady=10)
        
        self.btn_capture = tk.Button(capture_frame, text="📸 CAPTURE SCREEN (or Alt+C)", command=self.capture_and_annotate, bg="#FF5722", fg="white", font=("Arial", 12, "bold"), height=2)
        self.btn_capture.pack(fill=tk.X)
        self.lbl_save_status = tk.Label(capture_frame, text="", fg="green", font=("Arial", 9))
        self.lbl_save_status.pack()

        # Report Gen
        self.btn_report = tk.Button(self.frame, text="2. Generate Word Report", command=self.generate_report, bg="#2196F3", fg="white", font=("Arial", 10, "bold"))
        self.btn_report.pack(fill=tk.X, pady=5)

    def load_excel(self):
        filepath = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")])
        if not filepath:
            return

        try:
            df = pd.read_excel(filepath)

            if df.empty:
                messagebox.showerror("Error", "Excel file is empty")
                return
            
            # Smart col detection
            tc_col = next((col for col in df.columns if col.lower() in ['tc#', 'tc_id', 'testcase', 'testcaseid']), None)
            desc_col = next((col for col in df.columns if 'description' in str(col).lower()), None)

            if not tc_col or not desc_col:
                if len(df.columns) >= 2:
                    tc_col = df.columns[0]
                    desc_col = df.columns[1]
                else:
                    messagebox.showerror("Error", "Could not identify TC# and Description columns automatically.")
                    return

            raw_dict = df[[tc_col, desc_col]].dropna().to_dict('records')
            self.test_cases = [{'TC#': str(row[tc_col]), 'Description': str(row[desc_col])} for row in raw_dict]

            session_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            self.temp_dir = os.path.join(self.base_temp_dir, f"run_{session_id}")
            os.makedirs(self.temp_dir, exist_ok=True)

            self.lbl_status.config(text=f"Loaded {len(self.test_cases)} test cases.")
            if self.test_cases:
                self.current_idx = 0
                self.update_tc_display()
                self.btn_next.config(state=tk.NORMAL)
                self.btn_prev.config(state=tk.NORMAL)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load Excel: {str(e)}")

    def update_tc_display(self):
        if 0 <= self.current_idx < len(self.test_cases):
            tc = self.test_cases[self.current_idx]
            self.lbl_tc_num.config(text=f"TC#: {tc['TC#']}")
            self.lbl_tc_desc.config(text=f"{tc['Description']}")
            self.btn_capture.config(text=f"📸 CAPTURE FOR {tc['TC#']}")

    def next_tc(self):
        if self.current_idx < len(self.test_cases) - 1:
            self.current_idx += 1
            self.update_tc_display()

    def prev_tc(self):
        if self.current_idx > 0:
            self.current_idx -= 1
            self.update_tc_display()

    def capture_and_annotate(self):
        if self.current_idx < 0 or self.current_idx >= len(self.test_cases):
            messagebox.showwarning("Warning", "Please select a test case first.")
            return

        # Hide window completely so it isn't in the screenshot
        self.root.withdraw()
        # Wait slightly so the OS clears the window pixels
        self.root.after(500, self._perform_capture)

    def _perform_capture(self):
        # Using Pillow ImageGrab instead of pyautogui. Very safe.
        try:
            img = ImageGrab.grab()
        except Exception as e:
            messagebox.showerror("Capture Error", str(e))
            return
        # Restore the main window
        self.root.deiconify() 
        self.show_annotation_window(img)

    def show_annotation_window(self, img):
        top = tk.Toplevel(self.root)
        top.attributes('-fullscreen', True)
        top.attributes("-topmost", True)
        top.configure(background='black')

        canvas = tk.Canvas(top, cursor="cross", bg="black", highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        top.tk_img = ImageTk.PhotoImage(image=img)
        canvas.create_image(0, 0, image=top.tk_img, anchor="nw")

        rect_id = None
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
            self.save_screenshot(img, drawings)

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
        

        top.focus_force()  # Force focus to this window so key events register

        b_frame = tk.Frame(top, bg="black")
        b_frame.place(relx=0.5, y=50, anchor="center")
        tk.Label(b_frame, text="Left-Click: Red Box  |  Right-Click: Highlight  |  Ctrl+Z: Undo\n[ENTER] to Save  |  [ESC] to Cancel", 
                 fg="yellow", bg="black", font=("Arial", 16, "bold"), justify="center").pack()

    def save_screenshot(self, img, drawings):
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

        tc = self.test_cases[self.current_idx]
        tc_num_clean = "".join(c for c in str(tc['TC#']) if c.isalnum() or c in "_-").strip()
        if not tc_num_clean:
            tc_num_clean = f"TC_{self.current_idx + 1}"

        existing = glob.glob(os.path.join(self.temp_dir, f"{tc_num_clean}_*.png"))
        timestamp = datetime.datetime.now().strftime("%H%M%S")

        filepath = os.path.join(self.temp_dir, f"{tc_num_clean}_{timestamp}.png")
        img = img.convert("RGB")
        img.save(filepath)
        
        self.lbl_save_status.config(text=f"✔ Saved: {os.path.basename(filepath)}")
        self.root.after(4000, lambda: self.lbl_save_status.config(text=""))

    def generate_report(self):
        if not self.test_cases:
            messagebox.showwarning("Warning", "No test cases loaded.")
            return

        doc = Document()
        doc.add_heading('Test Execution Documentation', 0)
        
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        doc.add_paragraph(f"Execution Date: {timestamp}")

        for i, tc in enumerate(self.test_cases):
            tc_num = tc['TC#']
            doc.add_heading(f"TC-{tc_num}: {tc['Description']}", level=1)

            tc_num_clean = "".join(c for c in str(tc_num) if c.isalnum() or c in "_-").strip()
            if not tc_num_clean:
                tc_num_clean = f"TC_{i + 1}"
                
            screenshots = sorted(glob.glob(os.path.join(self.temp_dir, f"{tc_num_clean}_*.png")))
            
            if not screenshots:
                p = doc.add_paragraph()
                p.add_run("No evidence captured.").italic = True

            else:
                for img_path in screenshots:
                    doc.add_picture(img_path, width=Inches(6.0))
                    p = doc.add_paragraph(os.path.basename(img_path))
                    p.alignment = 1

        save_path = filedialog.asksaveasfilename(defaultextension=".docx", 
                                                 filetypes=[("Word Document", "*.docx")],
                                                 initialfile="Test_Evidence_Report.docx")
        if save_path:
            try:
                doc.save(save_path)
                messagebox.showinfo("Success", f"Word report generated successfully:\n{save_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to generate Word document: {str(e)}")

if __name__ == "__main__":
    import platform
    if platform.system() == "Windows":
        try:
            import ctypes
            # Tell Windows to let Tkinter handle its own DPI scaling natively.
            # This makes 1 Tkinter pixel = 1 image pixel.
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

    root = tk.Tk()
    app = TestEvidenceTool(root)
    root.mainloop()

