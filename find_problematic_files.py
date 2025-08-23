import os

def find_problematic_files(tex_folder, log_file):
    bad_phrase = "Counting & Probability"
    matched_files = []

    for fname in os.listdir(tex_folder):
        if fname.endswith(".tex"):
            path = os.path.join(tex_folder, fname)
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
                if bad_phrase in content:
                    matched_files.append(fname)

    print(f"Found {len(matched_files)} .tex files with the phrase '{bad_phrase}'")

    with open(log_file, "r", encoding="utf-8") as f:
        failed_files = {line.strip() for line in f if line.strip()}

    missing = [f for f in matched_files if f in failed_files]

    print(f"Out of {len(matched_files)} problematic files, {len(missing)} failed compilation.")
    # print("They are:")
    # for f in missing:
    #     print(f)


tex_folder = "questions_tex_files"
log_file = "compilation_log.txt"

find_problematic_files(tex_folder, log_file)
