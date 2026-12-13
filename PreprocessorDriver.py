from pathlib import Path 
from Preprocessor import preprocess

PROJECT_DIR = Path(__file__).resolve().parent 

def main():
    source_file = PROJECT_DIR / "preprocessed_files" /"testing.py" #<- enter your desired file here!

    output_dir = PROJECT_DIR / "preprocessed_files"
    output_file = output_dir / f"{source_file.stem}_preprocessed.txt"

    preprocessed_file = preprocess(source_file, output_file)

    if preprocessed_file is not None:
        print(f"Preprocessed file written to {preprocessed_file}")
    else:
        print("Preprocessing failed due to syntax errors")

if __name__ == "__main__":
    main()