from pathlib import Path 
from preprocessor.Preprocessor import preprocess

PROJECT_DIR = Path(__file__).resolve().parent 
REPO_ROOT = PROJECT_DIR.parent

def main(input_dir, file_name, validate_syntax=True):
    #Determine how to build the file path
    input_path = Path(input_dir)
    if input_path.is_absolute():
        sample_file = input_path / file_name
    elif (REPO_ROOT / input_path / file_name).is_file():
        sample_file = REPO_ROOT / input_path / file_name
    else:
        sample_file = PROJECT_DIR / input_path / file_name

    #Store the file in _preprocessed.txt
    stem = Path(file_name).stem
    output_dir = REPO_ROOT / "preprocessed_files"
    output_file = output_dir / f"{stem}_preprocessed.txt"

    preprocessed_file = preprocess(sample_file, output_file, validate_syntax=validate_syntax)

    if preprocessed_file is not None:
        print(f"Preprocessed file written to {preprocessed_file}")
    else:
        raise RuntimeError(f"Preprocessing failed for {file_name}")