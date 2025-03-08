import os

def count_pdf_files(folder_path):
    # Initialize a counter for PDF files
    pdf_count = 0

    # Iterate through all files in the specified folder
    for filename in os.listdir(folder_path):
        if filename.endswith('.pdf'):
            pdf_count += 1  # Increment the counter for each PDF file

    return pdf_count

# Specify the folder path
folder_path = "./compiled_pdfs"  # Change this to your folder path

# Count PDF files
pdf_file_count = count_pdf_files(folder_path)

# Print the result
print(f"Total PDF files in '{folder_path}': {pdf_file_count}")