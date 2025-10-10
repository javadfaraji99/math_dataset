import os
import shutil
import re
import math

def copy_selected_pdfs_in_batches(txt_file, pdf_folder, dest_folder, batch_size=100):
    os.makedirs(dest_folder, exist_ok=True)

    with open(txt_file, 'r') as f:
        tex_files = [line.strip() for line in f if line.strip()]

    question_numbers = []
    for filename in tex_files:
        match = re.search(r'question_(\d+)\.tex', filename)
        if match:
            question_numbers.append(match.group(1))

    print(f"Found {len(question_numbers)} questions in list.")

    total_batches = math.ceil(len(question_numbers) / batch_size)

    for batch_idx in range(total_batches):
        batch_folder = os.path.join(dest_folder, f"batch_{batch_idx+1}")
        os.makedirs(batch_folder, exist_ok=True)

        start = batch_idx * batch_size
        end = start + batch_size
        batch_numbers = question_numbers[start:end]

        for qnum in batch_numbers:
            pdf_name = f"question_{qnum}.pdf"
            pdf_path = os.path.join(pdf_folder, pdf_name)
            if os.path.exists(pdf_path):
                shutil.copy(pdf_path, batch_folder)
            else:
                print(f"Missing PDF: {pdf_name}")

txt_file = "asy_usage_log.txt"     
pdf_folder = "compiled_pdfs"                  
dest_folder = "asy_pdfs"     

copy_selected_pdfs_in_batches(txt_file, pdf_folder, dest_folder)
