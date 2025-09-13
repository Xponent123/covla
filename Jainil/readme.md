# CoVLA Dataset Preprocessing Pipeline

End‑to‑end, reproducible preprocessing for the CoVLA (Continuous Vision‑Language Actions) dataset. The pipeline ingests raw `.jsonl` state files and applies four sequential transformations:

1. Frame & trajectory temporal downsampling (`dtchange.py`)
2. Removal of frames containing any negative X trajectory points (`filter_trajectory.py`)
3. Monotonic (non‑decreasing) X constraint within each trajectory (`filter_increasing_x.py`)
4. Minimum trajectory distance filtering (`filter_distance.py`)

The final curated dataset (ready for model training) is written to `states_distance/`.

---

## 🔁 Processing Flow (High Level)

```
Raw CoVLA jsonl files
	│
	▼
dtchange.py  (downsample frames + trajectory points)
	│  outputs: states/
	▼
filter_trajectory.py  (drop frames with any x < 0)
	│  outputs: states_after_removed_neg/ + frame_counts.json + output.txt
	▼
filter_increasing_x.py  (enforce monotonic x within each trajectory)
	│  outputs: states_increasing_x/ + frames_increasing_x.json + output_incre.txt
	▼
filter_distance.py  (enforce total 2D path length ≥ DISTANCE_CHECK)
	│  outputs: states_distance/ + output_dist.txt
	▼
   Final processed dataset
```

---

## 🧪 Key Guarantees After Completion
By the time data reaches `states_distance/` each retained frame satisfies:

* Frame index originally in [9, 519] (inclusive) and every other frame selected (effective dt doubled from 0.05s → 0.1s).
* Trajectory point sequence downsampled by a factor of 2 (every alternate original point kept).
* All trajectory points have non‑negative X.
* X is monotonically non‑decreasing (allowing for a small tolerance, configurable).
* Total 2D path length across trajectory points ≥ configured distance threshold.

---

## 📁 Directory / Artifact Overview

| Path | Produced By | Purpose |
|------|-------------|---------|
| `states/` | dtchange.py | Downsampled frames & trajectories |
| `states_after_removed_neg/` | filter_trajectory.py | Frames with all X ≥ 0 |
| `states_increasing_x/` | filter_increasing_x.py | Frames with monotonic X trajectories |
| `states_distance/` | filter_distance.py | Final fully filtered dataset |
| `frame_counts.json` | filter_trajectory.py | Per‑file frame counts after negative X removal |
| `frames_increasing_x.json` | filter_increasing_x.py | Per‑file frame counts after monotonic X filtering |
| `output.txt` | filter_trajectory.py | Aggregate frame count after step 2 |
| `output_incre.txt` | filter_increasing_x.py | Aggregate frame count after step 3 |
| `output_dist.txt` | filter_distance.py | Final aggregate frame count |

---

## 🧷 Input File Format (Assumed)
Each line in a raw `.jsonl` file contains a single JSON object: `{ "<frame_index>": { ... frame data ... } }` where the inner object contains at minimum a `trajectory` field:

```
{
  "42": {
    "trajectory": [ [x0, y0, z0], [x1, y1, z1], ... ],
    "trajectory_count": 60,
    ... (other metadata fields) ...
  }
}
```

The scripts preserve any additional metadata fields present.

---

## ⚙️ Configuration Summary

| Script | Variable | Meaning | Default in repo |
|--------|----------|---------|-----------------|
| dtchange.py | `INPUT_DIR` | Raw dataset directory | (set to your raw path) |
| dtchange.py | `OUTPUT_DIR` | Output for downsampled frames | `./states/` (absolute in script) |
| filter_trajectory.py | `INPUT_DIR` | Previous step output | `./states/` |
| filter_trajectory.py | `OUTPUT_DIR_FILTERED` | Output directory | `./states_after_removed_neg/` |
| filter_increasing_x.py | `TOLERANCE` | Allowed backward drift in X | `0.1` |
| filter_distance.py | `DISTANCE_CHECK` | Minimum 2D path length | `20.0` |

> Adjust these in the scripts before running if your paths / thresholds differ. For reproducibility, **record any non‑default values** in a separate experiment log or extend this README.

---


## 🚀 Running the Pipeline

Run each step sequentially. (You can wrap this in a shell script or Makefile for automation.)

```bash
# 1. Temporal + trajectory downsampling
python dtchange.py

# 2. Remove frames with any negative X
python filter_trajectory.py

# 3. Enforce intra‑trajectory monotonic X
python filter_increasing_x.py

# 4. Enforce minimum path length
python filter_distance.py
```

After each script finishes, verify the reported counts before proceeding.

---

## ✅ Validation Checklist After Each Step

| Step | Quick Sanity Checks |
|------|---------------------|
| 1 | Frame indices only odd/even sequence starting at 9; reduced trajectory length equals original_length/2 (approx) |
| 2 | No frame contains any trajectory point with x < 0 |
| 3 | For every kept frame, `x[i+1] >= x[i] - TOLERANCE` |
| 4 | Each kept frame's summed 2D length ≥ `DISTANCE_CHECK` |

You can spot‑check with a small Python snippet:

```python
import json, random, glob
sample_file = random.choice(glob.glob('states_distance/*.jsonl'))
with open(sample_file) as f:
    for _ in range(3):
	line = json.loads(next(f))
	frame, data = list(line.items())[0]
	traj = data['trajectory']
	# Assertions
	assert all(p[0] >= 0 for p in traj)
	assert all(traj[i+1][0] + 1e-9 >= traj[i][0] - 0.1 for i in range(len(traj)-1))
```

---

## 📊 Frame Count Tracking (Fill These In)

| Stage | Frames | Source File |
|-------|--------|-------------|
| Initial Raw | 2,560,000 | (raw source) |
| After Negative Filter | 2402853 | `output.txt` |
| After Increasing‑X Filter | 2364331 | `output_incre.txt` |
| Final After Distance Filter | 1602325 | `output_dist.txt` |

---

