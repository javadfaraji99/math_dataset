import json
import os
import re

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
            text = re.sub(
                r"<thought>(.*?)</thought>",
                r"\\begin{quote}\\itshape\\textbf{Thought:}\\\\\n\1\n\\end{quote}",
                text,
                flags=re.DOTALL,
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

            messages = data.get("messages", [])
            if not messages:
                continue

            first_user_idx = None
            for i, msg in enumerate(messages):
                if msg.get("role") == "user":
                    first_user_idx = i
                    break

            if first_user_idx is None:
                continue

            body_parts = []
            for msg in messages[first_user_idx + 1:]:
                role = msg.get("role")
                content = msg.get("content", "")
                if role == "user":
                    body_parts.append(
                        "\\section*{User}\n\\begin{verbatim}\n"
                        + content.strip()
                        + "\n\\end{verbatim}"
                    )
                elif role == "assistant":
                    body_parts.append("\\section*{Assistant}\n" + process_content(content))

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
    convert_json_to_tex("/home/javad/Desktop/supernova/result_level_5_gemma_200_TLs0_user_v3.9python_token_limitation_t1", "/home/javad/Desktop/copy/project_dataset/math_dataset/llm_answers")