import os
import json
from multiprocessing import Pool, cpu_count
from tqdm import tqdm

# --- Configuration ---
# ❗️ Please verify these paths before running.
# This should be the output directory from the *previous* script.
INPUT_DIR = "/home/jainil.bavishi/Documents/states/" 

# This is the new directory for the filtered files.
OUTPUT_DIR_FILTERED = "/home/jainil.bavishi/Documents/states_after_removed_neg/"

# This is where the summary report files will be saved.
OUTPUT_DIR_REPORTS = "/home/jainil.bavishi/Documents/"

# --- Helper Function ---
def has_negative_x(trajectory):
    """
    Checks if any coordinate point [x, y, z] in a trajectory has a negative x value.
    Returns True if a negative x is found, otherwise False.
    """
    # any() is very efficient as it stops as soon as it finds the first match.
    return any(point[0] < 0 for point in trajectory)

# --- Worker Function for Multiprocessing ---
def process_and_filter_file(input_file_path):
    """
    Processes one .jsonl file. It filters out frames with negative x-coordinates
    in their trajectory, writes the kept frames to a new file, and returns
    the count of frames that were kept.
    """
    file_name = os.path.basename(input_file_path)
    output_file_path = os.path.join(OUTPUT_DIR_FILTERED, file_name)
    
    kept_frames_lines = []
    
    try:
        with open(input_file_path, 'r') as infile:
            for line in infile:
                frame_data = json.loads(line)
                # Get the actual data dictionary for the frame
                frame_content = list(frame_data.values())[0]
                
                trajectory = frame_content.get("trajectory", [])
                
                # If the trajectory has no negative x-coordinates, keep the frame
                if not has_negative_x(trajectory):
                    kept_frames_lines.append(line)
        
        # Write the kept frames to the new file
        if kept_frames_lines:
            with open(output_file_path, 'w') as outfile:
                # Use ''.join for an efficient way to write all lines at once
                outfile.write(''.join(kept_frames_lines))
                
        # Return the file name and the number of frames it now contains
        return (file_name, len(kept_frames_lines))

    except Exception as e:
        # Report any errors and return a count of 0 for this file
        print(f"\nError processing {file_name}: {e}")
        return (file_name, 0)

# --- Main Execution Block ---
def main():
    """
    Main function to orchestrate the file discovery, parallel processing,
    and report generation.
    """
    print("--- CoVLA Trajectory Filtering Script ---")

    # 1. Set up output directories
    os.makedirs(OUTPUT_DIR_FILTERED, exist_ok=True)
    os.makedirs(OUTPUT_DIR_REPORTS, exist_ok=True)
    print(f"✅ Filtered files will be saved in: {OUTPUT_DIR_FILTERED}")
    print(f"✅ Report files will be saved in: {OUTPUT_DIR_REPORTS}")

    # 2. Find all files to process
    try:
        files_to_process = [os.path.join(INPUT_DIR, f) for f in os.listdir(INPUT_DIR) if f.endswith('.jsonl')]
        if not files_to_process:
            print(f"⚠️ Warning: No .jsonl files found in {INPUT_DIR}. Please check the path.")
            return
        print(f"Found {len(files_to_process)} files to process.")
    except FileNotFoundError:
        print(f"❌ Error: Input directory not found at {INPUT_DIR}. Please correct the path.")
        return

    # 3. Process files in parallel
    num_processes = cpu_count()
    print(f"🚀 Starting parallel filtering with {num_processes} cores...")
    
    results = []
    with Pool(processes=num_processes) as pool:
        # tqdm shows a progress bar
        results = list(tqdm(pool.imap(process_and_filter_file, files_to_process), total=len(files_to_process)))

    # 4. Aggregate results and generate reports
    print("\nProcessing complete. Generating reports...")
    
    total_frames_left = 0
    frame_counts_dict = {}

    for file_name, count in results:
        frame_counts_dict[file_name] = count
        total_frames_left += count

    # 4a. Write the frame counts JSON file
    frame_count_filepath = os.path.join(OUTPUT_DIR_REPORTS, "frame_counts.json")
    with open(frame_count_filepath, 'w') as f:
        json.dump(frame_counts_dict, f, indent=4)
    print(f"✅ Frame count summary saved to: {frame_count_filepath}")

    # 4b. Write the total count text file
    total_count_filepath = os.path.join(OUTPUT_DIR_REPORTS, "output.txt")
    with open(total_count_filepath, 'w') as f:
        f.write(f"Total number of frames left: {total_frames_left}\n")
    print(f"✅ Total frame count saved to: {total_count_filepath}")
    
    print(f"\n🎉 Filtering finished successfully! Total frames remaining: {total_frames_left}")

if __name__ == "__main__":
    main()