import os
import subprocess
import threading

def compile_tex_file(tex_files, source_folder, output_folder, log):
    for tex_file in tex_files:
        tex_path = os.path.join(source_folder, tex_file)
        pdf_name = os.path.splitext(tex_file)[0] + ".pdf"
        pdf_path = os.path.join(output_folder, pdf_name)

        # log.write(f"Compiling {tex_file}...\n")
        # print(f"Compiling {tex_file}...")

        try:
            result = subprocess.run(
                ["pdflatex", "-output-directory", output_folder, tex_path],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=10  # timeout in seconds
            )

            # if os.path.exists(pdf_path):
            #     log.write(f"Generated: {pdf_path}\n")
            #     print(f"Generated: {pdf_path}")
            # else:
            #     log.write(f"PDF not generated for {tex_file}. Skipping to next file.\n")
            #     print(f"PDF not generated for {tex_file}. Skipping to next file.")

        except subprocess.CalledProcessError as e:
            log.write(f"Error compiling {tex_file}:{e.stderr.decode()}\n")
            # print(f"Error compiling {tex_file}:\n{e.stderr.decode()}")
        except subprocess.TimeoutExpired:
            log.write(f"Compilation of {tex_file} timed out. Skipping to next file.\n")
            # print(f"Compilation of {tex_file} timed out. Skipping to next file.")

def compile_tex_to_pdf(source_folder, output_folder, log_file):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    tex_files = [f for f in os.listdir(source_folder) if f.endswith('.tex')]
    
    # Create a 2D array for 8 threads
    file_groups = [[] for _ in range(8)]

    # Group tex files based on their mod 8 index
    for tex_file in tex_files:
        # Assuming the filename format is question_<number>.tex
        question_number = int(os.path.splitext(tex_file)[0][9:])  # Adjust based on your naming scheme
        index = question_number % 8
        file_groups[index].append(tex_file)

    # Create and start threads
    threads = []
    with open(log_file, 'w') as log:
        for i in range(8):
            thread = threading.Thread(target=compile_tex_file, args=(file_groups[i], source_folder, output_folder, log))
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

# Paths
source_folder = "questions_tex_files"  # Folder containing .tex files
output_folder = "compiled_pdfs"        # Folder to save output .pdf files
log_file = "compilation_log.txt"        # Log file to write results

# Run the function
compile_tex_to_pdf(source_folder, output_folder, log_file)