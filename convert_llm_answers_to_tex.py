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

def build_tex(body):
    return (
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

def write_tex(output_folder, number, body):
    out_path = os.path.join(output_folder, f"answer_{number}.tex")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(build_tex(body))

def render_reasoning(reasoning):
    if not reasoning or not reasoning.strip():
        return ""
    return (
        "\\subsection*{Reasoning}\n"
        "\\begin{quote}\\itshape\n"
        + reasoning.strip()
        + "\n\\end{quote}\n"
    )

def convert_conversation_json(root_folder, output_folder):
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
                    piece += render_reasoning(reasoning)
                    piece += process_content(content)
                    body_parts.append(piece)

            if not body_parts:
                continue

            write_tex(output_folder, number, "\n\n".join(body_parts))

def convert_response_json(root_folder, output_folder):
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

            reasoning = data.get("reasoning", "")
            response = data.get("response", "")

            if not response or not response.strip():
                continue

            body_parts = []
            body_parts.append("\\section*{Assistant}\n")
            reasoning_tex = render_reasoning(reasoning)
            if reasoning_tex:
                body_parts.append(reasoning_tex)
            body_parts.append(process_content(response))

            write_tex(output_folder, number, "\n\n".join(body_parts))

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python convert_llm_answers_to_tex.py <type> <source_folder> <destination_folder>")
        print("  type: 'conversation' or 'response'")
        sys.exit(1)

    json_type = sys.argv[1]
    source_path = sys.argv[2]
    destination_path = sys.argv[3]

    if json_type == "conversation":
        convert_conversation_json(source_path, destination_path)
    elif json_type == "response":
        convert_response_json(source_path, destination_path)
    else:
        print(f"Unknown type '{json_type}'. Use 'conversation' or 'response'.")
        sys.exit(1)