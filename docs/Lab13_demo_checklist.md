# Lab 13 — Implementation and Integration Demo

## Five-minute demo flow

1. Start the integrated product from the repository:

   ```bash
   python scripts/run.py
   ```

   Open `http://127.0.0.1:5173` and use any seeded demo account with password `12345`.

2. As `driver`, open Driver Dashboard, select the bound vehicle and upload an image or video. Show the real YOLO result: detections, confidence, model version, processing status, limitations, and advisory-only wording.

3. Open Realtime Analysis and start the local video/camera flow. Show one sampled frame being sent through the worker and the latest detections, geometry, guidance, and timing below the video.

4. Submit an incorrect-result or danger-event report. Switch to `reviewer`, open Review Workbench, inspect the original evidence, record a correction/decision, and show that the human review is stored separately from the original model output.

5. Open Research Lab as `researcher` and compare runs on the same evidence. If time remains, show the Enterprise/Admin pages and the Innoslate export under `docs/innoslate-exports/`.

## Current implementation status

| Area | Status | Evidence |
| --- | --- | --- |
| Vue frontend and Spring Boot API | Working | `frontend/`, `backend/`, production build passes |
| Real image/video YOLO inference | Working | `worker/server.py`, `worker/tests/` |
| MS2 parallel detection + geometry branch | Working prototype | `modelKey=ms2-yolov8n`, timing fields in worker result |
| Driver workflow | Working | upload, vehicle binding, analysis, feedback |
| Reviewer workflow | Working | independent evidence review and correction |
| Research comparison | Working prototype | Research Lab and comparison endpoint |
| Admin/enterprise management | Working prototype | users, fleet, model policy, notices, LLM settings |
| Innoslate traceability | Working | `docs/implementation-traceability.md` and XML/PNG exports |
| Cloud vision LLM | Optional / not configured | configure locally; never expose keys during demo |
| Calibrated collision risk, actuation, automatic anonymization | Not yet built | explicitly documented prototype limitations |

## Verification commands

```bash
cd frontend && npm run build
cd ../backend && mvn -Dmaven.repo.local=.m2 test
cd .. && worker/.venv/bin/python -m unittest discover -s worker/tests -v
python scripts/check_innoslate_traceability.py
```

The demo should use local seeded accounts and local media only. Do not display `.local/`, environment variables, API credentials, or runtime logs containing secrets.
