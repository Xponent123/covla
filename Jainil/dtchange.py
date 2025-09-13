import os
import json
from multiprocessing import Pool, cpu_count
from tqdm import tqdm

# --- Configuration ---
# ❗️ Please verify these paths before running the script.
INPUT_DIR = "/share1/rohit.pawar/nusc/CoVLA/states/"
OUTPUT_DIR = "/home/jainil.bavishi/Documents/states/"

def process_jsonl_file(input_file_path):
    """
    Reads a single .jsonl file, downsamples its frames and trajectories,
    and writes the result to a new file in the output directory.
    """
    try:
        # Define the path for the new output file
        file_name = os.path.basename(input_file_path)
        output_file_path = os.path.join(OUTPUT_DIR, file_name)

        # Open the input file and create the new output file
        with open(input_file_path, 'r') as infile, open(output_file_path, 'w') as outfile:
            for line in infile:
                # Load the JSON object from the current line
                frame_data = json.loads(line)
                
                # The frame index is the single key in the dictionary, e.g., "0", "1"
                frame_index_str = list(frame_data.keys())[0]
                frame_index = int(frame_index_str)

                # --- 1. Frame Selection Logic ---
                # We want frames starting from index 9 up to 519 (inclusive).
                # We select every alternate frame (9, 11, 13, ... , 519).
                if 9 <= frame_index <= 519 and (frame_index - 9) % 2 == 0:
                    
                    # Get the dictionary containing the frame's data
                    frame_content = frame_data[frame_index_str]
                    
                    # --- 2. Trajectory Downsampling Logic ---
                    # Check if 'trajectory' data exists
                    if "trajectory" in frame_content:
                        original_trajectory = frame_content["trajectory"]
                        
                        # Select every alternate coordinate (index 0, 2, 4, ..., 58)
                        downsampled_trajectory = original_trajectory[::2]
                        
                        # Update the trajectory data in our dictionary
                        frame_content["trajectory"] = downsampled_trajectory
                        # Also update the trajectory count to the new length
                        frame_content["trajectory_count"] = len(downsampled_trajectory)
                    
                    # Write the modified frame data as a new line in the output file
                    outfile.write(json.dumps({frame_index_str: frame_content}) + '\n')
                    
        return f"Successfully processed {file_name}"

    except Exception as e:
        # Report any errors encountered for a specific file
        return f"Error processing {os.path.basename(input_file_path)}: {e}"

def main():
    """
    Main function to find all files and process them in parallel.
    """
    print("--- CoVLA Dataset Downsampling Script ---")

    # Ensure the output directory exists, create it if it doesn't
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"✅ Output directory is ready: {OUTPUT_DIR}")

    # Find all .jsonl files in the source directory
    try:
        files_to_process = [os.path.join(INPUT_DIR, f) for f in os.listdir(INPUT_DIR) if f.endswith('.jsonl')]
        if not files_to_process:
            print(f"⚠️ Warning: No .jsonl files found in {INPUT_DIR}. Please check the path.")
            return
        print(f"Found {len(files_to_process)} files to process.")
    except FileNotFoundError:
        print(f"❌ Error: Input directory not found at {INPUT_DIR}. Please correct the path.")
        return

    # Use a pool of processes to handle files in parallel for speed
    # We use as many processes as there are CPU cores available
    num_processes = cpu_count()
    print(f"🚀 Starting parallel processing with {num_processes} cores...")

    with Pool(processes=num_processes) as pool:
        # tqdm creates a smart progress bar to monitor the script's progress
        results = list(tqdm(pool.imap(process_jsonl_file, files_to_process), total=len(files_to_process)))
    
    # Optional: You can uncomment the following lines to print any errors that occurred
    # error_count = 0
    # for res in results:
    #     if "Error" in res:
    #         print(res)
    #         error_count += 1
    # print(f"Processing finished with {error_count} errors.")

    print("\n🎉 All files have been processed successfully!")

if __name__ == "__main__":
    main()