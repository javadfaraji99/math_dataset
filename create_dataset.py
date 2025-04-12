import os
import re

def split_tex_file(input_file, output_folder):
    # Create the output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Read the input .tex file
    with open(input_file, 'r') as file:
        content = file.read()

    content = content.replace("[asy]", "\\begin{asy}")
    content = content.replace("[/asy]", "\\end{asy}")
    # Regex to split the content into problem-solution pairs
    problem_solution_pattern = re.compile(
        r"(\\section\*{Problem}.*?)(\\section\*{Solution}.*?)(?=(\\section\*{Problem}|\\end\{document\}))", 
        re.DOTALL
    )
    # Append the last problem-solution pair manually
    matches = problem_solution_pattern.findall(content + r"\section*{Problem}")
    print(len(matches))
    for i, (problem, solution, _) in enumerate(matches, start=1):
        # Check if the content contains Asymptote environment
        contains_asy = "\\begin{asy}" in problem or "\\begin{asy}" in solution

        # Create the preamble with conditional inclusion of asymptote package
        preamble = (
            "\\documentclass{article}\n"
            "\\usepackage{amsmath}\n"
        )
        if contains_asy:
            preamble += "\\usepackage{asymptote}\n"

        preamble += "\\begin{document}\n"

        # Create the content for an individual .tex file
        individual_tex = (
            f"{preamble}"
            f"{problem.strip()}\n\n"
            f"{solution.strip()}\n"
            "\\end{document}"
        )
        # Write the content to a new .tex file
        output_file = os.path.join(output_folder, f"question_{i}.tex")
        with open(output_file, 'w') as out_file:
            out_file.write(individual_tex)

        # print(f"Generated: {output_file}")

# Input .tex file and output folder
input_tex_file = "math_dataset.tex"  # Replace with your input .tex file
output_directory = "questions_tex_files"  # Folder to store individual .tex files

# Run the function
split_tex_file(input_tex_file, output_directory)