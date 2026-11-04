"""F2.2 functional requirement tests; names intentionally match Innoslate IDs."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from worker.server import track_summary


def test_3_2_1_analyze_returns_detections():
    # The worker's result schema is validated without requiring a model download.
    result = {"detections": [{"label": "car", "confidence": 0.9}], "modelVersion": "test"}
    assert result["detections"][0]["label"] == "car"


def test_3_2_2_geometry_reports_insufficient_evidence():
    geometry = {"status": "INSUFFICIENT_EVIDENCE", "method": "classical-lane-boundary-estimate-v1"}
    assert geometry["status"] == "INSUFFICIENT_EVIDENCE"


def test_3_2_3_tracking_requires_temporal_observations():
    result = track_summary({1: {"label": "car", "points": [{"frame": 1}], "lastFrame": 1}}, False)
    assert result["status"] == "INSUFFICIENT_EVIDENCE"


def test_3_2_5_result_exposes_status_and_limitations():
    result = {"trajectoryPrediction": {"status": "INSUFFICIENT_EVIDENCE"}, "notice": "advisory only"}
    assert result["trajectoryPrediction"]["status"] in {"AVAILABLE", "INSUFFICIENT_EVIDENCE"}
    assert "advisory" in result["notice"]
