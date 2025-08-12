import os
import subprocess
from subprocess import DEVNULL  # suppress output
import concurrent.futures
import shutil

def compile_tex_file(tex_files, source_folder, pdf_folder, asy_folder,
                     build_folder, simple_log, error_log, asy_log):

    for tex_file in tex_files:
        base_name = os.path.splitext(tex_file)[0]
        tex_path = os.path.join(source_folder, tex_file)
        pdf_path = os.path.join(pdf_folder, base_name + ".pdf")

        try:
            # First pdflatex run
            subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-output-directory", build_folder, tex_path],
                check=True, stdout=DEVNULL, stderr=DEVNULL
            )

            # Handle all .asy files from this tex
            asy_used = False
            for f in os.listdir(build_folder):
                if f.startswith(base_name) and f.endswith(".asy"):
                    try:
                        print(f)
                        result = subprocess.run(["asy", f],cwd=build_folder)
                        asy_used = True
                        # Second pdflatex run
                        subprocess.run(
                            ["pdflatex", "-interaction=nonstopmode", "-output-directory", build_folder, tex_path],
                            check=True, stdout=DEVNULL, stderr=DEVNULL
                        )
                    except subprocess.CalledProcessError as e:
                        print("pokh")
                        error_log.write(f"[ASY ERROR] {f}\n{e}\n")


            # Move main PDF to compiled_pdfs
            final_pdf = os.path.join(build_folder, base_name + ".pdf")
            if os.path.exists(final_pdf):
                shutil.move(final_pdf, pdf_path)
            else:
                simple_log.write(f"{tex_file}\n")

            # Move Asymptote output PDFs to asy_graphs/
            if asy_used:
                asy_log.write(f"{tex_file}\n")
                for f in os.listdir(build_folder):
                    if f.startswith(base_name) and f.endswith(".pdf") and f != base_name + ".pdf":
                        shutil.move(os.path.join(build_folder, f), os.path.join(asy_folder, f))

        except subprocess.CalledProcessError as e:
            error_log.write(f"[TEX ERROR] {tex_file}\n{e}\n")
            simple_log.write(f"{tex_file}\n")
        except Exception as ex:
            error_log.write(f"[GENERAL ERROR] {tex_file}\n{str(ex)}\n")
            simple_log.write(f"{tex_file}\n")



def compile_tex_to_pdf(source_folder, compiled_pdf_folder, asy_pdf_folder, build_folder,
                       log_file, error_details_log, asy_log_file):

    os.makedirs(compiled_pdf_folder, exist_ok=True)
    os.makedirs(asy_pdf_folder, exist_ok=True)
    os.makedirs(build_folder, exist_ok=True)

    tex_files = [f for f in os.listdir(source_folder) if f.endswith('.tex')]
    tex_files.sort()

    num_threads = 8
    tex_groups = [[] for _ in range(num_threads)]
    for i, tex_file in enumerate(tex_files):
        tex_groups[i % num_threads].append(tex_file)

    with open(log_file, 'w') as simple_log, \
         open(error_details_log, 'w') as error_log, \
         open(asy_log_file, 'w') as asy_log:

        with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
            futures = []
            for group in tex_groups:
                futures.append(executor.submit(
                    compile_tex_file, group, source_folder,
                    compiled_pdf_folder, asy_pdf_folder, build_folder,
                    simple_log, error_log, asy_log
                ))

            for future in concurrent.futures.as_completed(futures):
                future.result()



# === Paths ===
source_folder = "pokh"
compiled_pdf_folder = "compiled_pdfs"
asy_pdf_folder = "asy_graphs"
build_folder = "build_files"

log_file = "compilation_log.txt"
error_details_log = "error_details_log.txt"
asy_log_file = "asy_usage_log.txt"

# === Run ===
compile_tex_to_pdf(source_folder, compiled_pdf_folder, asy_pdf_folder, build_folder,
                   log_file, error_details_log, asy_log_file)

