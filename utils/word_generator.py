import glob
import os
from docx import Document
from docx.shared import Inches, RGBColor, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from tkinter import filedialog, messagebox

def generate_report(test_cases, temp_dir, ID):
    if not test_cases:
        messagebox.showwarning("Warning", "No test cases loaded.")
        return

    doc = Document()
    doc.add_heading(f"Test Results - {ID}", 0)

    for i, tc in enumerate(test_cases):
        tc_num = tc['TC#']

        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT

        run_tc = p.add_run(f"{tc_num}: ")
        run_tc.bold = True
        run_tc.font.size = Pt(14)
        run_tc.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

        run_desc = p.add_run(tc['Description'])
        run_desc.bold = False
        run_desc.font.size = Pt(13)
        run_desc.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

        tc_num_clean = "".join(c for c in str(tc_num) if c.isalnum() or c in "_-").strip()
        if not tc_num_clean:
            tc_num_clean = f"TC_{i + 1}"

        screenshots = sorted(glob.glob(os.path.join(temp_dir, f"{tc_num_clean}_*.png")))

        if not screenshots:
            doc.add_paragraph()
        else:
            for img_path in screenshots:
                doc.add_picture(img_path, width=Inches(6.0))

    save_path = filedialog.asksaveasfilename(
        defaultextension=".docx",
        filetypes=[("Word Document", "*.docx")],
        initialfile=f"Test_Results_{ID}.docx"
    )

    if save_path:
        try:
            doc.save(save_path)
            messagebox.showinfo("Success", f"Word report generated successfully:\n{save_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate Word document: {str(e)}")
