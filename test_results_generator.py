import tkinter as tk
from tkinter import filedialog, messagebox
import os

from utils.excel_loader import load_excel
from utils.word_generator import generate_report
from utils.screenshot_handler import capture_screen, save_screenshot


class TestResultsGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Test Results Generator")
        self.root.geometry("450x380")
        self.root.attributes("-topmost", True)

        self.test_cases = []
        self.current_idx = -1
        self.ID = "Jira_ID"
        self.base_temp_dir = "temp_screenshots"
        self.temp_dir = self.base_temp_dir

        if not os.path.exists(self.base_temp_dir):
            os.makedirs(self.base_temp_dir)

        self.setup_ui()

        self.root.bind('<Alt-c>', lambda e: self.capture_and_annotate())
        self.root.bind('<Alt-C>', lambda e: self.capture_and_annotate())

    def setup_ui(self):
        self.frame = tk.Frame(self.root, padx=15, pady=15)
        self.frame.pack(fill=tk.BOTH, expand=True)

        self.btn_load = tk.Button(self.frame, text="1. Load Excel File", command=self.handle_load_excel, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.btn_load.pack(fill=tk.X, pady=5)

        self.lbl_status = tk.Label(self.frame, text="No file loaded.", fg="gray")
        self.lbl_status.pack(pady=5)

        self.tc_frame = tk.LabelFrame(self.frame, text="Current Test Case", padx=10, pady=10)
        self.tc_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.lbl_tc_num = tk.Label(self.tc_frame, text="TC#: --", font=("Arial", 14, "bold"))
        self.lbl_tc_num.pack(anchor="w")

        self.lbl_tc_desc = tk.Label(self.tc_frame, text="Description: --", wraplength=380, justify="left", font=("Arial", 10))
        self.lbl_tc_desc.pack(anchor="w", pady=5)

        nav_frame = tk.Frame(self.frame)
        nav_frame.pack(fill=tk.X, pady=5)

        self.btn_prev = tk.Button(nav_frame, text="<< Prev", command=self.prev_tc, state=tk.DISABLED)
        self.btn_prev.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        self.btn_next = tk.Button(nav_frame, text="Next >>", command=self.next_tc, state=tk.DISABLED)
        self.btn_next.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        capture_frame = tk.Frame(self.frame)
        capture_frame.pack(fill=tk.X, pady=10)

        self.btn_capture = tk.Button(capture_frame, text="CAPTURE SCREEN (or Alt+C)", command=self.capture_and_annotate, bg="#FF5722", fg="white", font=("Arial", 12, "bold"), height=2)
        self.btn_capture.pack(fill=tk.X)

        self.lbl_save_status = tk.Label(capture_frame, text="", fg="green", font=("Arial", 9))
        self.lbl_save_status.pack()

        self.btn_report = tk.Button(self.frame, text="2. Generate Word Report", command=lambda: generate_report(self.test_cases, self.temp_dir, self.ID), bg="#2196F3", fg="white", font=("Arial", 10, "bold"))
        self.btn_report.pack(fill=tk.X, pady=5)

    def handle_load_excel(self):
        filepath = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")])
        if not filepath:
            return
        try:
            self.test_cases, self.ID, self.temp_dir = load_excel(filepath, self.base_temp_dir)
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
            self.btn_capture.config(text=f"CAPTURE FOR {tc['TC#']}")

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
        capture_screen(self.root, self.on_capture_done)

    def on_capture_done(self, img, drawings):
        tc = self.test_cases[self.current_idx]
        filepath = save_screenshot(img, drawings, self.temp_dir, tc, self.current_idx)
        self.lbl_save_status.config(text=f"Saved: {os.path.basename(filepath)}")
        self.root.after(4000, lambda: self.lbl_save_status.config(text=""))
