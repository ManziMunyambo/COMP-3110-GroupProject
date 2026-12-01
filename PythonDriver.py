from pathlib import Path 
from PythonPreprocessor import preprocess

PROJECT_DIR = Path(__file__).resolve().parent 

def main(input_dir, file_name):
    sample_file = PROJECT_DIR / input_dir / file_name 

    output_dir = PROJECT_DIR / "preprocessed_files"
    # file name + _preprocessed
    output_file = output_dir / f"{Path(file_name).stem}_preprocessed.txt"

    preprocessed_file = preprocess(sample_file, output_file)

    if preprocessed_file is not None:
        print(f"Preprocessed file written to {preprocessed_file}")
    else:
        print("Preprocessing failed due to syntax errors")

if __name__ == "__main__":
    main()