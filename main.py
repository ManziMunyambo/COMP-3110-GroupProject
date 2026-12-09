from preprocessor.PreprocessorDriver import main as preprocess_python_data
from comparison import final_step as detect_unchanged_lines
from candidate_list_generation import generate_candidate_list
from conflict_resolution import resolve_conflicts
from detect_line_split import detect_line_splits
import json
from pathlib import Path
import subprocess #for processing java files
from evaluate import evaluate_tool


# Experimental parameters
NUM_CANDIDATES = 5
CANDIDATE_THRESHOLD = 0.4
CONFLICT_THRESHOLD = 0.4


# compile java processor and driver
subprocess.run(
    ["javac", "preprocessor/Driver.java", "preprocessor/JavaPreprocessor.java"],
    check=True
)


# Step 1: Preprocess data
# change test_files to any directory we want
files_dir = Path("test_files")

# Define and create output directories
preprocessed_dir = Path("preprocessed_files")
preprocessed_dir.mkdir(parents=True, exist_ok=True)

mapping_dir = Path("diff_output")
mapping_dir.mkdir(parents=True, exist_ok=True)

resolution_dir = Path("resolution_results")
resolution_dir.mkdir(parents=True, exist_ok=True)

# Track preprocessed files generated during the current run
processed_files = set()

# Iterate through source files
for item in sorted(files_dir.iterdir()):
    if item.is_file():

        if item.suffix == ".java":
            subprocess.run(
                ["java", "preprocessor/Driver", str(files_dir), item.name],
                check=True
            )

        elif item.suffix == ".py":
            preprocess_python_data(files_dir, item.name)

        else:
            continue

        # Record the preprocessed file generated during this run
        processed_file = (
            preprocessed_dir /
            f"{item.stem}_preprocessed.txt"
        )

        if not processed_file.is_file():
            raise FileNotFoundError(
                f"Expected preprocessed file not found: {processed_file}"
            )

        processed_files.add(processed_file)


# Step 2: Detect unchanged lines

# Track mapping JSON files generated during the current run
mapping_files = []

for old_file in sorted(processed_files):

    # Only process old versions of files
    if not old_file.name.endswith("_1_preprocessed.txt"):
        continue

    # Identify the base filename
    base_name = old_file.name.removesuffix("_1_preprocessed.txt")

    # Find the corresponding new version
    new_file = preprocessed_dir / f"{base_name}_2_preprocessed.txt"

    # Ensure the corresponding new version exists
    # and was generated during the current run
    if new_file not in processed_files or not new_file.is_file():
        print(f"Missing corresponding file: {new_file}")
        continue

    # Generate a unique JSON output filename
    output_path = mapping_dir / f"{base_name}_mapping_output.json"

    # Detect unchanged lines
    detect_unchanged_lines(old_file, new_file, output_path)

    # Record the mapping file generated during this run
    mapping_files.append(output_path)


# Step 3: Generate candidate matches

# Create final resolution output directory
# Directory is already created during Step 1

for mapping_file in mapping_files:

    # Retrieve base filename
    base_name = mapping_file.name.removesuffix("_mapping_output.json")

    print("-" * 100)
    print(f"Processing file pair: {base_name}")

    # Read JSON
    with open(mapping_file, "r", encoding="utf-8") as file:
        file_overview = json.load(file)

    file_A = file_overview["file_A"]
    file_B = file_overview["file_B"]

    print("fileA")
    print(file_A)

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

    # Step 7: Evaluate final mappings
    xml_path = files_dir / f"{base_name}.xml"

    # Pass the whole dictionary and not the filtered version
    if xml_path.is_file():
        evaluate_tool(xml_path, final_mapping)
    else:
        print(f"Ground truth XML not found: {xml_path}")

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


print("-" * 100)
print("Pipeline execution complete!")