# JSONL Frame Filtering Pipeline

This is a complete pipeline for processing JSONL files containing frame data through multiple filtering stages.

## Overview

The pipeline consists of 5 scripts that work together:

1. **`outlier.py`** - Initial filtering and trajectory reduction
2. **`noneg.py`** - Remove frames with negative x coordinates
3. **`removedec.py`** - Remove frames with decreasing x coordinates
4. **`weather.py`** - Filter by weather conditions (requires ID file)
5. **`more20m.py`** - Keep only trajectories with ≥20m displacement

## Requirements

Install the required dependencies:

```bash
pip install orjson numpy
```

## Complete Pipeline Usage

### Step 1: Initial Filtering (`outlier.py`)

Filters frames and reduces trajectory data:

```bash
python outlier.py
```

**Default paths in script:**
- Input: `/share1/rohit.pawar/nusc/CoVLA/states`
- Output: `filtered/`
- Workers: 8

- Keeps frames with IDs 10-520 (even numbers only)
- Reduces trajectory points by half (every 2nd point)
- Uses parallel processing for speed

### Step 2: Remove Negative X Coordinates (`noneg.py`)

Removes frames where any trajectory point has x < 0:

```bash
python noneg.py
```

**Default path in script:**
- Input/Output: `filtered/` (processes in-place)

- Processes files in the `filtered/` directory in-place
- Only keeps frames where all trajectory x-coordinates ≥ 0

### Step 3: Remove Decreasing X Coordinates (`removedec.py`)

Removes frames with non-monotonic x progression:

```bash
python removedec.py
```

**Default paths in script:**
- Input/Output: `filtered/` (processes in-place)
- Tolerance: `1e-6`

- Removes frames where x-coordinates decrease along trajectory
- Configurable tolerance for numerical noise
- Processes files in-place

### Step 4: Weather Filtering (`weather.py`)

Filters based on weather conditions using an ID file:

```bash
python weather.py
```

**Default paths in script:**
- Input: `filtered/`
- ID file: `sunny_weather.txt`
- Output: `sunny_filtered_files/`

- Requires `sunny_weather.txt` file with allowed file IDs
- Copies matching files to `sunny_filtered_files/` directory
- Each line in the ID file should contain one file ID (without extension)

### Step 5: Trajectory Displacement Filter (`more20m.py`)

Keeps only trajectories with significant displacement:

```bash
python more20m.py
```

**Default paths in script:**
- Input: `sunny_filtered_files/`
- Output: `final_filtered_files/`

- Keeps frames where |last_x - first_x| ≥ 20 meters
- Processes files from `sunny_filtered_files/`
- Output: `final_filtered_files/` directory

## Input Format

The script expects JSONL files where each line contains a JSON object with frame data:

```json
{"0": {"trajectory": [[x1,y1,z1], [x2,y2,z2], ...], "vEgo": 12.5, ...}}
{"1": {"trajectory": [[x1,y1,z1], [x2,y2,z2], ...], "vEgo": 12.3, ...}}
```

## Customization Options

### Path Configuration

To customize input/output directories, edit the main section of each script:

**outlier.py:**
```python
if __name__ == "__main__":
    INPUT_DIRECTORY = "/share1/rohit.pawar/nusc/CoVLA/states"  # Change this
    OUTPUT_DIRECTORY = "filtered"                              # Change this
    process_jsonl_files(INPUT_DIRECTORY, OUTPUT_DIRECTORY, workers=8)
```

**noneg.py:**
```python
if __name__ == "__main__":
    FILTERED_DIR = "filtered"  # Change this path
    clean_negative_x(FILTERED_DIR)
```

**removedec.py:**
```python
if __name__ == "__main__":
    INPUT_DIRECTORY = "filtered"   # Change this path
    TOLERANCE = 1e-6               # Adjust tolerance if needed
    remove_decreasing_x(INPUT_DIRECTORY, tolerance=TOLERANCE)
```

**weather.py:**
```python
# At the bottom of the script
FILTERED_DATA_DIRECTORY = "filtered"           # Change this
ID_FILE_NAME = "sunny_weather.txt"             # Change this
DESTINATION_DIRECTORY = "sunny_filtered_files" # Change this
```

**more20m.py:**
```python
# At the bottom of the script
SOURCE_DIRECTORY = "sunny_filtered_files"      # Change this
DESTINATION_DIRECTORY = "final_filtered_files" # Change this
```

### Adjusting Worker Count (outlier.py)

To change the number of parallel workers:

```python
process_jsonl_files(INPUT_DIRECTORY, OUTPUT_DIRECTORY, workers=4)  # Use 4 workers
```

### Tolerance Setting (removedec.py)

Adjust tolerance for numerical noise in x-coordinate checking:

```python
TOLERANCE = 1e-6  # Default value
```

### Displacement Threshold (more20m.py)

Change the minimum trajectory displacement requirement:

```python
if abs(last_x - first_x) >= 20:  # Change 20 to desired threshold
```

### Weather ID File (weather.py)

Create `sunny_weather.txt` with one file ID per line:
```
file_001
file_045
file_123
```

## Performance

- Uses multiprocessing for parallel file processing
- Memory efficient - processes files line by line
- Uses orjson for faster JSON operations
- Handles malformed lines gracefully

## Example Output

```
Found 1000 files in '/input/path'.
Using 8 parallel workers...
[100/1000] Processed files... Scanned: 50000, Written: 12500
[200/1000] Processed files... Scanned: 100000, Written: 25000
...

--- Summary ---
Total files processed: 1000
Total frames scanned: 500000
Total frames written: 125000
Filtered files saved to 'filtered'
```

## Error Handling

The script:
- Skips empty lines
- Handles malformed JSON gracefully
- Continues processing even if individual files fail
- Reports progress and statistics