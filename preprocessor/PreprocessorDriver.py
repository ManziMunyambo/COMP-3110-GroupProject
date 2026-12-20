from pathlib import Path 
from preprocessor.Preprocessor import preprocess

PROJECT_DIR = Path(__file__).resolve().parent 

def main(input_dir, file_name):
    sample_file = PROJECT_DIR / input_dir / file_name 

    output_dir = PROJECT_DIR / "preprocessed_files"
    output_file = output_dir / "sample_preprocessed.py"

    preprocessed_file = preprocess(sample_file, output_file)

    if preprocessed_file is not None:
        print(f"Preprocessed file written to {preprocessed_file}")
    else:
        raise RuntimeError(f"Preprocessing failed for {file_name}")