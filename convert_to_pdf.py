import os
import subprocess
from subprocess import DEVNULL
import concurrent.futures
import shutil

def compile_tex_file(thread_id, tex_files, source_folder, build_folder, simple_log, error_log, asy_log):
    thread_build_folder = os.path.join(build_folder, f"build_thread_{thread_id}")
    os.makedirs(thread_build_folder, exist_ok=True)

    produced_main_pdfs = []
    produced_asy_pdfs = []

    for tex_file in tex_files:
        base_name = os.path.splitext(tex_file)[0]
        tex_path = os.path.join(source_folder, tex_file)

        try:
            # First pdflatex run
            subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-output-directory", thread_build_folder, tex_path],
                check=True, stdout=DEVNULL, stderr=DEVNULL
            )

            asy_used = False
            for f in os.listdir(thread_build_folder):
                if f.startswith(base_name) and f.endswith(".asy"):
                    try:
                        subprocess.run(["asy", f], cwd=thread_build_folder, check=True, stdout=DEVNULL, stderr=DEVNULL)
                        asy_used = True
                    except subprocess.CalledProcessError as e:
                        error_log.write(f"[ASY ERROR] {f}\n{e}\n")

            # Second pdflatex run
            subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-output-directory", thread_build_folder, tex_path],
                check=True, stdout=DEVNULL, stderr=DEVNULL
            )

            main_pdf = os.path.join(thread_build_folder, base_name + ".pdf")
            if os.path.exists(main_pdf):
                produced_main_pdfs.append(main_pdf)
            else:
                simple_log.write(f"{tex_file}\n")

            if asy_used:
                asy_log.write(f"{tex_file}\n")
                for f in os.listdir(thread_build_folder):
                    if f.startswith(base_name) and f.endswith(".pdf") and f != base_name + ".pdf":
                        produced_asy_pdfs.append(os.path.join(thread_build_folder, f))

        except subprocess.CalledProcessError as e:
            error_log.write(f"[TEX ERROR] {tex_file}\n{e}\n")
            simple_log.write(f"{tex_file}\n")
        except Exception as ex:
            error_log.write(f"[GENERAL ERROR] {tex_file}\n{str(ex)}\n")
            simple_log.write(f"{tex_file}\n")

    return produced_main_pdfs, produced_asy_pdfs


def compile_tex_to_pdf(source_folder, compiled_pdf_folder, asy_pdf_folder, build_folder,
                       log_file, error_details_log, asy_log_file, num_threads=8):

    os.makedirs(compiled_pdf_folder, exist_ok=True)
    os.makedirs(asy_pdf_folder, exist_ok=True)
    os.makedirs(build_folder, exist_ok=True)

    tex_files = [f for f in os.listdir(source_folder) if f.endswith('.tex')]
    tex_files.sort()

    # Distribute tex files evenly among threads
    tex_groups = [[] for _ in range(num_threads)]
    for i, tex_file in enumerate(tex_files):
        tex_groups[i % num_threads].append(tex_file)

    all_main_pdfs = []
    all_asy_pdfs = []

    with open(log_file, 'w') as simple_log, \
         open(error_details_log, 'w') as error_log, \
         open(asy_log_file, 'w') as asy_log:

        with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
            futures = []
            for thread_id, group in enumerate(tex_groups):
                futures.append(executor.submit(
                    compile_tex_file, thread_id, group, source_folder,
                    build_folder, simple_log, error_log, asy_log
                ))

            for future in concurrent.futures.as_completed(futures):
                main_pdfs, asy_pdfs = future.result()
                all_main_pdfs.extend(main_pdfs)
                all_asy_pdfs.extend(asy_pdfs)

    # Move all PDFs at the end
    for pdf in all_main_pdfs:
        shutil.move(pdf, os.path.join(compiled_pdf_folder, os.path.basename(pdf)))

    for pdf in all_asy_pdfs:
        shutil.move(pdf, os.path.join(asy_pdf_folder, os.path.basename(pdf)))


# === Paths ===
source_folder = "questions_tex_files"
compiled_pdf_folder = "compiled_pdfs"
asy_pdf_folder = "asy_graphs"
build_folder = "build_files"

log_file = "compilation_log.txt"      
error_details_log = "error_details_log.txt"  
asy_log_file = "asy_usage_log.txt"     

num_threads = 8

# === Run ===
compile_tex_to_pdf(source_folder, compiled_pdf_folder, asy_pdf_folder, build_folder,
                   log_file, error_details_log, asy_log_file, num_threads=num_threads)
