import os
import json
import math
from multiprocessing import Pool, cpu_count
from tqdm import tqdm

# --- Configuration ---
# ❗️ Please verify these paths before running.

# Input directory from the previous filtering step
INPUT_DIR = "/home/jainil.bavishi/Documents/states_increasing_x/"

# New output directory for this script's results
OUTPUT_DIR_FILTERED = "/home/jainil.bavishi/Documents/states_distance/"

# Directory for the final summary text file
OUTPUT_DIR_REPORTS = "/home/jainil.bavishi/Documents/"

# --- Parameters ---
# The minimum total 2D distance a trajectory must have to be kept.
# You can easily change this value.
DISTANCE_CHECK = 20.0

# --- Helper Function ---
def calculate_total_trajectory_length(trajectory):
    """
    Calculates the total 2D Euclidean distance of a trajectory by summing
    the distances between consecutive points (p_i and p_{i+1}).
    """
    # A trajectory needs at least two points to have a length.
    if len(trajectory) < 2:
        return 0.0

    total_length = 0.0
    # Iterate through all points up to the second to last one.
    for i in range(len(trajectory) - 1):
        # Get current and next points
        p1 = trajectory[i]
        p2 = trajectory[i+1]
        
        # Calculate the difference in x and y coordinates
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        
        # Add the Euclidean distance for this segment to the total
        total_length += math.sqrt(dx**2 + dy**2)
        
    return total_length

# --- Worker Function for Multiprocessing ---
def process_file_by_distance(input_file_path):
    """
    Reads a .jsonl file, calculates the trajectory length for each frame,
    and keeps only those frames that meet the DISTANCE_CHECK threshold.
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
                
                # Calculate the total 2D length of the trajectory
                trajectory_length = calculate_total_trajectory_length(trajectory)
                
                # Keep the frame if its trajectory is long enough
                if trajectory_length >= DISTANCE_CHECK:
                    kept_frames_lines.append(line)

        # Write the kept frames to the new file
        if kept_frames_lines:
            with open(output_file_path, 'w') as outfile:
                outfile.write(''.join(kept_frames_lines))
                
        # Return the file name and the count of frames that were kept
        return (file_name, len(kept_frames_lines))

    except Exception as e:
        print(f"\nError processing {file_name}: {e}")
        return (file_name, 0)

# --- Main Execution Block ---
def main():
    """
    Main function to orchestrate file discovery, parallel processing,
    and final report generation.
    """
    print("--- CoVLA Trajectory Distance Filter ---")
    print(f"Using Minimum Distance Check: {DISTANCE_CHECK}")

    # 1. Set up output directories
    os.makedirs(OUTPUT_DIR_FILTERED, exist_ok=True)
    os.makedirs(OUTPUT_DIR_REPORTS, exist_ok=True)
    print(f"✅ Filtered files will be saved in: {OUTPUT_DIR_FILTERED}")
    print(f"✅ Report file will be saved in: {OUTPUT_DIR_REPORTS}")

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
        results = list(tqdm(pool.imap(process_file_by_distance, files_to_process), total=len(files_to_process)))

    # 4. Aggregate results and generate the final report
    print("\nProcessing complete. Generating final report...")
    
    total_frames_left = sum(count for file_name, count in results)

    # Write the total count text file
    total_count_filepath = os.path.join(OUTPUT_DIR_REPORTS, "output_dist.txt")
    with open(total_count_filepath, 'w') as f:
        f.write(f"Total number of frames left after distance check: {total_frames_left}\n")
    print(f"✅ Total frame count saved to: {total_count_filepath}")
    
    print(f"\n🎉 All tasks complete! Final number of frames: {total_frames_left}")

if __name__ == "__main__":
    main()