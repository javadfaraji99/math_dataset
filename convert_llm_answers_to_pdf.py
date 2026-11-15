import os
import subprocess
import concurrent.futures
import shutil
import time
from tqdm import tqdm
import re
import tempfile
import sys


def natural_key(fname):
    match = re.search(r"(\d+)", fname)
    return int(match.group(1)) if match else float('inf')


def indent_output(output: str) -> str:
    if not output:
        return ""
    return "\n".join("\t" + line for line in output.splitlines())


def extract_latex_errors(latex_output):
    lines = latex_output.splitlines()
    error_lines = []
    in_error_section = False

    for line in lines:
        if '.fd)' in line and not in_error_section:
            in_error_section = True
            continue

        if in_error_section and (
            line.strip().startswith('[') and ']' in line or
            'Output written on' in line or
            line.strip().startswith('(') and 'fonts/map/' in line or
            line.strip().startswith('(') and 'fonts/type1/' in line
        ):
            break

        if in_error_section:
            error_lines.append(line)

    error_text = '\n'.join(error_lines).strip()
    return error_text if error_text else "No errors found in LaTeX output"


def run_subprocess_with_logging(cmd, cwd=None, capture_stdout_for_tex=False):
    if capture_stdout_for_tex:
        with tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix='.stdout') as stdout_file, \
             tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix='.stderr') as stderr_file:

            stdout_path = stdout_file.name
            stderr_path = stderr_file.name

            try:
                process = subprocess.Popen(
                    cmd, cwd=cwd,
                    stdout=stdout_file, stderr=stderr_file,
                    stdin=subprocess.DEVNULL,
                    text=True
                )
                return_code = process.wait()

                stdout_file.seek(0)
                stderr_file.seek(0)
                stdout_content = stdout_file.read()
                stderr_content = stderr_file.read()

                latex_errors = extract_latex_errors(stdout_content)

                combined_output = ""
                if latex_errors:
                    combined_output += "LaTeX Errors:\n" + latex_errors + "\n"
                if stderr_content.strip():
                    combined_output += "STDERR:\n" + stderr_content

                return return_code == 0, combined_output or "No error output captured"

            finally:
                try:
                    os.unlink(stdout_path)
                    os.unlink(stderr_path)
                except:
                    pass
    else:
        with tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix='.stderr') as stderr_file:
            stderr_path = stderr_file.name
            try:
                process = subprocess.Popen(
                    cmd, cwd=cwd,
                    stdout=subprocess.DEVNULL, stderr=stderr_file,
                    stdin=subprocess.DEVNULL,
                    text=True
                )
                return_code = process.wait()
                stderr_file.seek(0)
                stderr_content = stderr_file.read()
                return return_code == 0, stderr_content
            finally:
                try:
                    os.unlink(stderr_path)
                except:
                    pass


def compile_tex_file(thread_id, tex_files, source_folder, build_folder, pbar):
    thread_build_folder = os.path.join(build_folder, f"build_thread_{thread_id}")
    os.makedirs(thread_build_folder, exist_ok=True)

    produced_main_pdfs = []
    simple_log_local = []
    error_log_local = []

    for tex_file in tex_files:
        base_name = os.path.splitext(tex_file)[0]
        tex_path = os.path.join(source_folder, tex_file)
        main_pdf = os.path.join(thread_build_folder, base_name + ".pdf")

        if os.path.exists(main_pdf):
            try:
                os.remove(main_pdf)
            except:
                pass

        try:
            cmd = [
                "pdflatex",
                "-interaction=nonstopmode",
                "-output-directory", thread_build_folder,
                tex_path,
            ]
            success, error_output = run_subprocess_with_logging(cmd, capture_stdout_for_tex=True)

            if os.path.exists(main_pdf):
                produced_main_pdfs.append(main_pdf)
                if not success:
                    indented_output = indent_output(error_output or "Non-fatal issues")
                    error_log_local.append(
                        f"[RECOVERED - PDF PRODUCED] {tex_file}\n{indented_output}\n"
                    )
            else:
                indented_output = indent_output(error_output or "No PDF produced")
                error_log_local.append(f"[TEX ERROR] {tex_file}\n{indented_output}\n")
                simple_log_local.append(f"{tex_file}\n")

        except Exception as ex:
            indented_output = indent_output(str(ex))
            error_log_local.append(f"[GENERAL ERROR] {tex_file}\n{indented_output}\n")
            simple_log_local.append(f"{tex_file}\n")

        pbar.update(1)

    return produced_main_pdfs, simple_log_local, error_log_local


def compile_tex_to_pdf(source_folder, compiled_pdf_folder, build_folder,
                       log_file, error_details_log, execution_time_log,
                       num_threads=8):

    os.makedirs(compiled_pdf_folder, exist_ok=True)
    os.makedirs(build_folder, exist_ok=True)

    tex_files = [f for f in os.listdir(source_folder) if f.endswith('.tex')]
    tex_files.sort(key=natural_key)

    tex_groups = [[] for _ in range(num_threads)]
    for i, tex_file in enumerate(tex_files):
        tex_groups[i % num_threads].append(tex_file)

    all_main_pdfs = []
    all_simple_log = []
    all_error_log = []

    start_time = time.time()

    with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = []
        pbars = [
            tqdm(total=len(group), desc=f"Thread {tid}", position=tid, leave=True)
            for tid, group in enumerate(tex_groups) if group
        ]

        pbar_idx = 0
        for thread_id, group in enumerate(tex_groups):
            if group:
                futures.append(executor.submit(
                    compile_tex_file, thread_id, group, source_folder,
                    build_folder, pbars[pbar_idx]
                ))
                pbar_idx += 1

        completed_threads = []
        for future in concurrent.futures.as_completed(futures):
            main_pdfs, simple_log_local, error_log_local = future.result()
            all_main_pdfs.extend(main_pdfs)
            all_simple_log.extend(simple_log_local)
            all_error_log.extend(error_log_local)
            completed_threads.append(len(completed_threads))

        final_progress_states = []
        for i, pbar in enumerate(pbars):
            final_progress_states.append(f"Thread {i}: {str(pbar)}")
            pbar.close()

    for pdf in all_main_pdfs:
        shutil.move(pdf, os.path.join(compiled_pdf_folder, os.path.basename(pdf)))

    with open(log_file, 'w', encoding="utf-8") as f:
        f.writelines(all_simple_log)
    with open(error_details_log, 'w', encoding="utf-8") as f:
        f.writelines(all_error_log)

    elapsed = time.time() - start_time
    minutes, seconds = divmod(int(elapsed), 60)
    print(f"\nTotal execution time: {minutes} min {seconds} sec")
    print(f"Successfully compiled {len(all_main_pdfs)} PDF files")
    print(f"Errors encountered: {len(all_error_log)} files")

    with open(execution_time_log, "w", encoding="utf-8") as f:
        f.write(f"Total execution time: {minutes} minutes {seconds} seconds\n")
        f.write(f"Total files processed: {len(tex_files)} files\n")
        f.write(f"Successfully compiled: {len(all_main_pdfs)} PDF files\n")
        f.write(f"Compilation errors: {len(all_error_log)} files\n")
        f.write(f"Number of threads used: {num_threads}\n")
        f.write(f"Average time per file: {elapsed/len(tex_files):.2f} seconds\n\n")

        f.write("Final Thread Progress:\n")
        f.write("=" * 50 + "\n")
        for progress_line in final_progress_states:
            f.write(progress_line + "\n")


if __name__ == "__main__":
    # === Paths ===
    if len(sys.argv) != 3:
        print("Usage: python compile.py <source_folder> <destination_folder>")
        sys.exit(1)

    source_folder = sys.argv[1]
    destination_folder = sys.argv[2]

    compiled_pdf_folder = os.path.join(destination_folder, "compiled_llm_answers_pdfs")
    build_folder = os.path.join(destination_folder, "build_llm_answers_files")

    log_file = os.path.join(destination_folder, "compilation_log_llm_answers.txt")
    error_details_log = os.path.join(destination_folder, "error_details_log_llm_answers.txt")
    execution_time_log = os.path.join(destination_folder, "execution_time_log_llm_answers.txt")

    os.makedirs(destination_folder, exist_ok=True)

    num_threads = os.cpu_count()

    compile_tex_to_pdf(source_folder, compiled_pdf_folder, build_folder,
                    log_file, error_details_log, execution_time_log,
                    num_threads=num_threads)