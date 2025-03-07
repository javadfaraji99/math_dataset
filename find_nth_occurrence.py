def find_nth_occurrence(file_path, word, n):
    count = 0  # Counter for word occurrences
    line_number = 0  # Track the line number
    position = -1  # Position of the occurrence

    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            for line in file:
                line_number += 1
                words = line.split()  # Split the line into words
                for i, w in enumerate(words):
                    if w == word:
                        count += 1
                        if count == n:  # Check if it's the nth occurrence
                            position = (line_number, i + 1)  # Line and word position
                            break
                if count == n:
                    break

        if position != -1:
            print(f"The {n}th occurrence of '{word}' is at line {position[0]}, word {position[1]}.")
        else:
            print(f"The word '{word}' does not occur {n} times in the file.")
    except FileNotFoundError:
        print("The file was not found. Please check the file path.")
    except Exception as e:
        print(f"An error occurred: {e}")


# Usage
file_path = "math_dataset.tex"  # Replace with your file path
word_to_find = "\\section*{Solution}"  # Replace with the word you want to search for
nth_occurrence = 10020  # Replace with the occurrence number you're looking for

find_nth_occurrence(file_path, word_to_find, nth_occurrence)
