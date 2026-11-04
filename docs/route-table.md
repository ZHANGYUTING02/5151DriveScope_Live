# Product route table

| Product entry point | Use case | Function served | Implementation |
| --- | --- | --- | --- |
| `/app/analysis` | UC.1 Road Perception and Risk Guidance | F2.2 Analyze Perception and Trajectories | `frontend/src/views/client/Analysis.vue` → `POST /api/jobs` → worker `POST /infer` |
| `/app/realtime` | UC.1.2 Capture or Select Road Media | F2.1 Validate and Prepare Road-Scene Input | `frontend/src/views/client/Realtime.vue` → `/api/assets/upload` |

For the recording, open `/app/analysis`, upload/select a road image or video,
choose **YOLO Detection**, and start analysis. The result panel shows object
detections, tracking, candidate trajectory status, confidence-related
limitations, and the advisory-only notice.
