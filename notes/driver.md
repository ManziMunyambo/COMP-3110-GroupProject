# Main Pipeline (`main.py`)

## Purpose

`main.py` is the entry point for the COMP 3110 **line-mapping pipeline**. It coordinates preprocessing, unchanged-line detection, candidate generation, one-to-one conflict resolution, line-split detection, JSON export, and optional evaluation against XML ground truth.

The intended task is to relate lines in an **old version** of a source file (File A) to lines in a **new version** (File B), including cases where an old line has been split into multiple consecutive new lines.

> **Scope:** This document describes the provided implementation, not an independently validated accuracy claim. The helper modules for preprocessing, unchanged-line detection, candidate generation, and XML evaluation are called here but are not implemented in this file.

## How to run

From the project root:

```bash
python main.py
```

Requirements visible from this file and its imports:

- Python with the project's modules available (`preprocessor`, `comparison`, `candidate_list_generation`, `conflict_resolution`, `detect_line_split`, and `evaluate`).
- `javac` and `java` on `PATH` for Java preprocessing; **Java is compiled unconditionally**, even if the selected folder contains only Python files.
- Third-party dependencies of imported modules, including **NumPy and SciPy** for Hungarian assignment in `conflict_resolution.py`.
- An existing input directory (`test2` by default) containing versioned `.py` and/or `.java` files.

Change the input folder directly in `main.py`:

```python
files_dir = Path("test2")
```

The script executes at import time because it has no `if __name__ == "__main__":` guard.

## Configuration

| Parameter | Current value | Used for |
|---|---:|---|
| `NUM_CANDIDATES` | `5` | Maximum number of candidate new lines considered per old line by candidate generation (subject to that module's implementation). |
| `CANDIDATE_THRESHOLD` | `0.4` | Candidate-generation filtering threshold; its exact interpretation belongs to `candidate_list_generation.py`. |
| `CONFLICT_THRESHOLD` | `0.4` | Minimum acceptable conflict-resolution similarity; actual matches must have a score **strictly greater** than `0.4`. |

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
| 1 | Preprocess Python or Java source | `preprocessor.PreprocessorDriver.main` or Java `preprocessor/Driver` | Produces standardized text files in `preprocessed_files/`. |
| 2 | Detect unchanged lines | `comparison.final_step` | Produces a JSON description of the two files and their existing matches in `diff_output/`. |
| 3 | Generate candidate mappings | `candidate_list_generation.generate_candidate_list` | Creates a shortlist of potential File B lines for each eligible File A line. |
| 4 | Resolve competing matches | `conflict_resolution.resolve_conflicts` | Uses similarity scores and Hungarian assignment to choose unique one-to-one matches or leave lines unmatched. |
| 5 | Detect line splits | `detect_line_split.detect_line_splits` | Greedily extends one-to-one matches to consecutive, available File B lines when edit distance improves. |
| 6 | Construct final mappings | Within `main.py` | Converts internal mappings into scalar, list, or `-1` output values. |
| 7 | Export predictions | `json.dump` | Writes `<base_name>_revised.json` to `resolution_results/`. |
| 8 | Evaluate (when XML exists) | `evaluate.evaluate_tool` | Compares the exported JSON against the corresponding ground-truth XML. |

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
       Final JSON mapping
              |
    XML evaluation (optional)
```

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
            2: {"content": "world", "context": "", "hamming_distance": 0.4},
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

## Exported JSON format

The final reconstruction code follows these rules for each File A line:

| Condition | JSON value | Interpretation |
|---|---|---|
| Step 5 returns exactly one new line | `"1": 1` | One-to-one mapping |
| Step 5 returns multiple new lines | `"1": [1, 2]` | One-to-many line split |
| No Step 5 mapping **and** `file_A` has `matching_line == -1` | `"1": -1` | No mapping found |
| No Step 5 mapping **and** `file_A` has `matching_line != -1` | **No key emitted** | Important current behavior; unchanged matches are not explicitly copied here |

Illustrative output:

```json
{
    "1": [1, 2],
    "3": 4,
    "5": -1
}
```

The `main.py` code does **not explicitly reinsert the unchanged mappings from Step 2** into `final_mapping`. Whether this is correct depends on the expected output contract and how the comparison step encodes those lines. It should be checked before claiming that the exported file includes **all** old-line mappings.

## Outputs and directories

| Directory | Contents |
|---|---|
| `preprocessed_files/` | Standardized source-file representations |
| `diff_output/` | JSON output of unchanged-line detection |
| `resolution_results/` | Final predicted mapping JSON files (`*_revised.json`) |

Directories are created if necessary. The script tracks files generated in its **current run** to avoid pairing stale preprocessed files, but does **not** clear old files already present in output directories.

## Evaluation

If `<base_name>.xml` exists in the input directory, `main.py` calls:

```python
evaluate_tool(xml_path, output_path)
```

The ground truth is used at this **final evaluation** stage, not in candidate generation, conflict resolution, or split detection. The exact metric(s), XML coverage, and handling of omitted keys are defined in `evaluate.py`, not in `main.py`. Consequently, a reported accuracy is meaningful only together with the test set, ground-truth coverage, and evaluation procedure.

## Planned Improvements / Next Steps

- **Detect newly added lines in File B:** Add a second loop during final mapping construction to identify File B lines whose `matching_line` is `-1` and which are not present in any of the new-line lists in `revised`. These lines represent additions with no detected counterpart in File A. Determine how additions should be represented in the final JSON.
- **Experiment with thresholds:** Test different values of `CANDIDATE_THRESHOLD` and `CONFLICT_THRESHOLD` to determine which settings improve mapping accuracy across the test files. Record the results for comparison.
- **Evaluate the complete mapping:** Construct or retain the full mapping before applying output filtering, including unchanged mappings from Step 2, and pass the unfiltered mapping to the evaluation function. Update the evaluation interface as needed to support this while keeping the exported JSON format separate.
