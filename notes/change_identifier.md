# PyDriller

## Overview

This program uses PyDriller to examine the commit history of the COMP-3110 group repository and identify commits that contain the word "fix".

It extracts Python files modified in these commits and saves the source code before and after each change. The extracted files are then passed to the driver for comparison.

## How It Works

### 1. Identifying Fix Commits

The program uses the `find_fix_commits()` function to go through the repository's commit history and search for commit messages containing the word "fix".

### 2. Extracting Python Files

The `extract_python_files()` function examines the files modified in each identified commit.

It filters for Python files and retrieves:

- `source_code_before`: the source code before the changes.
- `source_code`: the source code after the changes.

Files are skipped if either version of the source code is unavailable.

### 3. Saving Python File Versions

The `save_python_versions()` function saves both versions of each Python file.

The naming convention is:

- `filename_1.py`: source code before the changes.
- `filename_2.py`: source code after the changes.

Files are organized into separate folders based on their commit hash to keep changes from different commits separate.

### 4. Processing the Repository

The `process_repository()` function brings the different steps together. It identifies fix commits, extracts the modified Python files, saves both versions, and passes their file paths to the driver's `generate_mappings()` function.

## Requirements

- Python
- PyDriller

## Expected Output

The program produces pairs of Python files representing the source code before and after a potential bug fix. These files are passed to the driver for further comparison and analysis.
