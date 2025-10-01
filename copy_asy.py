import os
import shutil
import re

def copy_selected_pdfs(txt_file, pdf_folder, dest_folder):
    os.makedirs(dest_folder, exist_ok=True)

    with open(txt_file, 'r') as f:
        tex_files = [line.strip() for line in f if line.strip()]

    question_numbers = []
    for filename in tex_files:
        match = re.search(r'question_(\d+)\.tex', filename)
        if match:
            question_numbers.append(match.group(1))

    print(f"Found {len(question_numbers)} questions in list.")

    for qnum in question_numbers:
        pdf_name = f"question_{qnum}.pdf"
        pdf_path = os.path.join(pdf_folder, pdf_name)
        if os.path.exists(pdf_path):
            shutil.copy(pdf_path, dest_folder)
        else:
            print(f"Missing PDF: {pdf_name}")

txt_file = "asy_usage_log.txt"     
pdf_folder = "compiled_pdfs"                  
dest_folder = "asy_pdfs"     

copy_selected_pdfs(txt_file, pdf_folder, dest_folder)
