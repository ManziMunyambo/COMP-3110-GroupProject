package preprocessor;
/*
 * Java Preprocessor - Revised Implementation
 *
 * Changes from the original implementation:
 *
 * 1. Preserved original line numbers by appending a newline
 *    instead of a space after each processed line.
 *
 * 2. Preserved blank lines to prevent shifts in line numbering
 *    during comparison and ground-truth evaluation.
 *
 * 3. Preserved comments in their original positions instead of
 *    splitting them into separate lines.
 *
 * 4. Removed mandatory compilation validation because benchmark
 *    files may contain dependencies from larger Java projects
 *    and cannot necessarily compile independently.
 *
 * 5. Removed the compiler subprocess and timeout handling,
 *    which previously caused preprocessing failures.
 *
 * 6. Retained leading and trailing whitespace removal while
 *    preserving internal whitespace and source-code content.
 *
 * These changes ensure that preprocessing does not alter the
 * original line numbering required by the line-mapping pipeline.
 *
 * Additional textual normalization is handled during the
 * similarity calculation stages.
 */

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