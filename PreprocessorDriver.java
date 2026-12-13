import java.nio.file.Path;

public class PreprocessorDriver {
    public static final Path PROJECT_DIR = Path.of(".").toAbsolutePath().normalize();

    public static void main(String[] args){
        Path source_file = PROJECT_DIR.resolve("preprocessed_files").resolve("HelloWorld.java"); //<- enter your desired file here!
        Path output_dir = PROJECT_DIR.resolve("preprocessed_files");
        Path output_file = output_dir.resolve(source_file.getFileName().toString().replace(".java", "") + "_preprocessed.txt"); //dynamic file name

        Path preprocessedFile = Preprocessor.preprocess(source_file, output_file);

        if(preprocessedFile != null){
            System.out.println("Preprocessed file written to " + preprocessedFile + "\n");
        } else{
            System.out.println("Preprocessing failed due to syntax errors\n");
        }
    }
}
