import os
import subprocess
import threading

def compile_tex_file(tex_file, source_folder, output_folder, log):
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
            timeout=2  # timeout in seconds
        )

        # if os.path.exists(pdf_path):
        #     log.write(f"Generated: {pdf_path}\n")
        #     print(f"Generated: {pdf_path}")
        # else:
        #     log.write(f"PDF not generated for {tex_file}. Skipping to next file.\n")
        #     print(f"PDF not generated for {tex_file}. Skipping to next file.")

    except subprocess.CalledProcessError as e:
        log.write(f"Error compiling {tex_file}:{e.stderr.decode()}\n")
        # print(f"Error compiling {tex_file}:{e.stderr.decode()}")
    except subprocess.TimeoutExpired:
        log.write(f"Compilation of {tex_file} timed out. Skipping to next file.\n")
        # print(f"Compilation of {tex_file} timed out. Skipping to next file.")

def compile_tex_to_pdf(source_folder, output_folder, log_file):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    tex_files = [f for f in os.listdir(source_folder) if f.endswith('.tex')]

    threads = []
    with open(log_file, 'w') as log:
        for tex_file in tex_files:
            thread_index = (int(os.path.splitext(tex_file)[0][9:])) % 4  # Adjust based on your numbering scheme
            t = threading.Thread(target=compile_tex_file, args=(tex_file, source_folder, output_folder, log))
            threads.append(t)
            t.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

def count_pdf_files(folder_path):
    # Initialize a counter for PDF files
    pdf_count = 0

    # Iterate through all files in the specified folder
    for filename in os.listdir(folder_path):
        if filename.endswith('.pdf'):
            pdf_count += 1  # Increment the counter for each PDF file

    return pdf_count
# Paths
source_folder = "questions_tex_files"  # Folder containing .tex files
output_folder = "compiled_pdfs"        # Folder to save output .pdf files
log_file = "compilation_log.txt"        # Log file to write results

# Run the function
compile_tex_to_pdf(source_folder, output_folder, log_file)



# Count PDF files
pdf_file_count = count_pdf_files(output_folder)

# Print the result
print(f"Total PDF files in '{output_folder}': {pdf_file_count}")