import os
import subprocess
from subprocess import DEVNULL
import concurrent.futures
import shutil
import time
from tqdm import tqdm
import re


def natural_key(fname):
    """Extract number from question_XXXX.tex for numeric sorting."""
    match = re.search(r"(\d+)", fname)
    return int(match.group(1)) if match else float('inf')

def indent_output(output: str) -> str:
    """Indent each line of error output with a tab for readability."""
    if not output:
        return ""
    return "\n".join("\t" + line for line in output.splitlines())

def compile_tex_file(thread_id, tex_files, source_folder, build_folder, pbar):
    thread_build_folder = os.path.join(build_folder, f"build_thread_{thread_id}")
    os.makedirs(thread_build_folder, exist_ok=True)

    produced_main_pdfs = []
    produced_asy_pdfs = []

    simple_log_local = []
    error_log_local = []
    asy_log_local = []

    for tex_file in tex_files:
        base_name = os.path.splitext(tex_file)[0]
        tex_path = os.path.join(source_folder, tex_file)

        try:
            # First pdflatex run
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-output-directory", thread_build_folder, tex_path],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
            )
            if result.returncode != 0:
                indented_output = indent_output(result.stdout)
                error_log_local.append(f"[TEX ERROR] {tex_file}\n{indented_output}\n")
                simple_log_local.append(f"{tex_file}\n")
                pbar.update(1)
                continue

            # Check if .asy files exist
            asy_files = [f for f in os.listdir(thread_build_folder)
                         if f.startswith(base_name) and f.endswith(".asy")]

            asy_success = True
            if asy_files:
                for f in asy_files:
                    asy_path = os.path.join(thread_build_folder, f)
                    result = subprocess.run(
                        ["asy", f], cwd=thread_build_folder,
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
                    )
                    if result.returncode != 0:
                        indented_output = indent_output(result.stdout)
                        error_log_local.append(f"[ASY ERROR] {f}\n{indented_output}\n")
                        asy_success = False

                if asy_success:
                    # Second pdflatex run only if all Asy succeeded
                    result = subprocess.run(
                        ["pdflatex", "-interaction=nonstopmode", "-output-directory", thread_build_folder, tex_path],
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
                    )
                    if result.returncode != 0:
                        indented_output = indent_output(result.stdout)
                        error_log_local.append(f"[TEX (2nd run) ERROR] {tex_file}\n{indented_output}\n")
                        simple_log_local.append(f"{tex_file}\n")
                        pbar.update(1)
                        continue
            # Collect outputs only if no errors so far
            main_pdf = os.path.join(thread_build_folder, base_name + ".pdf")
            if os.path.exists(main_pdf) and (not asy_files or asy_success):
                produced_main_pdfs.append(main_pdf)
            else:
                simple_log_local.append(f"{tex_file}\n")

            if asy_files and asy_success:
                asy_log_local.append(f"{tex_file}\n")
                for f in os.listdir(thread_build_folder):
                    if f.startswith(base_name + "-") and f.endswith(".pdf"):
                        produced_asy_pdfs.append(os.path.join(thread_build_folder, f))

        except Exception as ex:
            indented_output = indent_output(str(ex))
            error_log_local.append(f"[GENERAL ERROR] {tex_file}\n{indented_output}\n")
            simple_log_local.append(f"{tex_file}\n")

        pbar.update(1)

    return produced_main_pdfs, produced_asy_pdfs, simple_log_local, error_log_local, asy_log_local


def compile_tex_to_pdf(source_folder, compiled_pdf_folder, asy_pdf_folder, build_folder,
                       log_file, error_details_log, asy_log_file, execution_time_log,
                       num_threads=8):

    os.makedirs(compiled_pdf_folder, exist_ok=True)
    os.makedirs(asy_pdf_folder, exist_ok=True)
    os.makedirs(build_folder, exist_ok=True)

    tex_files = [f for f in os.listdir(source_folder) if f.endswith('.tex')]
    tex_files.sort(key=natural_key)  # numeric sort

    # Split into groups
    tex_groups = [[] for _ in range(num_threads)]
    for i, tex_file in enumerate(tex_files):
        tex_groups[i % num_threads].append(tex_file)

    all_main_pdfs = []
    all_asy_pdfs = []
    all_simple_log = []
    all_error_log = []
    all_asy_log = []

    progress_log_lines = []  # final bar strings

    start_time = time.time()

    with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = []
        pbars = [
            tqdm(total=len(group), desc=f"Thread {tid}", position=tid, leave=True)
            for tid, group in enumerate(tex_groups)
        ]

        for thread_id, group in enumerate(tex_groups):
            futures.append(executor.submit(
                compile_tex_file, thread_id, group, source_folder,
                build_folder, pbars[thread_id]
            ))

        # Collect results
        for future, pbar in zip(concurrent.futures.as_completed(futures), pbars):
            main_pdfs, asy_pdfs, simple_log_local, error_log_local, asy_log_local = future.result()
            all_main_pdfs.extend(main_pdfs)
            all_asy_pdfs.extend(asy_pdfs)
            all_simple_log.extend(simple_log_local)
            all_error_log.extend(error_log_local)
            all_asy_log.extend(asy_log_local)

            pbar.close()
            progress_log_lines.append(str(pbar))  # only final bar

    # Move PDFs
    for pdf in all_main_pdfs:
        shutil.move(pdf, os.path.join(compiled_pdf_folder, os.path.basename(pdf)))
    for pdf in all_asy_pdfs:
        shutil.move(pdf, os.path.join(asy_pdf_folder, os.path.basename(pdf)))

    # Write logs
    with open(log_file, 'w', encoding="utf-8") as f:
        f.writelines(all_simple_log)
    with open(error_details_log, 'w', encoding="utf-8") as f:
        f.writelines(all_error_log)
    with open(asy_log_file, 'w', encoding="utf-8") as f:
        f.writelines(all_asy_log)

    elapsed = time.time() - start_time
    minutes, seconds = divmod(int(elapsed), 60)
    print(f"\nTotal execution time: {minutes} min {seconds} sec")

    with open(execution_time_log, "w", encoding="utf-8") as f:
        f.writelines(line + "\n" for line in progress_log_lines)
        f.write(f"\nExecution time: {minutes} minutes {seconds} seconds\n")


# === Paths ===
source_folder = "pokh"
compiled_pdf_folder = "compiled_pdfs3"
asy_pdf_folder = "asy_graphs3"
build_folder = "build_files3"

log_file = "compilation_log3.txt"
error_details_log = "error_details_log3.txt"
asy_log_file = "asy_usage_log3.txt"
execution_time_log = "execution_time_log3.txt"

num_threads = 8

compile_tex_to_pdf(source_folder, compiled_pdf_folder, asy_pdf_folder, build_folder,
                   log_file, error_details_log, asy_log_file, execution_time_log,
                   num_threads=num_threads)
