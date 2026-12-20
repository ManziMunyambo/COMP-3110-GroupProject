 Line Split Detection (`detect_line_split.py`)

## Purpose

`detect_line_split.py` implements **Step 5: Line Split Detection** in the COMP 3110 line-mapping pipeline. It examines whether a single old File A line corresponds to **multiple consecutive lines** in new File B.

The detector starts from Step 4's one-to-one Hungarian assignments and greedily extends a match **forward** when appending the next available File B line gives a **strictly smaller normalized Levenshtein distance (NLD)** to the original old line.

Unlike the older documentation, this version imports text normalization and normalized Levenshtein from `similarity_utils.py`; they are **not implemented inside `detect_line_split.py`**. Ground-truth evaluation is handled separately by `evaluate.py` through `main.py`.

## Public interface

```python
from detect_line_split import detect_line_splits

revised = detect_line_splits(candidates_FileA, resolved, FileB)
```

Optional keyword-only argument:

```python
revised = detect_line_splits(
    candidates_FileA, resolved, FileB, max_split_lines=5
)
```

`max_split_lines=None` by default, so there is no explicit length cap beyond occupied/missing lines or failure to improve similarity. When set, `max_split_lines` includes the **initial** matched line.

## Inputs

### 1. `candidates_FileA`: Step 3 candidate dictionary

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

- The detector uses the **old line number** and the old line's `content`.
- It does **not** use the candidate `context`, `hamming_distance`, or even the nested `candidate_list` contents to decide which adjacent lines to append.
- Only old lines present **both** here and in `resolved` are eligible for expansion.
- JSON string keys are converted to integers for the outer dictionary.

### 2. `resolved`: Step 4 one-to-one matches

```python
resolved = {1: 1}
```

- Each old line has **one** assigned new line at this stage.
- A value may be an integer, a numeric string, or a **single-element** list/tuple; the function converts it into a one-element list.
- Multiple assigned new lines for one old line cause a `ValueError`.
- Duplicate File B assignments across old lines also cause a `ValueError`.
- Each assigned File B line must exist in `FileB`.
- All valid `resolved` entries are returned, including those whose old lines are absent from `candidates_FileA`, but only entries present in `candidates_FileA` are tested for expansion.

### 3. `FileB`: the complete new-file dictionary

```python
FileB = {
    1: {"content": "Hello", "matching_line": -1, "context": ""},
    2: {"content": "world", "matching_line": -1, "context": ""},
}
```

The detector needs the **entire File B**, not only the top-N candidates. A potential adjacent split line may have been excluded from candidate generation but can still be considered here.

- `content` is used for scoring concatenated lines.
- The integer line numbers define consecutive lines (next line = current line + 1).
- `matching_line != -1` means **already matched in Step 2**, so the File B line is **reserved** and cannot be added to a split.
- `context` is not used directly.

**Important sentinel assumption:** the current implementation uses the exact test `line_data["matching_line"] != -1` to reserve unchanged File B lines. A value such as `None` is **also** treated as occupied, because `None != -1` is true. Supply `-1` for genuinely unmatched File B lines.

## How detection works

1. Normalize the input dictionary keys to integer line numbers.
2. Convert all Hungarian assignments into `[new_line]` lists, validating their shape and existence.
3. Mark every Hungarian-assigned new line as occupied; reject conflicting assignments.
4. **Also reserve File B lines whose `matching_line != -1`**, representing unchanged matches from Step 2. Reject overlap with a Hungarian assignment.
5. For each eligible old line, score its original content against the initially assigned File B line using NLD.
6. Try `next_line = last_accepted_new_line + 1`.
7. Stop if that line is absent or occupied. Otherwise concatenate its normalized content (with a single separating space), and compute the new NLD.
8. **Accept** the extension only if `new_score < best_score` (strict improvement). Mark the new line as occupied and continue.
9. Stop on equal/worse NLD, an occupied/missing line, or the optional maximum length. Return the revised mappings.

The algorithm is **greedy and forward-only**. It does not search backward, skip line numbers, reconsider the starting Hungarian match, or accept a temporarily worse extension in the hope of improving later.

## Similarity measure: normalized Levenshtein distance

The helpers are imported as:

```python
from similarity_utils import normalized_levenshtein, normalize_line
```

Conceptually, Levenshtein distance measures the minimum character insertions, deletions, and substitutions to transform one string into another. A common normalized version is:

```text
NLD(a, b) = LD(normalize(a), normalize(b))
            / max(len(normalize(a)), len(normalize(b)))
```

**Verify the exact normalization and empty-string behavior in `similarity_utils.py`** before describing those internal details as guaranteed by the current repository. The detector itself uses `normalize_line()` on File B content before concatenation, then compares via `normalized_levenshtein()`. Lower NLD means more similar strings under the metric.

## Worked example

```text
File A (old):                  File B (new):
Line 1: Hello world           Line 1: Hello
                              Line 2: world
```

Assume `resolved = {1: 1}` and both File B lines have `matching_line = -1`.

- **Initial:** old `"Hello world"` versus new `"Hello"` yields character edit distance 6; under length-based NLD, `6/11 ≈ 0.5455`.
- **Try extension:** `"Hello" + " " + "world"` becomes `"Hello world"`, yielding NLD `0.0`.
- **Accept:** `0.0 < 0.5455`, so line 2 is appended. No line 3 exists; the search ends.

Result:

```python
{1: [1, 2]}
```

This is **one-to-many mapping**: one old line corresponds to two new lines.

## Complete example

```python
from detect_line_split import detect_line_splits

candidates_FileA = {
    1: {
        "content": "Hello world",
        "context": "",
        "candidate_list": {
            1: {"content": "Hello", "context": "", "hamming_distance": 0.3},
        },
    }
}

resolved = {1: 1}

FileB = {
    1: {"content": "Hello", "matching_line": -1, "context": ""},
    2: {"content": "world", "matching_line": -1, "context": ""},
}

revised = detect_line_splits(candidates_FileA, resolved, FileB)
print(revised)
# {1: [1, 2]}
```

Notice that line 2 **does not have to be in the candidate list**. The detector reads it directly from complete `FileB`.

## Output

```python
revised = {
    old_line_number: [new_line_number_1, new_line_number_2, ...]
}
```

- `{1: [1]}`: one-to-one Hungarian mapping preserved.
- `{1: [1, 2]}`: split detected and mapping extended.
- Old lines with **no Hungarian assignment** are not added.
- **Unchanged Step 2 assignments are reserved but not returned** by `detect_line_splits()` unless they also appear as Hungarian assignments (which the overlap validation would reject for corresponding new lines). Their preservation in the complete final output is the responsibility of integration code.
- This function **does not access XML ground truth or compute accuracy**.

In `main.py`, a one-element result becomes a scalar in JSON; multi-element results remain arrays; unmatched old lines with `matching_line == -1` are written as `-1`.

## Interaction with unchanged lines

Consider File B line 2 already matched in the unchanged-line detection step:

```python
FileB = {
    1: {"content": "Hello", "matching_line": -1, "context": ""},
    2: {"content": "world", "matching_line": 8, "context": ""},
}
```

If old line 1 starts at new line 1, the detector **must not** extend into new line 2, because it is reserved for a previously identified unchanged match. The result stays `{1: [1]}`.

This reservation is a **change from the older guide**: the current implementation explicitly checks Step 2 unchanged-line occupancy in addition to Hungarian assignments.

## Validation and failures

`detect_line_splits()` raises errors when:

- A `resolved` value is not a supported line-number type or list/tuple (`TypeError`).
- A `resolved` entry contains anything other than exactly one target line (`ValueError`).
- An assigned new line does not exist in `FileB` (`ValueError`).
- Two old lines share the same Hungarian-assigned new line (`ValueError`).
- A new line is both an unchanged Step 2 match and a Hungarian assignment (`ValueError`).

Invalid line-number conversion, missing fields (such as `content` or `matching_line`), or helper errors can also propagate as Python exceptions.