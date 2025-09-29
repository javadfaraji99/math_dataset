import os
import re

def process_asy_blocks(text):
    pattern = re.compile(r'\\begin{asy}(.*?)\\end{asy}', re.DOTALL)

    def format_asy_block(match):
        content = match.group(1).strip()

        content = content.replace("Circle", "circle")
        content = content.replace("import graph", "")
        content = content.replace("import cse5", "")
        content = content.replace("import olympiad", "")

        has_xaxis = re.search(r'xaxis', content, re.IGNORECASE)
        has_yaxis = re.search(r'yaxis', content, re.IGNORECASE)

        lines = [line.strip() for line in content.split(";") if line.strip()]
        lines = [line + ";" for line in lines]

        lines.insert(0,"size(6cm);")
        lines.insert(0,"currentpicture.fit();")
        lines.insert(0,"import olympiad;")
        
        if not (has_xaxis or has_yaxis):
            lines.insert(0, "import cse5;")


        formatted_block = "\n\\leavevmode \\\\\n\\begin{asy}\n" + "\n".join(lines) + "\n\\end{asy}\n\\leavevmode\\\\\n"
        return formatted_block

    return pattern.sub(format_asy_block, text)


def split_tex_file(input_file, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    with open(input_file, 'r', encoding='utf-8') as file:
        content = file.read()

    content = content.replace("[asy]", "\\begin{asy}").replace("[/asy]", "\\end{asy}").replace("Counting & Probability","Counting \\& Probability")
    content = process_asy_blocks(content)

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

input_tex_file = "math_dataset.tex"
output_directory = "questions_tex_files"

split_tex_file(input_tex_file, output_directory)
