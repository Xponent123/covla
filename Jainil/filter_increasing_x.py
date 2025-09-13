import os
import json
from multiprocessing import Pool, cpu_count
from tqdm import tqdm

# --- Configuration ---
# ❗️ Please verify these paths before running.

# Input directory (output from the negative x filter)
INPUT_DIR = "/home/jainil.bavishi/Documents/states_after_removed_neg/"

# New output directory for this corrected script's results
OUTPUT_DIR_FILTERED = "/home/jainil.bavishi/Documents/states_increasing_x/"

# Directory for the summary report files
OUTPUT_DIR_REPORTS = "/home/jainil.bavishi/Documents/"

# --- Parameters ---
# This tolerance value allows for a small decrease in the x-coordinate.
# For example, a tolerance of 0.1 means x_next can be as low as
# (x_current - 0.1) and still be considered valid.
# Set to 0.0 for a strictly non-decreasing check.
TOLERANCE = 0.1

# --- Worker Function for Multiprocessing ---
def process_file_with_correct_logic(input_file_path):
    """
    Reads a .jsonl file and filters it. A frame is kept only if, within its
    own trajectory, the x-coordinate is monotonically increasing between
    adjacent points (i and i+1), respecting the tolerance.
    """
    file_name = os.path.basename(input_file_path)
    output_file_path = os.path.join(OUTPUT_DIR_FILTERED, file_name)
    
    kept_frames_lines = []
    
    try:
        with open(input_file_path, 'r') as infile:
            for line in infile:
                frame_data = json.loads(line)
                frame_content = list(frame_data.values())[0]
                trajectory = frame_content.get("trajectory", [])
                
                is_valid_frame = True
                
                # We need at least 2 points in the trajectory to make a comparison.
                if len(trajectory) > 1:
                    # Loop through the trajectory points up to the second to last one.
                    for i in range(len(trajectory) - 1):
                        x_current = trajectory[i][0]
                        x_next = trajectory[i+1][0]
                        
                        # Check for violation: if the next x is smaller than the current one
                        # minus the allowed tolerance, the frame is invalid.
                        if x_next < (x_current - TOLERANCE):
                            is_valid_frame = False
                            break # A single violation makes the whole frame invalid
                
                # If the frame is still valid after checking all points, keep it.
                if is_valid_frame:
                    kept_frames_lines.append(line)

        # Write all the kept frames from this file to a new file.
        if kept_frames_lines:
            with open(output_file_path, 'w') as outfile:
                outfile.write(''.join(kept_frames_lines))
                
        # Return the file name and the number of frames it now contains.
        return (file_name, len(kept_frames_lines))

    except Exception as e:
        print(f"\nError processing {file_name}: {e}")
        return (file_name, 0)

# --- Main Execution Block ---
def main():
    """
    Main function to orchestrate the file discovery, parallel processing,
    and report generation.
    """
    print("--- CoVLA Intra-Frame Increasing X-Coordinate Filter (Corrected) ---")
    print(f"Using Tolerance: {TOLERANCE}")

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
        results = list(tqdm(pool.imap(process_file_with_correct_logic, files_to_process), total=len(files_to_process)))

    # 4. Aggregate results and generate reports
    print("\nProcessing complete. Generating reports...")
    
    total_frames_left = 0
    frame_counts_dict = {}

    for file_name, count in results:
        frame_counts_dict[file_name] = count
        total_frames_left += count

    # 4a. Write the frame counts JSON file
    frame_count_filepath = os.path.join(OUTPUT_DIR_REPORTS, "frames_increasing_x.json")
    with open(frame_count_filepath, 'w') as f:
        json.dump(frame_counts_dict, f, indent=4)
    print(f"✅ Frame count summary saved to: {frame_count_filepath}")

    # 4b. Write the total count text file
    total_count_filepath = os.path.join(OUTPUT_DIR_REPORTS, "output_incre.txt")
    with open(total_count_filepath, 'w') as f:
        f.write(f"Total number of frames left: {total_frames_left}\n")
    print(f"✅ Total frame count saved to: {total_count_filepath}")
    
    print(f"\n🎉 Filtering finished successfully! Total frames remaining: {total_frames_left}")

if __name__ == "__main__":
    main()