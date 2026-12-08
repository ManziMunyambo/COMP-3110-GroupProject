# Conflict Resolution (`conflict_resolution.py`)

## Purpose

`conflict_resolution.py` implements **Step 4: Conflict Resolution** of the COMP 3110 line-mapping pipeline.

Candidate generation may propose the **same File B line** for several File A lines. This creates a conflict if the final first-pass mapping is required to be one-to-one. This module assigns eligible new lines to old lines using **maximum-weight bipartite matching** via the Hungarian algorithm (`scipy.optimize.linear_sum_assignment`). An old line may remain unmatched.

## Public interface

```python
from conflict_resolution import resolve_conflicts

resolved = resolve_conflicts(candidates_FileA, threshold=0.4)
```

The function returns a dictionary of **selected, unique one-to-one assignments**:

```python
{old_line_number: new_line_number}
```

Old lines assigned to a dummy (unmatched) column, or to a real candidate scoring at or below the threshold, are omitted.

## Input

`candidates_FileA` comes from Step 3 (`generate_candidate_list`). It is expected to contain:

```python
candidates_FileA = {
    1: {
        "content": "Hello world",
        "context": "function greeting",
        "candidate_list": {
            10: {
                "content": "Hello world",
                "context": "function greeting",
                "hamming_distance": 0.1
            },
            11: {
                "content": "Hello there",
                "context": "function farewell",
                "hamming_distance": 0.3
            }
        }
    }
}
```

- Outer key: File A (old) line number.
- `content`: textual content of the old line.
- `context`: surrounding context of the old line (represented as a string).
- `candidate_list`: eligible File B (new) lines and their text/context.
- `hamming_distance`: upstream candidate-ranking information; **not directly used** to resolve conflicts here.
- `threshold`: minimum similarity needed to retain a real match. The code accepts **only `score > threshold`**.

For this stage the needed data are the candidate content/context fields; the module does not read the entire File B dictionary.

## Similarity scoring

The function imports `textual_similarity()` from `similarity_utils.py` and scores every **existing** old/new candidate pair. The exact definition of `textual_similarity()` is delegated to that helper and should be documented there rather than assumed to be a particular edit-distance formula.

Constants in the current implementation:

```python
CONTENT_WEIGHT = 0.6
CONTEXT_WEIGHT = 0.4
```

**When both context strings are nonempty after `.strip()`:**

```text
score = 0.6 * textual_similarity(old_content, new_content)
      + 0.4 * textual_similarity(old_context, new_context)
```

**When either context string is empty or only whitespace:**

```text
score = textual_similarity(old_content, new_content)
```

Thus the implementation does **not** penalize a candidate for missing context: content receives 100% of the weight whenever either side lacks context. This rule also covers the case where both contexts are empty.

The weighting is a design choice represented in the code, not a measured guarantee of optimal performance.

## Assignment matrix and the Hungarian algorithm

Let:

- `m` = number of old lines present in `candidates_FileA`.
- `n` = number of **distinct** File B candidate line numbers across all old lines.

The module constructs an `m × (n + m)` similarity matrix:

- The first `n` columns correspond to actual File B lines.
- The last `m` columns are **dummy/unmatched columns**.
- A real candidate cell holds its content/context similarity score.
- A missing old/new candidate pair is initialized to `-inf` to prohibit that match.
- Every dummy cell is assigned the `threshold` score.

It then runs:

```python
row_indices, col_indices = linear_sum_assignment(
    similarity_matrix,
    maximize=True
)
```

The solver chooses assignments that **maximize total similarity across all old lines**, with no column reused. Because there are `m` dummy columns, it is always possible to leave all `m` old lines unmatched even when real candidates are unavailable.

This is a **global assignment**: choosing each old line's best candidate independently can assign the same File B line twice or can produce a worse total score. Hungarian assignment considers competing options jointly.

After optimization, the code skips dummy assignments and keeps real assignments only if their score is **strictly greater than** the threshold.

## Worked example

Suppose two old lines compete for one new line. The candidate similarities have already been calculated as follows:

| Old line | File B line 10 | File B line 11 | Dummy (unmatched) |
|---|---:|---:|---:|
| Old line 1 | 0.90 | 0.70 | 0.40 |
| Old line 2 | 0.85 | 0.30 | 0.40 |

Here `threshold = 0.4`. These are **illustrative scores**, not outputs computed from the text example above.

Compare two possible assignments:

- Old 1 → new 10 and old 2 → dummy: total `0.90 + 0.40 = 1.30`.
- Old 1 → new 11 and old 2 → new 10: total `0.70 + 0.85 = 1.55`.

The second combination scores higher overall, so the global solution is:

```python
resolved = {1: 11, 2: 10}
```

Although new line 10 is individually old line 1's highest-scoring candidate, assigning it to old line 2 gives a better overall outcome.

If an old line's available real candidates have scores `<= 0.4`, an unmatched dummy assignment is at least as good; the function does not return a mapping for that line.

## Algorithm summary

1. Iterate over old lines and their candidate lists.
2. Calculate textual content similarity for every candidate pair.
3. Calculate context similarity **only when both contexts are available**; combine with content using 60% / 40% weights.
4. Collect the unique File B candidate line numbers.
5. Create the similarity matrix, using `-inf` for missing candidate pairs and dummy columns with the threshold score.
6. Run Hungarian maximum-weight assignment.
7. Omit dummy and below-or-equal-threshold assignments.
8. Return a dictionary of resolved one-to-one matches for Step 5.

## Integration with other files

In `main.py`:

```python
resolved = resolve_conflicts(
    candidates_FileA,
    threshold=CONFLICT_THRESHOLD
)

resolved = {int(k): int(v) for k, v in resolved.items()}

revised = detect_line_splits(candidates_FileA, resolved, file_B)
```

`detect_line_splits()` uses these mappings as initial anchors and may extend them to **consecutive, unoccupied new lines**. The Hungarian step itself does **not** identify line splits.

## Dependencies

```python
from similarity_utils import textual_similarity
from scipy.optimize import linear_sum_assignment
import numpy as np
```

Install compatible versions of NumPy and SciPy in the project's environment; the call requires a SciPy version supporting `maximize=True`.
