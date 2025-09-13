import os
import shutil

def filter_and_copy_files(source_folder, id_file, destination_folder):
   
    # --- Step 1: Read the allowed file IDs into a set for efficient lookup ---
    try:
        with open(id_file, 'r') as f:
            allowed_ids = set(line.strip() for line in f)
        print(f"Successfully loaded {len(allowed_ids)} file IDs from '{id_file}'.")
    except FileNotFoundError:
        print(f"Error: The ID file '{id_file}' was not found. Please run the previous script first.")
        return

    # --- Step 2: Check for source directory and create destination directory ---
    if not os.path.isdir(source_folder):
        print(f"Error: The source directory '{source_folder}' was not found.")
        return

    try:
        os.makedirs(destination_folder, exist_ok=True)
        print(f"Destination folder '{destination_folder}' is ready.")
    except OSError as e:
        print(f"Error creating destination directory '{destination_folder}': {e}")
        return

    print(f"Starting to copy files from '{source_folder}' to '{destination_folder}'...")
    copied_files_count = 0

    # --- Step 3: Iterate through files and copy if ID matches ---
    for filename in os.listdir(source_folder):
        # Extract the file ID from the filename (e.g., "file123.jsonl" -> "file123")
        file_id = os.path.splitext(filename)[0]

        if file_id in allowed_ids:
            source_path = os.path.join(source_folder, filename)
            destination_path = os.path.join(destination_folder, filename)

            try:
                # copy2 preserves file metadata like modification times
                shutil.copy2(source_path, destination_path)
                copied_files_count += 1
            except Exception as e:
                print(f"Could not copy file {filename}: {e}")

    # --- Step 4: Print the final summary ---
    print("\n--- Process Complete ---")
    print(f"Successfully copied {copied_files_count} files to '{destination_folder}'.")

# --- Execution ---
# Define the source folder, the ID file, and the new destination folder.
FILTERED_DATA_DIRECTORY = "filtered"
ID_FILE_NAME = "sunny_weather.txt"
DESTINATION_DIRECTORY = "sunny_filtered_files"

# Run the function
filter_and_copy_files(FILTERED_DATA_DIRECTORY, ID_FILE_NAME, DESTINATION_DIRECTORY)