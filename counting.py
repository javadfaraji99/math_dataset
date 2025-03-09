import os
import re

def count_pdfs_in_directory(directory, count_array):
    """ Count PDF files in the specified directory and update the count array. """
    for filename in os.listdir(directory):
        if filename.endswith('.pdf'):
            # Extract the number from the filename (assuming format like question_X.pdf)
            match = re.search(r'question_(\d+)', filename)
            if match:
                question_number = int(match.group(1))
                if 1 <= question_number <= len(count_array):
                    count_array[question_number - 1] += 1

def count_numbers_from_log_file(log_file, count_array):
    """ Count occurrences of numbers from the compilation log file. """
    with open(log_file, 'r') as log:
        for line in log:
            # Find all numbers in the line
            numbers = re.findall(r'\d+', line)
            for number in numbers:
                question_number = int(number)
                if 1 < question_number <= len(count_array):
                    count_array[question_number - 1] += 1  # Increment for each occurrence

# Initialize a count array with 12500 elements
count_array = [0] * 12500

# Path to the compiled PDFs and the log file
pdf_directory = "compiled_pdfs"
log_file = "compilation_log.txt"

# Count PDFs in the compiled_pdfs directory
count_pdfs_in_directory(pdf_directory, count_array)

# Count numbers from the compilation log file
count_numbers_from_log_file(log_file, count_array)

# Find indices where count is not equal to 1
not_one_indices = [i for i, count in enumerate(count_array) if count != 1]

# Print the results
print(f"Indices with counts not equal to 1: {not_one_indices}")
print(f"Total count of indices not equal to 1: {len(not_one_indices)}")