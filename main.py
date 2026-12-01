from PythonDriver import main as preprocess_python_data
from comparison import final_step as detect_unchanged_lines
from candidate_list_generation import generate_candidate_list
from conflict_resolution import resolve_conflicts
from detect_line_split import detect_line_splits
import json
from pathlib import Path
import subprocess #for processing java files
from evaluate import evaluate_tool

# compile java processor and driver
subprocess.run(
    ["javac", "Driver.java", "JavaPreprocessor.java"],
    check=True
)

# Step 1: Preprocess data
# change test_files to any directory we want
files_dir = Path("test_files")

# Iterate through source files
for item in files_dir.iterdir():
    if item.is_file():

        if item.suffix == ".java":
            subprocess.run(
                ["java", "Driver", str(files_dir), item.name],
                check=True
            )

        elif item.suffix == ".py":
            preprocess_python_data(files_dir, item.name)

# Step 2: Detect unchanged lines
preprocessed_dir = Path("preprocessed_files")

for old_file in preprocessed_dir.glob("*_1_preprocessed.txt"):
    # Identify the base filename
    base_name = old_file.name.removesuffix("_1_preprocessed.txt")
    # Find the corresponding new version
    new_file = preprocessed_dir / f"{base_name}_2_preprocessed.txt"
    # Ensure the corresponding new version exists
    if not new_file.is_file():
        print(f"Missing corresponding file: {new_file}")
        continue
    # Generate a unique JSON output filename
    output_path = f"diff_output/{base_name}_mapping_output.json"
    # Detect unchanged lines
    detect_unchanged_lines(old_file, new_file, output_path)

# Step 3: Generate candidate matches
mapping_dir = Path("diff_output")

# Create final resolution output directory
resolution_dir = Path("resolution_results")
resolution_dir.mkdir(parents=True, exist_ok=True)

for mapping_file in mapping_dir.glob("*_mapping_output.json"):
    # Retrieve base filename
    base_name = mapping_file.name.removesuffix("_mapping_output.json")

    # Read JSON
    with open(mapping_file, "r", encoding="utf-8") as file:
        file_overview = json.load(file)

    file_A = file_overview["file_A"]
    file_B = file_overview["file_B"]

    # Step 3: Generate candidate matches
    candidates_FileA = generate_candidate_list(
        file_A,
        file_B,
        num_candidates=5,
        threshold=0.2
    )

    # Step 4: Resolve conflicts using Hungarian
    resolved = resolve_conflicts(
        candidates_FileA,
        threshold=0.4
    )

    # Step 4.5: Retrieve unchanged line mappings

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

    if base_name == "ArrayReference":
        print("Original line:")
        print(file_A.get("167"))

        print("Expected corresponding line:")
        print(file_B.get("165"))

        print("Generated candidates:")
        print(candidates_FileA.get(167, candidates_FileA.get("167")))

        print("Resolved mapping:")
        print(resolved.get(167))

        print("Revised mapping:")
        print(revised.get(167))

    # Step 6: Construct final mapping
    final_mapping = {}

    for old_line, line_data in file_A.items():

        new_lines = revised.get(int(old_line), [])

        if len(new_lines) == 1:
            final_mapping[str(old_line)] = new_lines[0]

        elif len(new_lines) > 1:
            final_mapping[str(old_line)] = new_lines

        else:
            # Unchanged mapping or -1 if unmatched
            final_mapping[str(old_line)] = line_data["matching_line"]

    # Step 7: Export final mapping to JSON
    output_path = resolution_dir / f"{base_name}_revised.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(final_mapping, f, indent=4)

    print(f"Final mappings saved to {output_path}")

    # Step 8: Evaluate final mappings
    xml_path = files_dir / f"{base_name}.xml"

    if xml_path.is_file():
        evaluate_tool(xml_path, output_path)
    else:
        print(f"Ground truth XML not found: {xml_path}")



# print("Candidates:", candidates_FileA)
# print("Resolved:", resolved)
# print("Revised:", revised)