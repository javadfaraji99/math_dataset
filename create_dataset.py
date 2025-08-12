import os
import re

def process_asy_blocks(text):
    # This regex finds each asy block between \begin{asy} and \end{asy}
    pattern = re.compile(r'\\begin{asy}(.*?)\\end{asy}', re.DOTALL)

    def format_asy_block(match):
        content = match.group(1).strip()

        # Replace "Circle" with "circle"
        content = content.replace("Circle", "circle")

        # Split by semicolon and clean up lines
        lines = [line.strip() for line in content.split(";") if line.strip()]
        lines = [line + ";" for line in lines]  # Add semicolon to each

        # Add 'import graph;' at the top if not already there
        if not any("import graph" in line for line in lines):
            lines.insert(0, "import graph;")

        # Join with newlines and add blank lines before and after block
        formatted_block = "\n\n\\begin{asy}\n" + "\n".join(lines) + "\n\\end{asy}\n\n"
        return formatted_block

    return pattern.sub(format_asy_block, text)


def split_tex_file(input_file, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    with open(input_file, 'r', encoding='utf-8') as file:
        content = file.read()

    # Replace [asy] and [/asy] with proper LaTeX environments
    content = content.replace("[asy]", "\\begin{asy}").replace("[/asy]", "\\end{asy}")
    content = process_asy_blocks(content)

    # Pattern to find problem-solution pairs
    problem_solution_pattern = re.compile(
        r"(\\section\*{Problem}.*?)(\\section\*{Solution}.*?)(?=(\\section\*{Problem}|\\end\{document\}))",
        re.DOTALL
    )
    matches = problem_solution_pattern.findall(content + r"\section*{Problem}")
    print(f"Found {len(matches)} problem-solution pairs.")

    for i, (problem, solution, _) in enumerate(matches, start=1):
        preamble = (
            "\\documentclass{article}\n"
            "\\usepackage{amsmath}\n"
            "\\usepackage{amsfonts}\n"
            "\\usepackage{cancel}\n"
            "\\usepackage{asymptote}\n"
            "\\usepackage{xcolor}\n"
            "\\begin{document}\n"
        )

        individual_tex = (
            f"{preamble}"
            f"{problem.strip()}\n\n"
            f"{solution.strip()}\n"
            "\\end{document}"
        )

        output_file = os.path.join(output_folder, f"question_{i}.tex")
        with open(output_file, 'w', encoding='utf-8') as out_file:
            out_file.write(individual_tex)

        # print(f"Generated: {output_file}")

# Input and output paths
input_tex_file = "math_dataset.tex"
output_directory = "questions_tex_files"

# Run
split_tex_file(input_tex_file, output_directory)
