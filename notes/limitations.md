# Limitations

- **Line merges:** The current implementation does not support mapping multiple lines in File A to a single line in File B.

- **Semantically similar lines with significant textual differences:** Lines that retain the same underlying logic but have substantially different textual content may not be correctly matched (e.g., `ATSResolving`, line 118). 
    - Switch case vs if else statement

- **Moved lines in the resolved mapping (temporary):** Some moved lines may be excluded from the resolved mapping dictionary.

- **Newly added lines in File B (temporary):** Newly added lines are detected separately but are not incorporated into the main mapping dictionary.

- **Fixed similarity thresholds:** The implementation uses fixed thresholds rather than dynamically adjusting them based on content length, context availability, or empty content.

- **Discrepancies in moved-line classification:** Some lines identified as moved by the implementation are classified as deletions and additions in the ground-truth XML. For example, in `BuildPathsProperty`, the implementation identifies a move from line 64 to line 53, whereas the XML treats this as a deletion and an addition.