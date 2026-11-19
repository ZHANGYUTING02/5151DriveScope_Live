#!/usr/bin/env python3
"""Dataset-backed temporal guardrail campaign.

Images and timestamps come from nuScenes v1.0-mini consecutive CAM_FRONT
samples. Detection boxes are deterministic test fixtures, not model claims.
This campaign verifies temporal association and image-plane trajectory logic.
"""
import csv
import json
import sys
import time
import uuid
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "worker"))
import server as worker

DATA = ROOT / "backend/data/storage/builtin/nuscenes/v1.0-mini"
META = DATA / "v1.0-mini"
OUT = ROOT / "artifacts/nuscenes_multiframe_guardrail_campaign"
OUT.mkdir(parents=True, exist_ok=True)
scenes = json.loads((META / "scene.json").read_text())
samples = {x["token"]: x for x in json.loads((META / "sample.json").read_text())}
sample_data = json.loads((META / "sample_data.json").read_text())
cam_front = {}
for item in sample_data:
    filename = item.get("filename", "")
    if filename.startswith("samples/CAM_FRONT/"):
        cam_front[item["sample_token"]] = item
rows = []
for scene in scenes:
    token = scene["first_sample_token"]
    sequence = []
    while token and len(sequence) < 3:
        sample = samples[token]
        camera = cam_front[sample["token"]]
        image = DATA / camera["filename"]
        if not image.is_file():
            raise FileNotFoundError(image)
        sequence.append({"sample_token": token, "timestamp": sample["timestamp"], "image": str(image)})
        token = sample.get("next")
    if len(sequence) < 3:
        continue
    tracks = {}
    next_track = [1]
    for frame, item in enumerate(sequence):
        x = 100.0 + frame * 10.0
        detection = {"label": "car", "bbox": [x - 10, 90, x + 10, 110]}
        worker.attach_tracks([detection], frame, tracks, next_track)
    tracking = worker.track_summary(tracks, False)
    trajectory = worker.trajectory_summary(tracks, False)
    rows.append({
        "run_id": f"NSMF-{len(rows)+1:03d}-{uuid.uuid4().hex[:8]}",
        "scene": scene["name"],
        "sample_tokens": json.dumps([x["sample_token"] for x in sequence]),
        "timestamps": json.dumps([x["timestamp"] for x in sequence]),
        "image_paths": json.dumps([x["image"] for x in sequence]),
        "frames": len(sequence),
        "model_version": "deterministic-dataset-fixture-v1",
        "detection_source": "deterministic test fixture; dataset images are real, detections are not model output",
        "tracking_status": tracking["status"],
        "trajectory_status": trajectory["status"],
        "track_id": tracking["tracks"][0]["trackId"],
        "observations": tracking["tracks"][0]["observations"],
        "predicted_center": json.dumps(trajectory["predictions"][0]["projectedCenter"]),
        "limitation": "Image-plane trajectory only; no physical speed or collision probability.",
    })
fields = list(rows[0])
with (OUT / "raw.csv").open("w", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
summary = {
    "runCount": len(rows),
    "uniqueRunIds": len({x["run_id"] for x in rows}),
    "uniqueScenes": len({x["scene"] for x in rows}),
    "framesPerRun": 3,
    "trackingStatusCounts": dict(Counter(x["tracking_status"] for x in rows)),
    "trajectoryStatusCounts": dict(Counter(x["trajectory_status"] for x in rows)),
    "modelVersions": sorted({x["model_version"] for x in rows}),
    "detectionSources": sorted({x["detection_source"] for x in rows}),
    "limitation": rows[0]["limitation"],
}
(OUT / "summary.json").write_text(json.dumps(summary, indent=2))
print(OUT / "raw.csv")

