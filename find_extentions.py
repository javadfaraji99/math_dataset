import os

def find_file_extensions(folder_path):
    extensions = set()
    
    # Iterate over all files in the specified folder
    for filename in os.listdir(folder_path):
        if os.path.isfile(os.path.join(folder_path, filename)):
            # Split the filename to get the extension
            _, ext = os.path.splitext(filename)
            extensions.add(ext.lower())  # Add extension to the set (lowercase for uniformity)

    return extensions

# Specify the folder path
folder_path = './compiled_pdfs'  # Change this to your folder path

# Find and print the different extensions
file_extensions = find_file_extensions(folder_path)
print("Different file extensions found:")
for ext in file_extensions:
    print(ext)