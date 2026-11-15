import json
import os
import re
import sys

def escape_inline_code(s):
    s = s.replace("\\", "\\textbackslash{}")
    for ch in ["&", "%", "$", "#", "_", "{", "}", "~", "^"]:
        s = s.replace(ch, "\\" + ch)
    return s

def process_content(content):
    result = []
    parts = re.split(r"(```.*?```)", content, flags=re.DOTALL)
    for part in parts:
        if part.startswith("```") and part.endswith("```"):
            code = part.strip("`")
            if "\n" in code:
                code = code.split("\n", 1)[1]
            result.append("\\begin{verbatim}\n" + code.strip() + "\n\\end{verbatim}")
        else:
            text = part.replace("\n", "\n\n")
            text = re.sub(
                r"`([^`]+)`",
                lambda m: "\\texttt{" + escape_inline_code(m.group(1)) + "}",
                text,
            )
            result.append(text)
    return "\n".join(result)

def convert_json_to_tex(root_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    for dirpath, dirnames, filenames in os.walk(root_folder):
        for filename in filenames:
            match = re.match(r"question_(\d+)\.json$", filename)
            if not match:
                continue

            number = match.group(1)
            filepath = os.path.join(dirpath, filename)

            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except (json.JSONDecodeError, IOError):
                continue

            log = data.get("conversation_log", [])
            if not log:
                continue

            body_parts = []
            started = False
            for entry in log:
                role = entry.get("role")
                content = entry.get("content", "")
                reasoning = entry.get("reasoning", "")

                if not started:
                    if role == "assistant":
                        started = True
                    else:
                        continue

                if role == "user":
                    body_parts.append(
                        "\\section*{User}\n\\begin{verbatim}\n"
                        + content.strip()
                        + "\n\\end{verbatim}"
                    )
                elif role == "assistant":
                    piece = "\\section*{Assistant}\n"
                    if reasoning and reasoning.strip():
                        piece += (
                            "\\subsection*{Reasoning}\n"
                            "\\begin{quote}\\itshape\n"
                            + reasoning.strip()
                            + "\n\\end{quote}\n"
                        )
                    piece += process_content(content)
                    body_parts.append(piece)

            if not body_parts:
                continue

            body = "\n\n".join(body_parts)

            tex = (
                "\\documentclass{article}\n"
                "\\usepackage{amsmath}\n"
                "\\usepackage{amsfonts}\n"
                "\\usepackage{cancel}\n"
                "\\usepackage{asymptote}\n"
                "\\usepackage{xcolor}\n"
                "\\usepackage[margin=1in]{geometry}\n"
                "\\begin{document}\n"
                f"{body}\n"
                "\\end{document}\n"
            )

            out_path = os.path.join(output_folder, f"answer_{number}.tex")
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(tex)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python convert_llm_answers_to_tex.py <source_folder> <destination_folder>")
        sys.exit(1)

    source_path = sys.argv[1]
    destination_path = sys.argv[2]
    convert_json_to_tex(source_path, destination_path)