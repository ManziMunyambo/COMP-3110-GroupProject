Algorithm for Candidate List Generation (Call generate_candidate_list(FileA, FileB, num_candiadtes, threshold) to run)
1. Define an empty dictionary to hold the candidate lists generated
2. Traverse through File A, and ignore all lines which were already matched
3. For unmatched lines:
    - Create an entry in the dictionary for this line, including the line number (key), content, context, and an empty candidate list
    - Find the candidate pairings for that single line
4. To find candidate pairings for a line:
    - Calculate the simhash of the line's content and context separately 
    - Sort out the lines from File B which are unmatched
    - For each unmatched line in File B, calculates the simhashes for its content and context
    - Caluclate the hamming distance between File A and File B based on the weighted average of their combined content and context simhashes
    - If the hamming distance is above the threshold and is within the lowest num_candidate scores, store it 
    - Once all unmatched lines in FileB have been compared, store the top num_candidate lines as the as the candidate_list for FileA in the candidate list dictionary
5. Return the dictionary

How to Use the Candidate List Generation (Input/Output Specifications for Integration)

There are 5 functions in the candidate_list_generation.py file. 4 of the 5 are helper functions which should not need to be called externally. 
Call generate_candidate_list(FileA, FileB, num_candidates, threshold) -> total_candidate_list to generate the candidate lists for lines in File A 

Input for generate_candidate_list():

- FileA: 
    -  a dictionary designed based on the difflib.Differ().compare(fileA, fileB) function
    - the format of the dictionary should be as follows:
        File_A_lines = {
            line#:{
                content: "",
                matching_line: ""
                context: "",
            }
        }

    - Filling FileA:
        - The "line#" should be filled by keeping track of the index of lines in File A and lines in File B
            - Note: if the line in difflib.Differ().compare(fileA, fileB) begins with "  ", then it is identical in A and B
                - In this case, the "matching_line" should be filled in with the index - same in FileA and FileB, increment both index markers
            - If the line in difflib.Differ().compare(fileA, fileB) begins with "- ", then it is in File A only - increment file A's index marker
            - If the line in difflib.Differ().compare(fileA, fileB) begins with "+ ", then it is in File B only - increment file B's index marker
        - "content" is filled with the line that was returned in difflib.Differ().compare(fileA, fileB), but removing the first 2 characters
        - Once all lines are added to the dictionary, "context" should be filled in only for the lines which have no value for "matching_line", and "matching_line" should be set to -1
            - Using matching_line = NULL was tried, but sometimes Python had trouble making the comparison. -1 is a safer flag
            - Concatenate the line's content for all lines N before and N after the one that requires the context

- FileB: 
    -  a dictionary designed based on the difflib.Differ().compare(fileA, fileB) function
    - the format of the dictionary should be as follows:
        File_B_lines = {
            line#:{
                content: "",
                matching_line: ""
                context: "",
            }
        }
    
    - FileB should be filled the same way as File A, and the 2 may be filled at the same time

- num_candidates 
    - The top n candidates should be chosen for each unmatched line in FileA

- threshold
    - The maximum threshold of the hamming distance that is acceptable
    - Ranges from 0-1: 0 is identical, 1 is not similar at all
    - Even if the num_candidates is not reached, if there are no more possible matchings that are below the threshold, then no other possible matchings will be added to the candidate list for that line in FileA - they are too different to be considered


Output for generate_candidate_list():
- The output will be a dictionary of the following format:
    - candidates_FileA = {
        line#: {
            content: "",
            context: "",
            candidate_list: {
                line#: {
                    content: "",
                    context: "",
                    hamming_distance: ""
                }
            }
        }
    }
- Note: hamming_distance is the distance from the line in File A to the line in File B
- Note: File A and File B are now filtered so that only lines which have changed (were not matched during comparison.py) are considered to be in the candidate list
- Not sure if context is necessary for further steps yet, but most likely not