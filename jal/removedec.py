import os
import json
import numpy as np

def remove_decreasing_x(input_dir, tolerance=0.0):
    files_to_process = [f for f in os.listdir(input_dir) if f.endswith(".jsonl")]
    total_files = len(files_to_process)

    print(f"Found {total_files} files to clean in '{input_dir}'.")

    total_frames_scanned = 0
    total_frames_written = 0
    total_frames_removed = 0

    for i, filename in enumerate(sorted(files_to_process)):
        file_path = os.path.join(input_dir, filename)

        frames_scanned_in_file = 0
        frames_written_in_file = 0
        frames_removed_in_file = 0

        # Read all lines and rewrite the file in place
        new_lines = []
        with open(file_path, "r") as f_in:
            for line_num, line in enumerate(f_in, 1):
                if not line.strip():
                    continue
                frames_scanned_in_file += 1
                total_frames_scanned += 1

                try:
                    frame_obj = json.loads(line)
                    if not isinstance(frame_obj, dict) or len(frame_obj) != 1:
                        continue

                    frame_id_str, frame_data = list(frame_obj.items())[0]
                    traj = frame_data.get("trajectory")

                    if isinstance(traj, list) and len(traj) > 1:
                        traj_np = np.array(traj, dtype=float)
                        x_coords = traj_np[:, 0]

                        # Check if any xi < x(i-1) - tolerance
                        if np.any(np.diff(x_coords) < -tolerance):
                            frames_removed_in_file += 1
                            total_frames_removed += 1
                            continue  # skip this frame

                    # If valid, keep the frame
                    new_lines.append(json.dumps({frame_id_str: frame_data}) + "\n")
                    frames_written_in_file += 1
                    total_frames_written += 1

                except json.JSONDecodeError:
                    print(f"  - WARNING: JSON decode error in {filename} line {line_num}")
                except Exception as e:
                    print(f"  - WARNING: Error at {filename}:{line_num} → {e}")

        # Rewrite the cleaned file in place
        with open(file_path, "w") as f_out:
            f_out.writelines(new_lines)

        print(f"[{i+1}/{total_files}] {filename}: "
              f"kept {frames_written_in_file}/{frames_scanned_in_file}, "
              f"removed {frames_removed_in_file}.")

    print("\n--- Summary ---")
    print(f"Total files processed: {total_files}")
    print(f"Total frames scanned: {total_frames_scanned}")
    print(f"Total frames removed (x decreasing): {total_frames_removed}")
    print(f"Total frames remaining: {total_frames_written}")
    print("All files cleaned in place.")


if __name__ == "__main__":
    INPUT_DIRECTORY = "filtered"   # your folder with 10k cleaned files
    TOLERANCE = 1e-6               # adjust this value for numerical noise
    remove_decreasing_x(INPUT_DIRECTORY, tolerance=TOLERANCE)
