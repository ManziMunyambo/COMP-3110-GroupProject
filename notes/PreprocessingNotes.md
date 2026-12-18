# Preprocessing Notes

## Purpose

Preprocessing the input files is a vital first step in the detecting line changes algorithm. Before they can be analyzed, the files must be formatted in a consistent manner with streamlined content.

The input for preprocessing is a given .java or .py file. It is assumed that the code inside of these files is written in proper syntax, and its content is arbitrary. 

The output is a .txt file titled "OriginalFileName_preprocessed.txt," which contains the code from the given file in the preprocessed format. The line positions from the original file are unchanged. This file is saved in the preprocessed_files directory to be analyzed later.

## Algorithm

Here are the steps the program takes to preprocess files.

**1. Read all of the lines from the given input file**

For Python, the source path of the file is wrapped into a Path object so it can utilize functions such as read_text() and splitlines(). read_text() returns all of the lines in the source file, and splitlines() drops the line-ending characters to make the per-line preprocessing easier.

```
source = Path(source_path)

print(f"Reading Python files from {source.name}...")

lines = source.read_text(
    encoding="utf-8-sig"
).splitlines()
```

Java does something similar, but it uses the readAllLines() method from the Files library, and StringBuilder to create the content of the preprocessed file

```
// Read all the lines from the source file
System.out.println("\nReading file lines...");
List<String> lines = Files.readAllLines(sourcePath);
StringBuilder processedCode = new StringBuilder();
```

**2. Trim Excess Spaces**

Python is indent-sensitive. Statements that end with a ":" such as functions. if statements, and loops require their code body to be indented for proper compilation. Therefore, the internal whitespaces and original indentation are unmodified. the method rstrip() (short for right strip) is used to trim any excess whitespaces after the code line. this line is added to an array afterwards

```
for line in lines:
    cleaned_line = line.rstrip()
    processedCode.append(cleaned_line)
```

Java is not indent-sensitive, so indents and trailing whitespaces can be trimmed. 

```
for(String line : lines){
    String cleanedLine = line.trim();
    processedCode.append(cleanedLine).append("\n");
}
```

**3. Compile for validation (Python Only)**

the file is rebuilt by combining all of the elements in processedCode[] into a large string titled "finalCode." For Python, finalCode is compiled to ensure the Python syntax is obeyed. This is done with the built-in compile() function

```
def testPythonCode(processedCode: str) -> bool:
    compile(processedCode, '<preprocessed_string>', 'exec')
    return True
```

*Java is not compiled because Java files may depend on external class files that are not preprocessed.*

**4. Export to .txt file**

In Python, the preprocessor traverses to a directory titled "preprocessed_files" (or makes that directory if it does not exist), and writes a .txt file contain the finalCode

```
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
```

Java accomplishes the same thing with the Path library.

```
// Create output directory if it does not exist
Path outputDir = Paths.get("preprocessed_files");
Files.createDirectories(outputDir);

// Remove the .java extension
String baseName = fileName.replaceFirst("\\.java$", "");

// Construct output file path
Path outputFile = outputDir.resolve(
    baseName + "_preprocessed.txt"
);

System.out.println("Running preprocessor on " + sampleFile);

// Preprocess Java file
String result = JavaPreprocessor.preprocessAndRun(sampleFile);

if (result != null) {
    // Write preprocessed content to output file
    Files.writeString(outputFile, result);

    System.out.println(
        "Preprocessed file written to " + outputFile
    );
} else {
    System.err.println("Preprocessing failed.");
    System.exit(1);
}
```