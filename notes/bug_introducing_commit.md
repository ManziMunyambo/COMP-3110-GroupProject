Bug Introducing Commit Identification

Assumptions/Limitations for the Algorithm:
- Each commit is assumed to be an isolated event. It either introduces 1 functionality or fixes 1 bug. This allows the algorithm to run without having to decide which changed lines and files actually relate to the bug (syntax and logic checks)
- The 'introduced bug' will be the last time the impacted ('fixed') line changed in the traversal. If the same line had a bug in it before the last time that line was changed, this is considered to be a different bug. This is because the line was still a bug, but it was changed, even if that change introduced a new bug.
- The output dictionary (saved file) of our changed line detection algorithm only includes line numbers which changed. Therefore, the change can be identified by the line number from file 1 existing as a key in the dictionary.
- For simplicity, if a commit has multiple parents, either the first commit in the main branch or the first listed parent is chosen to be traversed next. 
- Comparison only works on Python files at this point. 

Idea Behind Algorithm (use of PyDriller):
1. Traverse through the commits of a repo until one of them has a message containing "fix"
2. For each such commit, perform the following steps
3. Access that commit's modifiedFiles
    - Note: since we assume every commit has a single purpose, then every file in the modifiedFiles list is related to the single fix being made
4. For each modifiedFile, access the lines which changed in this commit
    - Note: since we assume every commit has a single purpose, all of these line changes are related to the single fix being made
5. Access the same file in the commit immediately before the one that fixes the problem
    - This will be the file version we use as file 1 in our line change detection algorithm, since we know this version still includes the bug
6. Traverse through previous commits until this file is in the modifiedFiles list again.
    - Once found, use this file as file 2 for the changed line detection algorithm
7. If all lines flagged as changed in the original commit are in the outputted dictionary for the changed line detection, then this is the place where the bug was introduced (it existed in those lines in file 1, but it was not the same in file 2)
8. Then, the introducing commit is identified as one of the following:
    - If a commit is identified as the introducing one, then the commit which came immediately before it that also changed the particular file being observed is the one which introduced the bug
    - If the traversal gets to the beginning of that file's commit history (where the file was introduced), then this first commit with the file is the introducing commit
9. Print the details of the fixing and introducing commits

Logic of the bug_introducing_commit.py File:
1. Access the repo through the url constant
2. Temporarily clone the repo locally
3. Store all the commit objects
4. Traverse the commits and run the rest of the algorithm each time one of them contains 'fix' in its message
5. Iterate through all the modifiedFiles for the commit
6. Calculate the changed line set based on the file's diff_parsed attribute
7. Store the content of the file before the bug-fixing commit as bugfile_1.py
8. Find the commit's parent commit and store that initially in introducing_commit
9. Traverse through the file's commit history by finding each commit's parent, until the introducing commit is found
    - If the current parent commit does not contain the particular file in its modifiedFiles list, skip that commit
    - Otherwise, if the file's content in this commit is not empty, store the file content in the parent commit in bugfile_2.py
    - Run main.py --bug, which will access bugfile_1.py and bugfile_2.py
    - Access the outputted json file and convert it to a dictionary
    - Check that the lines which were initially flagged as changed are in this dictionary
        - If so, stop traversing, and the current introducing_commit is the identified commit
    - If the current parent commit contained the file, but was not matched as the introducing commit, store this commit as the introducing_commit, since it was the last checked commit that contained the file being looked at. Then, move onto the next parent commit
    - If the content of the file is empty, then set introducing_commit to the current parent commit and end the traversal, because the file was empty and then it has content, so this must be where the bug was introduced
10. Print the information for this file fix
