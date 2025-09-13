import os
import json

def filter_files_by_trajectory(source_folder, destination_folder):
    """
    Filters frames from .jsonl files based on trajectory displacement and saves
    the valid frames to new files in a destination folder.

    A frame is considered valid if the absolute difference between the first and
    last x-coordinate in its 'trajectory' list is >= 20.

    Args:
        source_folder (str): The folder containing the .jsonl files to process.
        destination_folder (str): The folder where the filtered files will be saved.
    """
    # --- Step 1: Check for source directory and create destination directory ---
    if not os.path.isdir(source_folder):
        print(f"Error: The source directory '{source_folder}' was not found.")
        return

    try:
        os.makedirs(destination_folder, exist_ok=True)
        print(f"Destination folder '{destination_folder}' is ready.")
    except OSError as e:
        print(f"Error creating destination directory '{destination_folder}': {e}")
        return

    print(f"Starting to process and filter files from '{source_folder}'...")
    files_created = 0
    total_frames_processed = 0
    total_frames_kept = 0

    # --- Step 2: Iterate through each file in the source folder ---
    for filename in os.listdir(source_folder):
        if not filename.endswith(".jsonl"):
            continue

        source_path = os.path.join(source_folder, filename)
        destination_path = os.path.join(destination_folder, filename)
        valid_frames_data = []

        try:
            with open(source_path, 'r') as f:
                for line in f:
                    total_frames_processed += 1
                    try:
                        data = json.loads(line)
                        # Get the first key (e.g., "10", "12", which is the frame ID)
                        frame_key = next(iter(data))
                        trajectory = data[frame_key].get("trajectory")

                        # --- Step 3: Check the trajectory condition ---
                        if trajectory and len(trajectory) >= 2:
                            first_x = trajectory[0][0]
                            last_x = trajectory[-1][0]

                            if abs(last_x - first_x) >= 20:
                                # If the condition is met, keep the original line
                                valid_frames_data.append(line)
                                total_frames_kept += 1

                    except (json.JSONDecodeError, StopIteration, IndexError, KeyError) as e:
                        print(f"Skipping a malformed line in {filename}: {e}")
                        continue
            
            # --- Step 4: Write the valid frames to a new file ---
            if valid_frames_data:
                with open(destination_path, 'w') as out_f:
                    for frame_line in valid_frames_data:
                        out_f.write(frame_line)
                files_created += 1

        except Exception as e:
            print(f"An unexpected error occurred while processing file {filename}: {e}")

    # --- Step 5: Print the final summary ---
    print("\n--- Filtering Complete ---")
    print(f"Total frames processed: {total_frames_processed}")
    print(f"Total frames kept after filtering: {total_frames_kept}")
    print(f"New files created in '{destination_folder}': {files_created}")


# --- Execution ---
# Define the source folder (created in the last step) and the final destination folder.
SOURCE_DIRECTORY = "sunny_filtered_files"
DESTINATION_DIRECTORY = "final_filtered_files"

# Run the function
filter_files_by_trajectory(SOURCE_DIRECTORY, DESTINATION_DIRECTORY)

