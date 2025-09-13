import os
import orjson
from multiprocessing import Pool, cpu_count

def process_file(args):
    input_path, output_path = args
    frames_scanned, frames_written = 0, 0

    with open(input_path, "r") as f_in, open(output_path, "w") as f_out:
        for line in f_in:
            if not line.strip():
                continue
            frames_scanned += 1

            try:
                frame_obj = orjson.loads(line)
                if not isinstance(frame_obj, dict) or len(frame_obj) != 1:
                    continue

                frame_id_str, frame_data = list(frame_obj.items())[0]
                frame_id = int(frame_id_str)

                # Keep only even frames between 10 and 520
                if 10 <= frame_id <= 520 and frame_id % 2 == 0:
                    traj = frame_data.get("trajectory")
                    if isinstance(traj, list) and traj:
                        # Just slice directly (no numpy needed)
                        frame_data["trajectory"] = traj[::2]

                    f_out.write(orjson.dumps({frame_id_str: frame_data}).decode("utf-8") + "\n")
                    frames_written += 1

            except Exception:
                # Skip malformed lines without crashing
                continue

    return frames_scanned, frames_written


def process_jsonl_files(input_dir, output_dir, workers=None):
    os.makedirs(output_dir, exist_ok=True)

    files = [f for f in os.listdir(input_dir) if f.endswith(".jsonl")]
    total_files = len(files)
    print(f"Found {total_files} files in '{input_dir}'.")

    tasks = [
        (os.path.join(input_dir, f), os.path.join(output_dir, f))
        for f in sorted(files)
    ]

    if workers is None:
        workers = max(1, cpu_count() - 1)  # leave 1 core free

    print(f"Using {workers} parallel workers...")

    total_scanned, total_written = 0, 0
    with Pool(workers) as pool:
        for i, result in enumerate(pool.imap_unordered(process_file, tasks), 1):
            scanned, written = result
            total_scanned += scanned
            total_written += written
            if i % 100 == 0 or i == total_files:
                print(f"[{i}/{total_files}] Processed files... "
                      f"Scanned: {total_scanned}, Written: {total_written}")

    print("\n--- Summary ---")
    print(f"Total files processed: {total_files}")
    print(f"Total frames scanned: {total_scanned}")
    print(f"Total frames written: {total_written}")
    print(f"Filtered files saved to '{output_dir}'")


if __name__ == "__main__":
    INPUT_DIRECTORY = "/share1/rohit.pawar/nusc/CoVLA/states"
    OUTPUT_DIRECTORY = "filtered"
    process_jsonl_files(INPUT_DIRECTORY, OUTPUT_DIRECTORY, workers=8)
