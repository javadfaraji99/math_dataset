import os
import subprocess

def compile_tex_to_pdf(source_folder, output_folder):
    # Create the output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Get all .tex files in the source folder
    tex_files = [f for f in os.listdir(source_folder) if f.endswith('.tex')]

    # Compile each .tex file to a .pdf
    a = 0
    for tex_file in tex_files:
        tex_path = os.path.join(source_folder, tex_file)
        pdf_name = os.path.splitext(tex_file)[0] + ".pdf"
        pdf_path = os.path.join(output_folder, pdf_name)

        # print(f"Compiling {tex_file}...")

        # Run pdflatex to compile the .tex file
        try:
            result = subprocess.run(
                ["pdflatex", "-output-directory", output_folder, tex_path],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=0.5  # timeout in seconds
            )
            a+=1
            # Check if the PDF was generated

            # print(f"Generated: {pdf_path}")

        except subprocess.CalledProcessError as e:
            print(f"Error compiling {tex_file}:\n{e.stderr.decode()}")
        except subprocess.TimeoutExpired:
            print(f"Compilation of {tex_file} timed out. Skipping to next file.")

    print(f'number of pdfs generated {a}')

# Paths
source_folder = "questions_tex_files"  # Folder containing .tex files
output_folder = "compiled_pdfs"        # Folder to save output .pdf files

# Run the function
compile_tex_to_pdf(source_folder, output_folder)