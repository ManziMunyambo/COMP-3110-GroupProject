# Main Pipeline (`main.py`)

## Purpose

`main.py` is the entry point for the COMP 3110 **line-mapping pipeline**. It coordinates preprocessing, unchanged-line detection, candidate generation, one-to-one conflict resolution, line-split detection, complete mapping construction, addition detection, optional evaluation against XML ground truth, and filtered JSON export.

The intended task is to relate lines in an **old version** of a source file (File A) to lines in a **new version** (File B), including unchanged, modified, moved, deleted, and split lines. The pipeline also identifies newly added lines in File B that have no detected counterpart in File A.

> **Scope:** This document describes the implementation discussed for the driver, not an independently validated accuracy claim. The helper modules are called by `main.py` but are not implemented in this file.

## How to run

From the project root:

```bash
python main.py
```

Requirements visible from this file and its imports:

- Python with the project's modules available (`preprocessor`, `comparison`, `candidate_list_generation`, `conflict_resolution`, `detect_line_split`, and `evaluate`).
- `javac` and `java` on `PATH` for Java preprocessing; **Java is compiled unconditionally**, even if the selected folder contains only Python files.
- Third-party dependencies of imported modules, including **NumPy and SciPy** for Hungarian assignment and `simhash` for candidate generation.
- An existing input directory (`test2` by default) containing versioned `.py` and/or `.java` files.

Change the input folder directly in `main.py`:

```python
files_dir = Path("test2")
```

The script executes at import time because it has no `if __name__ == "__main__":` guard.

## Configuration

| Parameter | Current value | Used for |
|---|---:|---|
| `NUM_CANDIDATES` | `5` | Maximum number of candidate new lines considered per eligible old line. |
| `CANDIDATE_THRESHOLD` | `0.4` | Candidate-generation distance threshold; candidates must have a distance strictly below this value. |
| `CONFLICT_THRESHOLD` | `0.4` | Minimum acceptable conflict-resolution similarity; accepted matches must have a score **strictly greater** than `0.4`. |

These are **experimental settings**, not universal optimal values. A prior value is not necessarily the best on every test file.

## Expected input naming

The script identifies old and new versions using preprocessed filenames:

```text
<base_name>_1_preprocessed.txt     old version
<base_name>_2_preprocessed.txt     new version
```

For example, source files named `Example_1.py` and `Example_2.py` are expected to produce `Example_1_preprocessed.txt` and `Example_2_preprocessed.txt`. The actual output filenames are defined by the preprocessors, so the naming convention must agree with them. A missing counterpart is reported and skipped.

To evaluate a pair, the script looks for an optional ground-truth file at:

```text
<input_directory>/<base_name>.xml
```

## Processing flow

| Step | Operation | Module / function | Main effect |
|---|---|---|---|
| 1 | Preprocess Python or Java source | `preprocessor.PreprocessorDriver.main` or Java `preprocessor/Driver` | Produces standardized text files in `preprocessed_files/` while preserving original line positions, including blank lines. |
| 2 | Detect unchanged lines | `comparison.final_step` | Produces a JSON description of the two files and their existing matches in `diff_output/`. |
| 3 | Generate candidate mappings | `candidate_list_generation.generate_candidate_list` | Creates a shortlist of potential File B lines for each eligible File A line. |
| 4 | Resolve competing matches | `conflict_resolution.resolve_conflicts` | Uses similarity scores and Hungarian assignment to choose unique one-to-one matches or leave lines unmatched. |
| 5 | Detect line splits | `detect_line_split.detect_line_splits` | Greedily extends one-to-one matches to consecutive, available File B lines when edit distance improves. |
| 6 | Construct complete mappings | Within `main.py` | Retains unchanged matches and converts resolved mappings into scalar, list, or `-1` values. Tracks matched File B lines. |
| 6.1 | Detect newly added lines | Within `main.py` | Identifies File B lines that are not matched to any File A line. |
| 7 | Evaluate (when XML exists) | `evaluate.evaluate_tool` | Compares the complete, unfiltered mapping dictionary against the ground-truth XML. |
| 8 | Filter mappings | Within `main.py` | Retains File A lines that were not initially matched during unchanged-line detection. |
| 9 | Export predictions | `json.dump` | Writes filtered mappings and added lines to `<base_name>_revised.json` in `resolution_results/`. |

**Pipeline overview**

```text
Versioned .py / .java source files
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
    XML evaluation (optional)
              |
       Filter mappings
              |
   Export mappings and additions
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

**Current evaluation limitations:**

- The XML contains a subset of source-line mappings, so the score measures accuracy on annotated lines rather than whole-file accuracy.
- Deletions are evaluated when represented by `NEW="-1"`.
- Newly added File B lines are not evaluated by the current evaluator.
- Only the first destination of a predicted line split is compared against the XML; remaining split members are not evaluated.
- Predictions for lines absent from the XML are not scored.
- Repeated `ORIG` entries, if present, overwrite earlier entries when loaded into the ground-truth dictionary.

Including unchanged mappings can improve the measured accuracy without changing the underlying matching algorithm. A reported score is meaningful only together with the test set, ground-truth coverage, and evaluation procedure.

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