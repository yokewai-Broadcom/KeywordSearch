import os

# === SETTINGS ===
# folder_path = r"C:\\Users\\yf881634\\Desktop\\Local_BO_Tests"  # <-- change this to your folder
folder_path = r"S:\COQ_CCOQ"
source_submission_path = r"\\wsdsgsvc03.sgn.broadcom.net\CM_RAW_FILES\INARI\COQ_CCOQ_SUBMISSION\STAGE"
source_validation_path = r"\\wsdsgsvc03.sgn.broadcom.net\CM_RAW_FILES\INARI\COQ_CCOQ_VALIDATION\STAGE"
keyword = "PT5421407717"             # <-- change this to your keyword

# Make keyword lowercase for case-insensitive match
keyword_lower = keyword.lower()

# Dictionary to store matches: {filename: [(row_num, row_content), ...]}
matches = {}

# Loop through all files in folder
for filename in os.listdir(folder_path):
    if filename.lower().endswith(".csv"):
        file_path = os.path.join(folder_path, filename)
        print(f"Searching: {file_path}")
        try:
            matching_rows = []
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                for row_num, line in enumerate(f, start=1):
                    if keyword_lower in line.lower():
                        matching_rows.append((row_num, line.rstrip()))
            
            if matching_rows:
                matches[filename] = matching_rows
        except Exception as e:
            print(f"Error reading {filename}: {e}")

# Print results at the end
print("=" * 50)
print("SEARCH RESULTS")
print("=" * 50)

if matches:
    for filename, rows in matches.items():
        print(f"\n{filename}")
        for row_num, row_content in rows:
            print(f"  Row {row_num}: {row_content}")
    
    total_matches = sum(len(rows) for rows in matches.values())
    print("\n" + "=" * 50)
    print(f"Found {total_matches} matching row(s) in {len(matches)} file(s)")
else:
    print("No CSV files contain the keyword.")