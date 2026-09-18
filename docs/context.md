# System Context and Boundary Inventory

Status: proposed context, pending Innoslate modeling.

“Inbound” means external entity → DriveScope Live. “Outbound” means DriveScope Live → external entity. This is the inventory for later Chapter 7 interface-contract work, not a completed endpoint/schema contract.

## Every external entity on the context diagram

The inventory includes all five human actors and all three external systems. People are identified explicitly rather than being misrepresented as software systems.

| Model ID | Exact model element name | Kind | Boundary element | Crossing IDs |
| --- | --- | --- | --- | --- |
| EXT-01 | Driver | Human actor | BE-01 — Driver Interface | F-01, F-02 |
| EXT-02 | Enterprise Admin | Human actor | BE-02 — Enterprise Administration Console | F-03, F-04 |
| EXT-03 | Researcher | Human actor | BE-03 — Research Workbench | F-05, F-06 |
| EXT-04 | Reviewer | Human actor | BE-04 — Review Console | F-07, F-08 |
| EXT-05 | Platform Administrator | Human actor | BE-05 — Platform Administration Console | F-09, F-10 |
| EXT-06 | Road Scene Capture System | External source system | BE-06 — Road Scene Data Source | F-11, F-12 |
| EXT-07 | Reference Dataset Provider | External source system | BE-07 — Reference Dataset Source | F-13 |
| EXT-08 | Hosted Vision Language Model Service | External processing system | BE-08 — Vision Language Model Service | F-14, F-15 |

## What crosses, in which direction, and in what form

HTTP below describes the existing local prototype; hosted model calls use HTTPS. Browser screens are human-facing presentations of the transferred data, not a new external software system.

| Flow ID | External entity | Boundary element | Direction | What crosses | Form / mechanism |
| --- | --- | --- | --- | --- | --- |
| F-01 | EXT-01 | BE-01 | Inbound | Login details, vehicle-binding submission, analysis selections, and issue reports | Browser form actions; authenticated HTTP JSON for application requests |
| F-02 | EXT-01 | BE-01 | Outbound | Binding status, permitted analysis results, review status, notices and explicit errors | HTTP JSON rendered as text, tables and image overlays in the browser |
| F-03 | EXT-02 | BE-02 | Inbound | Vehicle/model registration, membership changes, transfer reason, retention/automatic-publication settings, approval and publication decisions | Authenticated HTTP JSON from the enterprise console |
| F-04 | EXT-02 | BE-02 | Outbound | Enterprise vehicle/member records, one-time binding credential, review/notice state and audit results | HTTP JSON and browser views; credential shown for controlled delivery to the driver |
| F-05 | EXT-03 | BE-03 | Inbound | Dataset/frame selection, authorized analysis requests and research findings | Authenticated HTTP requests, query/path selections and JSON |
| F-06 | EXT-03 | BE-03 | Outbound | Reference scenes and annotations, authorized media/results, model identifiers and feedback status | HTTP JSON, authenticated JPEG responses and browser visualizations |
| F-07 | EXT-04 | BE-04 | Inbound | Review conclusions, draft content, intended notice audience/risk, draft edits and submission | Authenticated HTTP JSON from the review console |
| F-08 | EXT-04 | BE-04 | Outbound | Enterprise-scoped cases, available evidence, prior results and draft/approval status | HTTP JSON, authorized media responses and browser views |
| F-09 | EXT-05 | BE-05 | Inbound | Platform account/enterprise setup and optional hosted-service configuration, including a credential | Authenticated administrative HTTP JSON; secrets terminate at protected server-side configuration |
| F-10 | EXT-05 | BE-05 | Outbound | Account/enterprise state, audit records and sanitized model-configuration status | HTTP JSON and browser views; model-service API keys are not echoed |
| F-11 | EXT-06 | BE-06 | Inbound | Camera frames, user-selected images/videos and frame dimensions/capture association | Browser MediaStream/File input; captured JPEG frames or supported media binaries enter the backend as multipart/form-data |
| F-12 | EXT-06 | BE-06 | Outbound | Camera permission/acquisition request, start/stop capture and local-video playback controls | Browser media-device and playback API calls; no vehicle steering, braking or actuator commands |
| F-13 | EXT-07 | BE-07 | Inbound | Reference scene metadata, sensor files, calibration and supplied annotations | Offline archive/file transfer; current import uses a TAR archive, JSON metadata and sensor files, including JPEG camera images |
| F-14 | EXT-08 | BE-08 | Outbound | Selected model ID, scene-analysis prompt, sampled images, detection summary and provider authentication | HTTPS JSON request with base64 JPEG image content and authorization header |
| F-15 | EXT-08 | BE-08 | Inbound | Scene explanation, observations, concerns, limitations, usage/model metadata or service failure | HTTPS JSON response; model-produced JSON content is parsed and validated; non-success HTTP status/timeout is treated as failure |

The Reference Dataset Provider has no runtime return flow in this baseline: import success/failure is reported to the authorized operator, not sent back to the dataset provider. Outbound hosted-service calls occur only when that optional service is configured and selected. The hosted service is not yet configured.

## Top-level directories named for model boundary elements

Directory names are a deterministic lower_snake_case rendering of the exact boundary-element names, not names of frameworks, database products, or vendors. Each directory is a documentation-only placeholder at this increment.

| Boundary ID | Exact model boundary-element name | Top-level directory | Responsibility |
| --- | --- | --- | --- |
| BE-01 | Driver Interface | [`driver_interface/`](../driver_interface/) | Driver input, results, binding and issue-report interactions. |
| BE-02 | Enterprise Administration Console | [`enterprise_administration_console/`](../enterprise_administration_console/) | Enterprise-scoped vehicle, member, policy, approval and publication interactions. |
| BE-03 | Research Workbench | [`research_workbench/`](../research_workbench/) | Reference-data inspection, analysis selection and research findings. |
| BE-04 | Review Console | [`review_console/`](../review_console/) | Evidence review, conclusions and notice-draft interactions. |
| BE-05 | Platform Administration Console | [`platform_administration_console/`](../platform_administration_console/) | Platform accounts, enterprise setup and model-service configuration. |
| BE-06 | Road Scene Data Source | [`road_scene_data_source/`](../road_scene_data_source/) | Camera acquisition and locally selected road-media input; no vehicle-control output. |
| BE-07 | Reference Dataset Source | [`reference_dataset_source/`](../reference_dataset_source/) | Offline reference scene, sensor-file and annotation import. |
| BE-08 | Vision Language Model Service | [`vision_language_model_service/`](../vision_language_model_service/) | Optional hosted scene-analysis request, response and error boundary. |


## System Context Diagram

```mermaid
flowchart LR
    EXT01["EXT-01 · Driver"]
    subgraph Enterprise["Automotive Enterprise — organizational grouping"]
        EXT02["EXT-02 · Enterprise Admin"]
        EXT03["EXT-03 · Researcher"]
        EXT04["EXT-04 · Reviewer"]
    end
    EXT05["EXT-05 · Platform Administrator"]
    EXT06["EXT-06 · Road Scene Capture System"]
    EXT07["EXT-07 · Reference Dataset Provider"]
    EXT08["EXT-08 · Hosted Vision Language Model Service"]
    subgraph DS["System boundary · DriveScope Live"]
        BE01["BE-01 · Driver Interface"]
        BE02["BE-02 · Enterprise Administration Console"]
        BE03["BE-03 · Research Workbench"]
        BE04["BE-04 · Review Console"]
        BE05["BE-05 · Platform Administration Console"]
        BE06["BE-06 · Road Scene Data Source"]
        BE07["BE-07 · Reference Dataset Source"]
        BE08["BE-08 · Vision Language Model Service"]
    end
    EXT01 -->|"F-01"| BE01
    BE01 -->|"F-02"| EXT01
    EXT02 -->|"F-03"| BE02
    BE02 -->|"F-04"| EXT02
    EXT03 -->|"F-05"| BE03
    BE03 -->|"F-06"| EXT03
    EXT04 -->|"F-07"| BE04
    BE04 -->|"F-08"| EXT04
    EXT05 -->|"F-09"| BE05
    BE05 -->|"F-10"| EXT05
    EXT06 -->|"F-11"| BE06
    BE06 -->|"F-12"| EXT06
    EXT07 -->|"F-13"| BE07
    BE08 -->|"F-14"| EXT08
    EXT08 -->|"F-15"| BE08
```
