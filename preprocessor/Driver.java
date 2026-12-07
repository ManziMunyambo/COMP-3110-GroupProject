package preprocessor;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.Files;
import java.io.IOException;

public class Driver {

    public static void main(String[] args) throws IOException {

        // Validate command-line arguments
        if (args.length != 2) {
            System.err.println(
                "Usage: java Driver <input_dir> <file_name>"
            );
            System.exit(1);
        }

        // Retrieve input directory and filename
        String inputDir = args[0];
        String fileName = args[1];

        Path sampleFile = Paths.get(inputDir, fileName);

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
    }
}