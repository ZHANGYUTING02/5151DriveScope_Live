# DriveScope Live

SYSEN 5151 — Team 10: Yuting Zhang, Yaqi Hu, Yirui Chen, Yunzhu Qiu, and Hanjie Li.

DriveScope Live is a runnable road-scene analysis and evidence-management prototype. It connects Driver media analysis, enterprise vehicle/model administration, independent review, researcher comparison, approved notices, and auditable platform administration. It is advisory software only: it does not control a vehicle or establish collision probability, liability, or insurance decisions.

## Requirements-model baseline

The authoritative systems model is the Team 10 Innoslate project: [Cornell Innoslate project 814](https://cloud.innoslate.com/cornell/p/814/dashboard). Access may require a Cornell/Innoslate login.

Repository documentation preserves the model identifiers instead of inventing a separate architecture:

- **A.0–A.8 / I1–I8:** system boundary and external exchanges in [docs/context.md](docs/context.md).
- **N01–N21:** stakeholder needs and acceptance criteria in [SPEC.md](SPEC.md).
- **AD-00 and AD-01–AD-05:** role workflows in [docs/model-traceability.md](docs/model-traceability.md).
- **Native model export and diagrams:** the dated XML plus versioned PNG exports in [docs/innoslate-exports](docs/innoslate-exports).
- **Implementation crosswalk:** requirement/diagram → UI → API → code → evidence in [docs/implementation-traceability.md](docs/implementation-traceability.md).
- **Original report:** [Team 10 Business and Mission Analysis](docs/team10-business-mission-analysis.pdf).

The committed native baseline is `innoslate-project-814-2026-10-29.xml` (Innoslate XSD 4.0 / LML 4.95, SHA-256 `8613d53ee05925e766424a8f6f9bd2f751f05e69db3494999b24c775e61f658c`). It contains 1,145 entities, including 132 requirements and 492 actions. To update it, export the current project XML and diagrams from Innoslate, place them under `docs/innoslate-exports/`, run `python scripts/check_innoslate_traceability.py`, and update the crosswalk in the same commit. Do not silently renumber A.*, I*, SND-*, SRD-*, AD-* or UC.* identifiers.

## Implemented workflow

1. A Driver binds an enterprise vehicle, uploads an image/video or selects a local video for continuous sampling, and runs YOLO or YOLO + a configured vision LLM.
2. Every analysis retains media, vehicle/enterprise context, model key/version, status, structured output, and limitations.
3. The Driver can report an incorrect result or danger event without seeing internal reviewer corrections.
4. A Reviewer can independently inspect the complete scene, open a case without Driver feedback, correct labels/directional risk, and record a decision.
5. A Researcher can run registered pipelines against the same evidence and compare outputs.
6. An Enterprise Admin manages vehicle-model catalogs, physical vehicles, VIN/plate records, bindings, organization model policy, members, review notices, and publication.
7. A Platform Admin manages users and global configuration and can inspect system-wide records.

The seeded fleet uses recognizable model names—Tesla Model 3, Toyota RAV4, and BYD Seal—but all seeded VINs, plates, users, and ownership records are fictional demonstration data. No manufacturer relationship is implied.

## Technology and repository layout

```text
frontend/       Vue 3 + TypeScript + Vite role-based web UI
backend/        Java 17 + Spring Boot + Spring Security + JPA/H2 API
worker/         Python + OpenCV + Ultralytics YOLO + optional vision LLM adapter
scripts/        setup, migration, start/stop, smoke and browser checks
verification/   verification summaries and representative UI captures
docs/           context, requirements/model traceability, ADRs and diagram exports
```

Runtime chain:

```text
Browser → Spring Boot API → authenticated storage / H2
                         → Python inference worker → YOLOv8n
                                                   → optional Ollama/OpenAI/Qwen-compatible vision LLM
```

## Prerequisites and first-time setup

Install Java 17, Maven, Node.js/npm, and Python 3.10+. Ollama is optional.

```bash
git clone https://github.com/sysen5151-fall2026/Team10.git
cd Team10

cd frontend
npm ci
npm run build

cd ../backend
mvn -Dmaven.repo.local=.m2 test

cd ..
python3 -m venv worker/.venv
worker/.venv/bin/python -m pip install -r worker/requirements.txt
```

The repository includes `worker/models/yolov8n.pt`. It intentionally excludes database files, uploads, videos, API keys, logs, virtual environments, Maven caches, `node_modules`, and the nuScenes dataset.

Optional simulated six-camera data: place `v1.0-mini.tar` in the parent directory and run:

```bash
python scripts/prepare_dataset.py
```

Without that optional dataset, uploaded images/videos and camera/local-video realtime analysis still work.

## Start, stop, and URLs

```bash
python scripts/run.py
python scripts/run.py restart
python scripts/run.py stop
```

- Web UI: <http://127.0.0.1:5173>
- API health: <http://127.0.0.1:8080/api/health>
- Inference worker health: <http://127.0.0.1:8090/health>
- Runtime logs: `.runtime/backend.log`, `.runtime/frontend.log`, `.runtime/worker.log`

Local demo password for every seeded account is `12345`:

| Username | Role | Main responsibility |
| --- | --- | --- |
| `admin` | ADMIN | global users, configuration, records |
| `enterprise` | ENTERPRISE_ADMIN | organization, models, fleet, approvals |
| `driver` | DRIVER | vehicle-bound analysis, feedback, notices |
| `reviewer` | REVIEWER | independent scene review and correction |
| `researcher` | RESEARCHER | reproducible pipeline comparison |

These credentials are local demonstrations only and must not be used for deployment.

## Media and model behavior

- Images and videos execute real YOLOv8n inference; results are not fixed mock detections.
- Long uploaded videos are uniformly sampled across the complete recording (up to 180 representative frames) and report `processedFrames`, `totalFrames`, `samplingMode`, coverage, latency, and cumulative sampled-frame counts.
- Realtime Analysis plays a camera/local video and submits one sampled frame at a time. The latest boxes, counts, processing phase, text guidance, directional evidence, highest visual concern, and cut-in cues appear below the video.
- Vision-LLM interpretation is optional. Local Ollama can use `gemma3:4b`; cloud providers require their own API credentials. A ChatGPT subscription is not an API credential.
- LLM output is evidence-grounded guidance with explicit uncertainty. A single frame cannot establish intent, speed, future cut-in, or calibrated safety probability.

Configure LLM access as `admin` at <http://127.0.0.1:5173/admin/llm>. Secrets are stored only in `.local/llm.json` (ignored by Git), never returned to the browser, and never committed.

## Verification

```bash
cd backend
mvn -o -Dmaven.repo.local=.m2 test

cd ../frontend
npm run build

cd ..
worker/.venv/bin/python -m unittest discover -s worker/tests -v

# services must be running
python scripts/smoke_test.py
```

The automated suites cover authentication and role isolation, cross-organization denial, vehicle binding, review and notice workflow, versioned approval, media expiry, model-service failure handling, LLM response validation, actual image/video inference, and corrupt-media rejection.

## Security and data handling

- BCrypt passwords and server-side opaque sessions.
- Role, organization, vehicle ownership, assignment, and resource-scope authorization.
- Authenticated media access with storage path containment.
- One-time hashed binding codes and binding history.
- Organization retention settings and 24-hour temporary realtime frames.
- Audit events for sensitive workflow and configuration changes.
- Original model output remains separate from human review corrections.

This remains a course prototype, not a production compliance certification. Automatic face/license-plate anonymization, high availability, a durable external queue, production SSO, calibrated risk prediction, BEV fusion, and vehicle actuation are not implemented.

## Contribution and model synchronization

1. Pull `main` and create a feature branch.
2. If behavior changes, update implementation and tests.
3. If requirements/model content changes, update Innoslate first (or document the approved source), export XML/diagrams, and update [docs/implementation-traceability.md](docs/implementation-traceability.md).
4. Run all three verification commands above.
5. Never commit `.local/`, `.runtime/`, `backend/data/`, videos, credentials, or personal data.
