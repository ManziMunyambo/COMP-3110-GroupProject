"""
Python Preprocessor - Revised Implementation

Changes from the original implementation:

1. Preserved comments in their original positions instead of
   separating and reconstructing them. This prevents characters
   such as '#' inside string literals from being treated as comments.

2. Removed internal whitespace normalization to prevent
   unintended modifications to string literals and source content.

3. Retained original indentation because indentation carries
   syntactic meaning in Python.

4. Improved line-number preservation by explicitly appending
   a newline after each processed line, including blank lines.

5. Retained trailing whitespace removal to reduce unnecessary
   formatting differences between source files.

6. Retained syntax validation using Python's compile() function,
   which does not require resolving external dependencies.

7. Changed the default output extension from .py to .txt
   for consistency with the Java preprocessor and main driver.

These changes ensure that preprocessing preserves original
line positions required for comparison and ground-truth evaluation.

Additional textual normalization is handled by similarity_utils.py
during conflict resolution and line-split detection.
"""

from pathlib import Path
from typing import Optional, Union

PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = PROJECT_DIR / "preprocessed_files"


def preprocess(
    source_path: Union[str, Path],
    output_path: Optional[Union[str, Path]] = None,
    validate_syntax: bool = True
) -> Optional[Path]:

    try:
        # Read all lines from the source file
        source = Path(source_path)

        print(f"Reading Python files from {source.name}...")

        lines = source.read_text(
            encoding="utf-8-sig"
        ).splitlines()

        processedCode = []

        for line in lines:

            # Handling comments:
            # Preserve comments in their original positions
            # to avoid incorrectly modifying string literals

            # Trim trailing whitespace
            # Preserve internal whitespace and original indentation
            # because indentation is important in Python
            cleaned_line = line.rstrip()

            # Preserve blank lines and original line numbers
            processedCode.append(cleaned_line)

        # Rebuild the file while preserving all line boundaries
        finalCode = "".join(
            line + "\n" for line in processedCode
        )

        print("Preprocessing complete! Starting syntax check...")

        if not validate_syntax or testPythonCode(finalCode):

            if validate_syntax:
                print("Syntax check passed!")
            else:
                print("Syntax check skipped.")

            # Determine the output destination
            if output_path is None:
                destination = (
                    DEFAULT_OUTPUT_DIR /
                    f"{source.stem}_preprocessed.txt"
                )
            else:
                destination = Path(output_path)

            # Create the output directory if it does not exist
            destination.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            # Save the preprocessed file
            destination.write_text(
                finalCode,
                encoding="utf-8"
            )

            print(
                f"Preprocessed file successfully saved to: "
                f"{destination.resolve()}"
            )

            return destination

        else:
            return None

    except Exception as e:
        print(f"Error reading file: {e}")
        return None


def testPythonCode(processedCode: str) -> bool:

    try:
        # compile() checks if the syntax is valid.
        # How convenient!
        compile(
            processedCode,
            '<preprocessed_string>',
            'exec'
        )

        return True

    except SyntaxError as e:

        print(
            "Syntax check failed! "
            "Preprocessed code cannot compile :("
        )

        print(f"Error message: {e}")

        return False