import os
import orjson
from tempfile import NamedTemporaryFile
import shutil

def clean_negative_x(input_dir):
    files = [f for f in os.listdir(input_dir) if f.endswith(".jsonl")]
    total_files = len(files)
    print(f"Found {total_files} files in '{input_dir}'.")

    total_scanned, total_written = 0, 0

    for i, filename in enumerate(sorted(files), 1):
        file_path = os.path.join(input_dir, filename)

        # Write to a temp file first (safe overwrite)
        with open(file_path, "r") as f_in, NamedTemporaryFile("w", delete=False, dir=input_dir) as f_out:
            frames_scanned, frames_written = 0, 0

            for line in f_in:
                if not line.strip():
                    continue
                frames_scanned += 1

                try:
                    frame_obj = orjson.loads(line)
                    if not isinstance(frame_obj, dict) or len(frame_obj) != 1:
                        continue

                    frame_id_str, frame_data = list(frame_obj.items())[0]
                    traj = frame_data.get("trajectory")

                    if isinstance(traj, list) and traj:
                        # Check if all x values >= 0
                        if all(p[0] >= 0 for p in traj):
                            f_out.write(orjson.dumps({frame_id_str: frame_data}).decode("utf-8") + "\n")
                            frames_written += 1

                except Exception:
                    continue  # skip malformed

            total_scanned += frames_scanned
            total_written += frames_written

        # Replace original file with cleaned version
        shutil.move(f_out.name, file_path)

        if i % 100 == 0 or i == total_files:
            print(f"[{i}/{total_files}] {filename}: kept {frames_written}/{frames_scanned} frames "
                  f"(Total written so far: {total_written})")

    print("\n--- Summary ---")
    print(f"Total files processed: {total_files}")
    print(f"Total frames scanned: {total_scanned}")
    print(f"Total frames written: {total_written}")
    print("All files cleaned in place.")

if __name__ == "__main__":
    FILTERED_DIR = "filtered"  # path to your filtered folder
    clean_negative_x(FILTERED_DIR)
