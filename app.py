import tkinter as tk
import platform
from test_results_generator import TestResultsGenerator

if __name__ == "__main__":
    if platform.system() == "Windows":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

    root = tk.Tk()
    app = TestResultsGenerator(root)
    root.mainloop()
