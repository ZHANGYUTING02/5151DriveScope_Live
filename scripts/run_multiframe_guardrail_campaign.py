#!/usr/bin/env python3
"""Deterministic image-plane tracking/trajectory campaign without model inference."""
import csv
import json
import time
import uuid
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "worker"))
import server as worker

OUT = ROOT / "artifacts" / "multiframe_guardrail_campaign"
OUT.mkdir(parents=True, exist_ok=True)
rows = []
for run_number in range(1, 11):
    run_id = f"MF-{run_number:03d}-{uuid.uuid4().hex[:8]}"
    tracks = {}
    next_track = [1]
    for frame, x in enumerate([100.0, 110.0, 120.0]):
        item = {"label": "car", "bbox": [x - 10, 90, x + 10, 110]}
        worker.attach_tracks([item], frame, tracks, next_track)
    tracking = worker.track_summary(tracks, False)
    trajectory = worker.trajectory_summary(tracks, False)
    rows.append({
        "run_id": run_id,
        "date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "frames": 3,
        "model_version": "deterministic-mock-centroid-v1",
        "tracking_status": tracking["status"],
        "tracking_observations": tracking["tracks"][0]["observations"],
        "trajectory_status": trajectory["status"],
        "trajectory_method": trajectory["predictions"][0]["method"],
        "predicted_center": trajectory["predictions"][0]["projectedCenter"],
        "limitation": "Image-plane trajectory only; no physical speed or collision probability.",
    })
with (OUT / "raw.csv").open("w", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
summary = {
    "runCount": len(rows),
    "uniqueRunIds": len({row["run_id"] for row in rows}),
    "framesPerRun": 3,
    "trackingStatusCounts": dict(Counter(row["tracking_status"] for row in rows)),
    "trajectoryStatusCounts": dict(Counter(row["trajectory_status"] for row in rows)),
    "modelVersions": sorted({row["model_version"] for row in rows}),
    "predictedCenters": sorted({tuple(row["predicted_center"]) for row in rows}),
    "limitation": rows[0]["limitation"],
}
(OUT / "summary.json").write_text(json.dumps(summary, indent=2))
print(OUT / "raw.csv")

