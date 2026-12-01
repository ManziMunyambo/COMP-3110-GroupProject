import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

public class JavaPreprocessor {

    public static String preprocessAndRun(Path sourcePath) {
        try {
            // Read all the lines from the source file
            System.out.println("\nReading file lines...");
            List<String> lines = Files.readAllLines(sourcePath);
            StringBuilder processedCode = new StringBuilder();

            for (String line : lines) {

                // Preserve comments in their original positions
                // Do not split comments into separate lines

                // Remove excess indentation and trailing whitespace
                String cleanedLine = line.trim();

                // Preserve original line numbers, including blank lines
                processedCode.append(cleanedLine).append("\n");
            }

            // Do not trim the final code because this could
            // remove original blank lines
            String finalCode = processedCode.toString();

            System.out.println("Preprocessing complete!");

            // Compilation validation is removed because benchmark
            // files may depend on external Java classes.
            // Successful compilation is not required for line mapping.

            return finalCode;

        } catch (IOException e) {
            System.out.println(
                "\nError reading file: " + e.getMessage()
            );
            return null;
        }
    }

    public static void main(String[] args) {
        System.out.println(
            "\n\nThis java file is meant for Driver.java. Run that instead!\n\n"
        );
    }
}