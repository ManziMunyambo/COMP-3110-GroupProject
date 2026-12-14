# Main Pipeline (`main.py`)

## Purpose

`main.py` is the entry point for the COMP 3110 **line-mapping pipeline**. It coordinates preprocessing, unchanged-line detection, candidate generation, one-to-one conflict resolution, line-split detection, complete mapping construction, addition detection, terminal display, filtered JSON export, and optional evaluation against XML ground truth.

The intended task is to relate lines in an **old version** of a source file (File A) to lines in a **new version** (File B), including unchanged, modified, moved, deleted, and split lines. The pipeline also identifies newly added lines in File B that have no detected counterpart in File A.

The driver supports both dataset-based execution and individual file comparisons through command-line arguments.

The `track_lines(old_file_path, new_file_path)` function accepts two source file paths, executes the line-tracking pipeline, displays the complete mappings on the screen, and returns the final mapping dictionary.

> **Scope:** This document describes the driver implementation, not an independently validated accuracy claim. The helper modules are called by `main.py` but are not implemented in this file.

## How to run

Execute the following commands from the project root.

### Execution modes

| Command | Description |
|---|---|
| `python main.py --bug` | Process file pairs in `bug_files/`. |
| `python main.py --custom` | Process file pairs in `dataset/`. |
| `python main.py --benchmark` | Process file pairs in `benchmark/`. |
| `python main.py --file_paths "old.java" "new.java"` | Compare two explicitly specified source files. |
| `python main.py --help` | Display available command-line arguments. |

The execution modes are mutually exclusive. Exactly one mode must be selected.

Individual file comparisons support relative and absolute file paths, including files located in different directories.

```bash
python main.py --file_paths "v1/Main.java" "v2/Main.java"
```

### Programmatic usage

The line-tracking technique can also be called directly from another Python module:

```python
from main import track_lines

final_mapping = track_lines("old.java", "new.java")
```

The function displays the complete mappings on the screen and returns the unfiltered mapping dictionary.

### Requirements

- Python with the project's modules available (`preprocessor`, `comparison`, `candidate_list_generation`, `conflict_resolution`, `detect_line_split`, and `evaluate`).
- `javac` and `java` on `PATH` when processing Java files. Java compilation is performed only for Java file pairs.
- Third-party dependencies of imported modules, including NumPy, SciPy, and `simhash`.
- Valid input files or an existing dataset directory, depending on the selected execution mode.

The script uses an `if __name__ == "__main__":` guard, allowing `track_lines()` to be imported without triggering command-line execution.

## Configuration

| Parameter | Current value | Used for |
|---|---:|---|
| `NUM_CANDIDATES` | `5` | Maximum number of candidate new lines considered per eligible old line. |
| `CANDIDATE_THRESHOLD` | `0.4` | Candidate-generation distance threshold; candidates must have a distance strictly below this value. |
| `CONFLICT_THRESHOLD` | `0.4` | Minimum acceptable conflict-resolution similarity; accepted matches must have a score **strictly greater** than `0.4`. |

These are **experimental settings**, not universal optimal values. A prior value is not necessarily the best on every test file.

## Expected input naming

### Dataset mode

The driver identifies old and new versions using the original source filenames:

```text
<base_name>_1.java     old version
<base_name>_2.java     new version

<base_name>_1.py       old version
<base_name>_2.py       new version
```

Both versions must have the same file extension. A missing counterpart is reported and skipped.

To evaluate a pair, the driver looks for an optional ground-truth XML file at:

```text
<input_directory>/<base_name>.xml
```

### Individual file mode

When using `--file_paths`, the `_1` and `_2` naming convention is not required.

The first path represents File A (the old version), and the second path represents File B (the new version).

Both files must exist and have the same supported file extension (`.py` or `.java`).

### Temporary preprocessing files

Each file pair is preprocessed independently. Generated preprocessed files are moved into a temporary directory using distinct filenames to prevent collisions when the original files have identical names.

The temporary directory is automatically removed after unchanged-line detection.

## Processing flow

| Step | Operation | Module / function | Main effect |
|---|---|---|---|
| 0 | Parse arguments and identify file pairs | `argparse` / `main()` | Selects a dataset or two individual source files. |
| 1 | Preprocess Python or Java source | `preprocessor.PreprocessorDriver.main` or Java `preprocessor/Driver` | Produces standardized temporary text files while preserving original line positions, including blank lines. |
| 2 | Detect unchanged lines | `comparison.final_step` | Produces a JSON description of the two files and their existing matches in `diff_output/`. |
| 3 | Generate candidate mappings | `candidate_list_generation.generate_candidate_list` | Creates a shortlist of potential File B lines for each eligible File A line. |
| 4 | Resolve competing matches | `conflict_resolution.resolve_conflicts` | Uses similarity scores and Hungarian assignment to choose unique one-to-one matches or leave lines unmatched. |
| 5 | Detect line splits | `detect_line_split.detect_line_splits` | Greedily extends one-to-one matches to consecutive, available File B lines when edit distance improves. |
| 6 | Construct complete mappings | `track_lines()` | Retains unchanged matches and converts resolved mappings into scalar, list, or `-1` values. Tracks matched File B lines. |
| 6.1 | Detect newly added lines | `track_lines()` | Identifies File B lines that are not matched to any File A line. |
| 6.2 | Display complete mappings | `track_lines()` | Prints all detected mappings, including unchanged lines, and displays additions separately. |
| 8 | Filter mappings | `track_lines()` | Retains File A lines that were not initially matched during unchanged-line detection. |
| 9 | Export predictions | `json.dump` | Writes filtered mappings and added lines to `<base_name>_revised.json` in `resolution_results/`. |
| 7 | Evaluate (when XML exists) | `evaluate.evaluate_tool` | Compares the complete, unfiltered mapping dictionary returned by `track_lines()` against the ground-truth XML. |

**Pipeline overview**

```text
Command-line arguments / Direct function call
                    |
          Identify file pairs
                    |
    track_lines(old_file_path, new_file_path)
                    |
              Preprocessing
                    |
        Unchanged-line detection
                    |
            Candidate ranking
                    |
      Hungarian conflict resolution
                    |
          Line-split detection
                    |
       Complete mapping construction
                    |
            Addition detection
                    |
        Display complete mappings
                    |
             Filter mappings
                    |
       Export mappings and additions
                    |
          Return final_mapping
                    |
       XML evaluation (dataset only)
```

### Line-number preservation

Blank lines must be preserved during preprocessing because the benchmark XML uses original source line numbers. Removing blank lines would shift the indices assigned during comparison, making otherwise correct content matches appear incorrect during evaluation.

Java preprocessing trims leading and trailing whitespace, while Python preprocessing retains indentation and trims trailing whitespace. Neither preprocessor should remove entire blank lines under the current line-numbering design.

## Data passed between steps

Step 2's JSON is loaded as:

```python
file_overview = json.load(file)
file_A = file_overview["file_A"]
file_B = file_overview["file_B"]
```

The following shape is assumed by the later code (additional fields may exist):

```python
file_A = {
    "1": {"content": "Hello world", "context": "", "matching_line": -1}
}
file_B = {
    "1": {"content": "Hello", "context": "", "matching_line": -1},
    "2": {"content": "world", "context": "", "matching_line": -1}
}
```

`matching_line == -1` is treated as **not already matched** in downstream logic. When a File B line has a non-`-1` value, `detect_line_splits()` treats it as occupied by the unchanged-line detection step.

Step 3 returns a nested candidate dictionary, e.g.:

```python
candidates_FileA = {
    1: {
        "content": "Hello world",
        "context": "",
        "candidate_list": {
            1: {"content": "Hello", "context": "", "hamming_distance": 0.3},
            2: {"content": "world", "context": "", "hamming_distance": 0.35},
        },
    }
}
```

Step 4 returns one-to-one assignments:

```python
resolved = {1: 1}
```

Step 5 returns lists, allowing splits:

```python
revised = {1: [1, 2]}
```

## Complete mapping construction

Step 6 constructs `final_mapping`, which includes every File A line represented in `file_A`, including those already matched during Step 2.

| Condition | Mapping example | Interpretation |
|---|---|---|
| Step 5 returns exactly one new line | `"1": 1` | One-to-one mapping |
| Step 5 returns multiple new lines | `"1": [1, 2]` | One-to-many line split |
| No Step 5 mapping and `matching_line == -1` | `"1": -1` | No mapping found (predicted deletion) |
| No Step 5 mapping and `matching_line != -1` | `"1": 3` | Retain the existing match from Step 2, even if the line number changed |

For example, assuming Step 2 matched old lines 1 and 5 and subsequent stages resolved old lines 2 and 3:

```python
final_mapping = {
    "1": 1,       # Initially matched unchanged line
    "2": 3,       # Modified or otherwise initially unmatched line
    "3": [4, 5],  # Line split
    "4": -1,      # No mapping found
    "5": 7        # Initially matched line with a shifted position
}
```

Unlike the previous driver, the complete mapping explicitly retains unchanged mappings. This prevents annotated unchanged lines from being omitted during evaluation.

### Detect newly added lines in File B

During final mapping construction, `matched_lines_B` tracks all File B line numbers assigned to File A lines, including unchanged matches, one-to-one matches, and every member of a detected split. Deleted lines do not contribute to the set.

For the example above:

```python
matched_lines_B = {1, 3, 4, 5, 7}
```

Step 6.1 iterates through File B and identifies lines with no corresponding detected match in File A:

```python
added_lines = []

for new_line in file_B:
    if int(new_line) not in matched_lines_B:
        added_lines.append(int(new_line))

added_lines.sort()
```

If File B contains lines 1 through 7, the result is:

```python
added_lines = [2, 6]
```

Additions are stored separately because the keys in `final_mapping` refer to File A line numbers, whereas `added_lines` refers to File B line numbers. Combining them as ordinary line-number keys could overwrite existing File A mappings.

Addition detection depends on the accuracy of earlier matching stages: an incorrect match may hide an actual addition, and a missed match may incorrectly produce a deletion and an addition. Blank lines present in `file_B` are also eligible for this classification.

## Evaluation

If `<base_name>.xml` exists in the input directory, Step 7 calls:

```python
evaluate_tool(xml_path, final_mapping)
```

Evaluation occurs **before filtering and JSON export**, ensuring that all predicted File A mappings are available for comparison with the XML. The evaluator accepts a dictionary directly, avoiding the need to write and reload an intermediate JSON file. It also retains support for standalone evaluation using a flat mapping JSON file.

The ground truth is used at the final evaluation stage, not in candidate generation, conflict resolution, or split detection.

The evaluator reads `LOCATION` entries under `VERSION NUMBER="2"` and compares predicted destinations against the annotated `ORIG` and `NEW` values. Accuracy is calculated as:

```text
Accuracy = (Correct annotated mappings / Total annotated mappings) * 100
```

Evaluation results are written to `evaluation_results/<base_name>_results.txt`.

## Filtering and exported JSON format

After evaluation, Step 8 constructs a separate `filtered_mapping` dictionary:

```python
filtered_mapping = {}

for old_line, new_lines in final_mapping.items():
    if int(file_A[old_line]["matching_line"]) == -1:
        filtered_mapping[old_line] = new_lines
```

This retains initially unmatched File A lines, including predicted modifications, splits, deletions, and moves that were not matched during Step 2.

Lines already identified as unchanged are excluded, even when their line numbers differ between versions. Consequently, the filter does not guarantee that every genuine relocation is reported, nor does it independently distinguish a genuine relocation from a positional shift caused by an insertion or deletion.

Step 9 combines the filtered mappings and added lines into a single JSON object:

```python
output_data = {
    "mappings": filtered_mapping,
    "added_lines": added_lines
}
```

Illustrative output for the complete mapping example above:

```json
{
    "mappings": {
        "2": 3,
        "3": [4, 5],
        "4": -1
    },
    "added_lines": [2, 6]
}
```

| Field | Interpretation |
|---|---|
| `mappings` | File A line numbers mapped to a single File B line, a list of File B lines, or `-1` when no match is found. Only initially unmatched File A lines are included. |
| `added_lines` | Sorted list of File B line numbers with no detected counterpart in File A. |

The complete `final_mapping` is used internally for evaluation and is not exported separately by the current driver. The revised JSON is intended for reporting detected changes, not as a complete evaluation input.

> **Compatibility:** The exported JSON now uses a wrapper object rather than the previous flat mapping format. The standalone evaluator currently expects a flat mapping JSON and cannot directly evaluate this wrapper. The direct dictionary call from `main.py` avoids this issue.

## Terminal output

The complete mapping dictionary is displayed on the screen after final mapping construction and addition detection.

For example:

```text
Old file line       New file line
----------------------------------------
1                   1
2                   3
3                   [4, 5]
4                   -1
5                   7
----------------------------------------
Added lines in new file: [2, 6]
```

The displayed mappings include unchanged, modified, moved, split, and unmatched lines.

Line numbers use one-based indexing. A value of `-1` indicates that no corresponding line was detected in File B.

Unlike the exported JSON, terminal output includes lines that were already matched during unchanged-line detection.

Newly added lines in File B are displayed separately.


## Outputs and directories

| Directory | Contents |
|---|---|
| `preprocessed_files/` | Standardized source-file representations |
| `diff_output/` | JSON output of unchanged-line detection |
| `resolution_results/` | Filtered mapping and addition JSON files (`*_revised.json`) |
| `evaluation_results/` | Evaluation summaries and mapping errors (`*_results.txt`) when XML is available |

Directories are created if necessary. The script tracks files generated in its **current run** to avoid pairing stale preprocessed files, but does **not** clear old files already present in output directories. Existing outputs for the same base name may be overwritten on subsequent runs.

## Planned Improvements / Next Steps

- **Experiment with thresholds:** Test different values of `CANDIDATE_THRESHOLD` and `CONFLICT_THRESHOLD` to determine which settings improve mapping accuracy across the test files. Record the results for comparison and use separate validation data where possible.