# Limitations

- **Line merges:** The current implementation does not support mapping multiple lines in File A to a single line in File B. For example, in DoubleCache, old lines 107–112 are consolidated into new line 102, while old lines 113–118 are consolidated into new line 103. The implementation incorrectly classifies all 12 lines as deleted, resulting in an accuracy of 0%.

- **Semantically similar lines with significant textual differences:** Lines that retain the same underlying logic but have substantially different textual content may not be correctly matched (e.g., `ATSResolving`, line 118). 
    - Switch case vs if else statement
    - Another example is in TabFolder, several lines have incorrectly mapped regions from the fact that createItem() and detroyItem() methods contain similar code

- **Moved lines in the resolved mapping (temporary):** Some moved lines may be excluded from the resolved mapping dictionary.

- **Newly added lines in File B (temporary):** Newly added lines are detected separately but are not incorporated into the main mapping dictionary.

- **Fixed similarity thresholds:** The implementation uses fixed thresholds rather than dynamically adjusting them based on content length, context availability, or empty content.

- **Discrepancies in moved-line classification:** Some lines identified as moved by the implementation are classified as deletions and additions in the ground-truth XML. For example, in `BuildPathsProperty`, the implementation identifies a move from line 64 to line 53, whereas the XML treats this as a deletion and an addition.

- **Issues when lines are being deleted***: Deleted lines may be incorrectly classified as modified or moved when similar statements remain elsewhere in the new file. For example, in TabFolder, lines 242 and 250 are expected to be deleted but are incorrectly mapped to lines 240 and 246, respectively.

- **Short and non-distinctive lines**: Lines containing limited textual information, such as individual method arguments, constants, or punctuation, may be difficult to match accurately. Their limited content can reduce the effectiveness of similarity-based matching, particularly when they are incorporated into longer statements in the new file version.

