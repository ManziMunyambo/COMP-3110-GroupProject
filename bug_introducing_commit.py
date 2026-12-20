from pydriller import Repository
from pydriller import Git
import tempfile
from pathlib import Path
import subprocess
import sys
import json

#find_parent_hash accesses the parent of the commit passed
def find_parent_hash(commit_obj, git_client):
    #If there are no parents, stop traversing commits
    if not commit_obj.parents:
        return None
    #If there is 1 parent, that parent is the one considered for comparison
    if len(commit_obj.parents) == 1:
        return commit_obj.parents[0]
    #Set the default to be the first parent
    chosen = commit_obj.parents[0]
    #Loop through the commit's parents and choose the first one which is found in the main branch
    for parent_hash in commit_obj.parents:
        parent_commit = git_client.get_commit(parent_hash)
        if parent_commit.in_main_branch:
            chosen = parent_hash
            break
    return chosen

#Define URL for the repo that needs to be traversed
url = "https://github.com/ManziMunyambo/COMP-3110-Group-Project-Test-Repo.git"

#Temporarily clone the repo
with tempfile.TemporaryDirectory() as tmp_dir:
    #Define the temporary repo's path
    repo_path = Path(tmp_dir) / "repo"
    #Copy the repo locally
    subprocess.run(["git", "clone", url, str(repo_path)], check=True)
    repo = Repository(str(repo_path))

    #Define the empty list of commits which will be pulled out
    bug_fixing_commits = []

    #Traverse the repo
    for commit in repo.traverse_commits():
        #Only store the commit if its message includes the substring "fix"
        if "fix" in commit.msg:
            bug_fixing_commits.append(commit)


    #Define the path to the directory where the comparison files will be accessed by the change detection algorithm
    output_dir = Path("data/bug_files")
    output_dir.mkdir(parents=True, exist_ok=True)

    #Initialize Git
    git = Git(str(repo_path))

    #For each of the bug-fixing commits, find the commit which originally introduced the bug

    for commit in bug_fixing_commits:
        for file in commit.modified_files:
            #Find the lines which were different in the modifiedFiles and store them
            changed_lines = set()
            parsed_file = file.diff_parsed
            added_line_numbers = [line_num for line_num, _ in parsed_file["added"]]
            deleted_line_numbers = [line_num for line_num, _ in parsed_file["deleted"]]
            changed_lines = set(added_line_numbers) | set(deleted_line_numbers)
            #Create a "found" variable to determine when to stop traversing
            found = False

            #Store the content of the file before the commit was made
            comparing_content = file.source_code_before
            #Store this content in a file to be compared
            file_path = output_dir / "bugfile_1.py"
            if comparing_content is not None:
                file_path.write_text(comparing_content, encoding="utf-8")
            else:
                #If file is empty, skip the file and move to the next one
                print("File to compare against is empty, moving on to the next one")
                continue
            #Find the current commit's latest parent which had that file modified in it
            found_parent = False
            parent_hash = find_parent_hash(commit, git)
            initial_parent_commit = None
            candidate = git.get_commit(parent_hash)
            while not found_parent:
                if any(
                    file.new_path in (modified.new_path, modified.old_path)
                    for modified in candidate.modified_files
                    ):      
                    initial_parent_commit = candidate          
                    found_parent = True
                else:
                    parent_hash = find_parent_hash(candidate, git)
                    candidate = git.get_commit(parent_hash)
            if initial_parent_commit is None:
                print(f"No parent commit for fix {commit.hash}; skipping traversal")
                continue
            #Reset the parent hash to the direct parent of the current commit
            initial_parent_hash = find_parent_hash(commit, git)
            if initial_parent_hash is None:
                print(f"No parent commit for fix {commit.hash}; skipping traversal")
                continue
            next_commit = git.get_commit(initial_parent_hash)
            #Begin by assuming the introducing commit is the previous commit - this will only be updated with commits that contain the modified file
            introducing_commit = initial_parent_commit
            #Traverse back in commits until the modified files appear in that commit's modified files list
            while not found:
                #Check if the parent commit contains the file we are looking for in the modified files
                parent_commit = git.get_commit(find_parent_hash(next_commit, git))
                working_file = None
                for modified_file in parent_commit.modified_files:
                    if file.new_path in (modified_file.new_path, modified_file.old_path):
                        working_file = modified_file
                        break
                if working_file == None:
                    #If the file is not in the modified files, then check the next commit in the history
                    next_commit = parent_commit
                    continue
                else:
                    #If the file is in the modified files, then compare the 2 using the line change detection algorithm
                    working_comparison_content = working_file.source_code_before
                    #Store this content in a file to be compared
                    working_file_path = output_dir / "bugfile_2.py"
                    if working_comparison_content is not None:
                        working_file_path.write_text(working_comparison_content, encoding="utf-8")
                        #Run the line change detection algorithm on the 2 files which were stored
                        result = subprocess.run([sys.executable, "main.py", "--bug"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        #Check if the outputted library contains the line numbers which were flagged
                        output_file_path = Path("resolution_results/bugfile_revised.json")
                        comparison_output = output_file_path.read_text(encoding="utf-8")
                        output_dictionary = json.loads(comparison_output)
                        print(output_dictionary)
                        lines_found = False
                        mappings = output_dictionary.get("mappings", {})
                        for line in changed_lines:
                            if str(line) in mappings:
                                lines_found = True
                            #else:
                                #lines_found = False
                                #break
                        #If the lines were all found in the dictionary, then the commit stored in next_commit is the bug introducing one
                        if lines_found:
                            found = True
                        #If the lines were not all found, then continue onto the next commit
                        else:
                            next_commit = parent_commit
                            introducing_commit = parent_commit
                    else:
                        introducing_commit = parent_commit
                        found = True
                        print("The content of the file being compared to in this commit was empty, so it was introduced between these 2 commits")
            #Print out the details of the findings
            print("The file "+ file.filename+" had a bug fixed at commit "+ commit.hash +": \'"+commit.msg+"\' and was introduced in commit "+ introducing_commit.hash +": \'"+ introducing_commit.msg+"\'\n")