# File Comparison

comparison.py compares two versions of a file to identify lines that have remained unchanged and lines that have been modified or added.

It uses Python's `difflib` module to compare the files and creates a dictionary containing the content of each line, its matching line in the other file, and its surrounding context when no match is found.

The results are saved in a JSON file so they can be used by Ashlynn's candidate list step.

## How It Works

### 1. Reading the Files

The `read_lines()` function opens a file, reads its contents line by line, and stores each line in a list.

The newline character at the end of each line is removed.

### 2. Building the Dictionaries

The `build_dictionary()` function creates a dictionary for each file.

Each line is assigned a line number and stores three pieces of information:

- `content`: the actual text of the line.
- `matching_line`: the corresponding line number in the other file. It starts at `-1` when no match has been found.
- `context`: surrounding lines that help identify where an unmatched line belongs.

### 3. Comparing the Files

The `fill_in_matches()` function uses `difflib.Differ()` to compare the two lists of lines.

It identifies:

- Lines that appear in both files.
- Lines that only appear in the original file.
- Lines that only appear in the updated file.

When a line is found in both files, its matching line number is recorded in both dictionaries.

### 4. Adding Context

The `add_context()` function adds surrounding lines to lines that do not have a match.

The `CONTEXT_SIZE` variable determines how many lines above and below an unmatched line are included. The current value is set to 2.

This provides additional information about where an unmatched line appears in the file.

### 5. Saving the Results

The `final_step()` function brings the comparison process together.

It reads both files, builds their dictionaries, identifies matching lines, adds context to unmatched lines, and combines the results into one output dictionary.

The results are saved as a JSON file containing:

- `file_A`: information about the first file.
- `file_B`: information about the second file.

The JSON output is formatted using an indentation of 2 spaces to make it easier to read.

## Modules Used

- `difflib`: Used to compare the lines in both files.
- `json`: Used to save the comparison results in JSON format.

## Expected Output

The program generates a JSON file containing the line-by-line comparison of both file versions. Matching line numbers and surrounding context are included to help the next stage identify potential changes for further analysis.
