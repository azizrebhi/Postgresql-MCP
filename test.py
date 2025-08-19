import os
import csv
import re

def clean_and_parse_log(file_path):
    with open(file_path, 'r', encoding='latin1') as f:
        raw_lines = f.readlines()

    entries = []
    current_entry = {}
    query_lines = []
    inside_query = False

    for line in raw_lines:
        line = line.strip()

        if line.startswith("File:"):
            # Save previous entry if exists
            if current_entry:
                current_entry['Query'] = " ".join(query_lines).strip()
                entries.append(current_entry)
                current_entry = {}
                query_lines = []
                inside_query = False
            
            current_entry['File'] = line[len("File: "):]

        elif line.startswith("Timestamp:"):
            current_entry['Timestamp'] = line[len("Timestamp: "):]

        elif line.startswith("Duration:"):
            # Extract just the number (milliseconds)
            duration_match = re.search(r"Duration: ([\d.]+) ms", line)
            current_entry['Duration_ms'] = float(duration_match.group(1)) if duration_match else None
        elif line.startswith("Query:"):
            inside_query = True
            query_lines = []  # reset query lines
        elif line.startswith("--------------------------------------------------"):
            # End of an entry: save the last query if any
            if inside_query and current_entry:
                current_entry['Query'] = " ".join(query_lines).strip()
                entries.append(current_entry)
                current_entry = {}
                query_lines = []
                inside_query = False

        else:
            # If inside query, accumulate query lines (handle multiline queries)
            if inside_query:
                query_lines.append(line)

    # Handle last entry if file doesn't end with separator
    if current_entry:
        current_entry['Query'] = " ".join(query_lines).strip()
        entries.append(current_entry)

    return entries

def print_entries(entries):
    for i, e in enumerate(entries, 1):
        print(f"Entry #{i}")
        print(f"File: {e.get('File', 'N/A')}")
        print(f"Timestamp: {e.get('Timestamp', 'N/A')}")
        print(f"Duration (ms): {e.get('Duration_ms', 'N/A')}")
        print("Query:")
        print(e.get('Query', 'N/A'))
        print("-" * 50)

if __name__ == "__main__":
    log_file = r"C:\Program Files\PostgreSQL\16\data\log\postgresql-2025-08-08_101702.csv"
 # change this to your actual file name
    parsed_entries = clean_and_parse_log(log_file)
    print_entries(parsed_entries)
