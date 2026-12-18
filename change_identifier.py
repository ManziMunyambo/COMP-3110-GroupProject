
import os #interactin with my MacOs to create folders, join paths etc
from pydriller import Repository
#print("PyDriller is working!")
from main import generate_mappings


REPO_PATH = "https://github.com/ManziMunyambo/COMP-3110-GroupProject.git" #our git repository to examine
OUTPUT_DIR = "extracted_files"

def find_fix_commits(repo_path): #finding the commits that contain the word fix
    for commit in Repository(repo_path).traverse_commits(): #method in PyDrilller that goes through the commit history and gives us the commit
        if "fix" in commit.msg.lower():
            yield commit


def extract_java_files(commit): #looking at yeilded commits that are java files
    for modified_file in commit.modified_files: #taking files modified by the commit
        if not modified_file.filename.endswith(".java"):
            continue

        source_before = modified_file.source_code_before
        source_after = modified_file.source_code

        if source_before is None or source_after is None:
            continue #skip file with no old or new file

        yield modified_file.filename, source_before, source_after


def save_java_versions(commit, filename, source_before, source_after):
    commit_folder = os.path.join(
        OUTPUT_DIR, commit.hash[:8] #keeping multiple commits extracted files separate
    )

    os.makedirs(commit_folder, exist_ok=True) #creating the commit folder for every commits if it doesnt exist already

    original_name = os.path.basename(filename) #taking only the filename
    base_name = original_name[:-5] #taking .java to avoid the same extension twice

    old_path = os.path.join(
        commit_folder, f"{base_name}_1.java"
    )

    new_path = os.path.join(
        commit_folder, f"{base_name}_2.java"
    )

    with open(old_path, "w", encoding="utf-8") as file:
        file.write(source_before)

    with open(new_path, "w", encoding="utf-8") as file:
        file.write(source_after)

    return old_path, new_path


def process_repository():
    for commit in find_fix_commits(REPO_PATH):
        for filename, old_code, new_code in extract_java_files(commit):

            old_path, new_path = save_java_versions(
                commit,
                filename,
                old_code,
                new_code
            )

            generate_mappings(old_path, new_path)


if __name__ == "__main__":
    process_repository()
