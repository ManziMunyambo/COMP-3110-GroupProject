from preprocessor.PreprocessorDriver import main as preprocess_python_data
from comparison import final_step as detect_unchanged_lines
from candidate_list_generation import generate_candidate_list
from conflict_resolution import resolve_conflicts
from detect_line_split import detect_line_splits
import json
from pathlib import Path
import subprocess #for processing java files
from evaluate import evaluate_tool
import argparse
from tempfile import TemporaryDirectory


# Constants for candidate list generation
NUM_CANDIDATES = 5
CANDIDATE_THRESHOLD = 0.4
CONFLICT_THRESHOLD = 0.4


def line_mapping_display(final_mapping, added_lines):
    print("\nLine Mapping Results")
    print("-" * 40)
    print(f"{'Old file line':<20}{'New file line'}")
    print("-" * 40)
    # Display all mappings, including unchanged lines
    for old_line in sorted(final_mapping, key=int):
        new_lines = final_mapping[old_line]
        print(f"{old_line:<20}{new_lines}")
    print("-" * 40)
    # Display newly added lines separately
    print(f"Added lines in new file: {added_lines}")


def generate_mappings(old_file_path, new_file_path, validate_syntax=True):
    """Track and display line mappings between two source file versions."""
    old_source = Path(old_file_path)
    new_source = Path(new_file_path)
    source_files = [old_source, new_source]

    # Ensure both specified files exist
    for item in source_files:
        if not item.is_file():
            raise FileNotFoundError(f"File not found: {item}")
        if item.suffix not in (".java", ".py"):
            raise ValueError(f"Unsupported file type: {item.suffix}")

    # Ensure both files use the same programming language
    if old_source.suffix != new_source.suffix:
        raise ValueError("Both files must have the same file extension.")

    # Compile java processor and driver if Java files are present
    if old_source.suffix == ".java":
        subprocess.run(
            ["javac", "preprocessor/Driver.java", "preprocessor/JavaPreprocessor.java"],
            check=True
        )

    # Step 1: Preprocess data
    # Define and create output directories
    preprocessed_dir = Path("preprocessed_files")
    preprocessed_dir.mkdir(parents=True, exist_ok=True)
    mapping_dir = Path("diff_output")
    mapping_dir.mkdir(parents=True, exist_ok=True)
    resolution_dir = Path("resolution_results")
    resolution_dir.mkdir(parents=True, exist_ok=True)

    # Preserve the original output names for dataset file pairs
    if (old_source.stem.endswith("_1") and
            new_source.stem == old_source.stem.removesuffix("_1") + "_2"):
        base_name = old_source.stem.removesuffix("_1")
    else:
        base_name = f"{old_source.stem}_to_{new_source.stem}"

    print("-" * 100)
    print(f"Processing file pair: {base_name}")
    print(f"Old file: {old_source}")
    print(f"New file: {new_source}")

    # Use unique temporary paths to avoid collisions between source filenames
    with TemporaryDirectory(dir=preprocessed_dir) as temp_dir:
        selected_files = []

        # Iterate through source files
        for index, item in enumerate(source_files):
            # Identify the expected preprocessed output
            processed_file = preprocessed_dir / f"{item.stem}_preprocessed.txt"

            # Remove stale output from previous runs
            if processed_file.is_file():
                processed_file.unlink()

            if item.suffix == ".java":
                subprocess.run(
                    ["java", "preprocessor/Driver", str(item.parent), item.name],
                    check=True
                )
            elif item.suffix == ".py":
                preprocess_python_data(item.parent, item.name, validate_syntax=validate_syntax)

            # Record the preprocessed file generated during this run
            if not processed_file.is_file():
                raise FileNotFoundError(
                    f"Expected preprocessed file not found: {processed_file}"
                )

            # Move each output before preprocessing the next file
            selected_file = Path(temp_dir) / f"selected_file_{index + 1}_preprocessed.txt"
            processed_file.replace(selected_file)
            selected_files.append(selected_file)

        # Step 2: Detect unchanged lines
        old_file, new_file = selected_files

        # Generate a JSON output filename
        mapping_file = mapping_dir / f"{base_name}_mapping_output.json"

        # Detect unchanged lines
        detect_unchanged_lines(old_file, new_file, mapping_file)

    # Read JSON
    with open(mapping_file, "r", encoding="utf-8") as file:
        file_overview = json.load(file)

    file_A = file_overview["file_A"]
    file_B = file_overview["file_B"]
    # Step 3: Generate candidate matches
    candidates_FileA = generate_candidate_list(
        file_A,
        file_B,
        num_candidates=NUM_CANDIDATES,
        threshold=CANDIDATE_THRESHOLD
    )

    # Step 4: Resolve conflicts using Hungarian
    resolved = resolve_conflicts(
        candidates_FileA,
        threshold=CONFLICT_THRESHOLD
    )

    # Normalize resolved mappings to integers
    resolved = {
        int(k): int(v)
        for k, v in resolved.items()
    }

    # Step 5: Detect line splits
    revised = detect_line_splits(
        candidates_FileA,
        resolved,
        file_B
    )

    # Step 6: Construct final mapping
    final_mapping = {}

    # Track all File B lines matched to File A
    matched_lines_B = set()

    for old_line, line_data in file_A.items():

        new_lines = revised.get(int(old_line), [])

        # Single line match
        if len(new_lines) == 1:
            final_mapping[str(old_line)] = int(new_lines[0])
            matched_lines_B.add(int(new_lines[0]))

        # Line split
        elif len(new_lines) > 1:
            final_mapping[str(old_line)] = [
                int(line) for line in new_lines
            ]
            matched_lines_B.update(
                int(line) for line in new_lines
            )

        # Deleted line
        elif int(line_data["matching_line"]) == -1:
            final_mapping[str(old_line)] = -1

        # Unchanged line
        else:
            matching_line = int(line_data["matching_line"])
            final_mapping[str(old_line)] = matching_line
            matched_lines_B.add(matching_line)

    # Step 6.1: Detect additions in File B
    added_lines = []

    # Iterate through File B to identify newly added lines
    for new_line in file_B:

        # A line is considered added if no File A line maps to it
        if int(new_line) not in matched_lines_B:
            added_lines.append(int(new_line))

    # Sort added lines by line number
    added_lines.sort()
    # Step 6.2: Display final mappings on the screen
    line_mapping_display(final_mapping, added_lines)
    # Step 8: Filter final mapping before exporting
    filtered_mapping = {}
    for old_line, new_lines in final_mapping.items():
        # Only include lines that were not matched during
        # the initial detection of unchanged lines
        if int(file_A[old_line]["matching_line"]) == -1:
            filtered_mapping[old_line] = new_lines
    # Step 9: Export final mapping to JSON
    output_path = resolution_dir / f"{base_name}_revised.json"
    # Store filtered mappings and newly added lines separately
    output_data = {
        "mappings": filtered_mapping,
        "added_lines": added_lines
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=4)
    print(f"Final mappings saved to {output_path}")
    return final_mapping


def main():
    # Step 0: Parse command-line arguments
    parser = argparse.ArgumentParser(
        description="Track lines across different versions of files."
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--bug", action="store_true", help="Process files in the bug_files folder.")
    group.add_argument("--custom", action="store_true", help="Process files in the dataset folder.")
    group.add_argument("--benchmark", action="store_true", help="Process files in the benchmark folder.")
    group.add_argument("--file_paths", nargs=2, type=Path,
                       metavar=("OLD_FILE", "NEW_FILE"), help="Compare two individual files.")
    args = parser.parse_args()

    # Handle explicitly selected file paths
    if args.file_paths:
        generate_mappings(*args.file_paths)
        print("Evaluation skipped: no ground truth XML provided.")
    else:
        # Select the directory based on the command-line argument
        if args.bug:
            files_dir = Path("data/bug_files")
        elif args.custom:
            files_dir = Path("data/dataset")
        else:
            files_dir = Path("data/benchmark")

        # Iterate through source files
        for old_file in sorted(files_dir.iterdir()):
            if not old_file.is_file() or old_file.suffix not in (".java", ".py"):
                continue

            # Only process old versions of files
            if not old_file.stem.endswith("_1"):
                continue

            # Identify the base filename
            base_name = old_file.stem.removesuffix("_1")

            # Find the corresponding new version
            new_file = files_dir / f"{base_name}_2{old_file.suffix}"

            # Ensure the corresponding new version exists
            if not new_file.is_file():
                print(f"Missing corresponding file: {new_file}")
                continue

            print("-" * 100)

            final_mapping = generate_mappings(old_file, new_file, validate_syntax=not args.bug)

            # Step 7: Evaluate final mappings
            xml_path = files_dir / f"{base_name}.xml"

            # Pass the whole dictionary and not the filtered version
            if xml_path.is_file():
                evaluate_tool(xml_path, final_mapping)
            else:
                print(f"Ground truth XML not found: {xml_path}")

    print("-" * 100)
    print("Pipeline execution complete!")


if __name__ == "__main__":
    main()