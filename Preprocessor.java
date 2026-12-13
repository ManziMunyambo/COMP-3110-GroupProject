import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import javax.tools.JavaCompiler;
import javax.tools.ToolProvider;

public class Preprocessor{
    public static final Path PROJECT_DIR = Path.of("").toAbsolutePath().normalize();
    public static final Path DEFAULT_OUTPUT_DIR = PROJECT_DIR.resolve("preprocessed_files");

    public static Path preprocess(Path source_path){
        return preprocess(source_path, null);
    }

    public static Path preprocess(Path source_path, Path output_path){
        try{
            Path source = source_path.toAbsolutePath().normalize();
            System.out.println("Reading Java files from " + source.getFileName() + "...\n");

            //read all lines from the source file
            List<String> lines = Files.readAllLines(source, StandardCharsets.UTF_8);
            List<String> processedLines = new ArrayList<>();  

            for(String line : lines){
                //handling comments
                String comment = "";
                int commentIndex = line.indexOf("//");
                if(commentIndex != -1){
                    comment = line.substring(commentIndex);
                    line = line.substring(0, commentIndex);
                }

                //trim excess whitespaces, rebuild lines
                String code = line.trim().replaceAll("\\s+", " ");

                if(!code.isEmpty() && !comment.isEmpty()){
                    processedLines.add(code + " " + comment);
                } else if(!code.isEmpty()){
                    processedLines.add(code);
                } else if(!comment.isEmpty()){
                    processedLines.add(comment);
                } else{
                    processedLines.add(""); //preserve blank lines
                }
            }

            String finalCode = String.join(System.lineSeparator(), processedLines);
            System.out.println("Preprocessing complete! Starting syntax check...\n");

            if(testJavaCode(finalCode)){
                System.out.println("Syntax check passed! Preprocessed code can successfully compile :)\n");

                Path destination;
                if(output_path == null){
                    destination = DEFAULT_OUTPUT_DIR.resolve(source.getFileName());
                } else{
                    Path resolvedOutput = output_path.toAbsolutePath().normalize();
                    if(Files.isDirectory(resolvedOutput)){
                        destination = resolvedOutput.resolve(source.getFileName());
                    } else{
                        destination = resolvedOutput;
                    }
                }

                if(destination.getParent() != null){
                    Files.createDirectories(destination.getParent());
                }

                Files.writeString(destination, finalCode, StandardCharsets.UTF_8);
                System.out.println("Preprocessed file successfully saved to " + destination + "\n");
                return destination;
            }

            return null;
        } catch (IOException e){
            System.out.println("Error reading file: " + e.getMessage());
            return null;
        }
    }

    //helper method, checks if finalCode follows Java syntax
    public static boolean testJavaCode(String processedCode){
        //will use a JavaCompiler object to do this. Convenient!
        JavaCompiler compiler = ToolProvider.getSystemJavaCompiler();

        if(compiler == null){
            System.out.println("No system Java compiler available. Skipping syntax check...\n");
            return !processedCode.isBlank();
        }

        Path tempDir = null;
        Path tempFile = null;
        try{
            //make a temporary directory and file to do a compilation check
            tempDir = Files.createTempDirectory("java_preprocessor_check_");
            tempFile = tempDir.resolve("PreprocessedCheck.java");

            //get rid of the 'public' before 'class' ffor the temporary syntax check
            String codeForCheck = processedCode.replaceFirst("\\bpublic\\s+(class\\b)", "$1");
            Files.writeString(tempFile, codeForCheck, StandardCharsets.UTF_8);

            int result = compiler.run(null, null, null, tempFile.toString());
            if(result == 0){
                return true;
            } else{
                System.out.println("Syntax check failed! Preprocessed code cannot compile :(\n");
                return false;
            }
        } catch (IOException e){
            System.out.println("Syntax check error: " + e.getMessage());
            return false;
        } finally{
            if(tempDir != null){
                try{
                    tempFile = tempDir.resolve("PreprocessedCheck.java");
                    Files.deleteIfExists(tempFile);
                    Files.deleteIfExists(tempDir);
                } catch (IOException e){
                    System.out.println("Error deleting temporary files: " + e.getMessage());
                }
            }
        }
    }


    public static void main(String[] args){
        System.out.println("\n\nThis java file is meant for Driver.java. Run that instead!\n\n");
    }
}