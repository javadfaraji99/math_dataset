import os
import subprocess

def compile_tex_to_pdf(source_folder, output_folder, log_file):
    # Create the output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Get all .tex files in the source folder
    tex_files = [f for f in os.listdir(source_folder) if f.endswith('.tex')]

    # Initialize a counter for compiled PDFs
    compiled_count = 0

    # Open the log file in write mode
    with open(log_file, 'w') as log:
        # Compile each .tex file to a .pdf
        for tex_file in tex_files:
            tex_path = os.path.join(source_folder, tex_file)
            pdf_name = os.path.splitext(tex_file)[0] + ".pdf"
            pdf_path = os.path.join(output_folder, pdf_name)

            # log.write(f"Compiling {tex_file}...\n")
            # print(f"Compiling {tex_file}...")

            # Run pdflatex to compile the .tex file
            try:
                result = subprocess.run(
                    ["pdflatex", "-output-directory", output_folder, tex_path],
                    check=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=1  # timeout in seconds
                )

                # Check if the PDF was generated
                if os.path.exists(pdf_path):
                    compiled_count += 1  # Increment the counter for each successful PDF
                    # log.write(f"Generated: {pdf_path}\n")
                    # print(f"Generated: {pdf_path}")
                else:
                    log.write(f"PDF not generated for {tex_file}. Skipping to next file.\n")
                    # print(f"PDF not generated for {tex_file}. Skipping to next file.")

            except subprocess.CalledProcessError as e:
                log.write(f"Error compiling {tex_file}:\n{e.stderr.decode()}\n")
                # print(f"Error compiling {tex_file}:\n{e.stderr.decode()}")
            except subprocess.TimeoutExpired:
                log.write(f"Compilation of {tex_file} timed out. Skipping to next file.\n")
                print(f"Compilation of {tex_file} timed out. Skipping to next file.")

        # Print the total number of compiled PDFs
        log.write(f"Total compiled PDFs: {compiled_count}\n")
        print(f"Total compiled PDFs: {compiled_count}")

# Paths
source_folder = "questions_tex_files"  # Folder containing .tex files
output_folder = "compiled_pdfs"        # Folder to save output .pdf files
log_file = "compilation_log.txt"        # Log file to write results

# Run the function
compile_tex_to_pdf(source_folder, output_folder, log_file)