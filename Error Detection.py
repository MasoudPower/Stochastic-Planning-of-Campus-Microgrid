import re
import os

# Path to the directory containing log files
directory = r"C:\University\Best Estimate\Conference\Results\Final\NREL\Logs"

# Get a list of all files in the directory
file_list = os.listdir(directory)

# Loop over each file in the directory
for file in file_list:

    # Construct the full path to the file
    file_path = os.path.join(directory, file)

    # Open the file and read its contents
    with open(file_path, 'r') as file:
        content = file.read()

    # List of error patterns (regex) to search for in the log files
    error_patterns = [
        r"OPTIMIZATION FAILED",           # Indicates optimization process failed
        r"NaN value found",               # Indicates numerical instability or invalid values
        r"missing",                       # General term to catch missing data, variables, etc.
        r"not recognized",                # Indicates unrecognized command or parameter
        r"EXCEPTION during optimization", # Catches exceptions specifically during optimization
        r"WARNING: No data for"           # Specific warning message format to flag missing inputs
    ]

    # Dictionary to store how many times each error pattern is found
    error_counts = {}

    # Search the content for each error pattern (case-insensitive)
    for pattern in error_patterns:
        matches = re.findall(pattern, content, flags=re.IGNORECASE)
        if matches:
            error_counts[pattern] = len(matches)  # Store the count if pattern is found

    # Print a summary of errors found in the current file
    if error_counts:
        print("Error Summary:")
        for pattern, count in error_counts.items():
            print(f"'{pattern}' found {count} time(s) in file : {file_path}")
    else:
        # No matching error patterns were found in this file
        print(f"No error patterns found in file : {file_path}")
