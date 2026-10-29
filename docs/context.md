# System Context and Boundary Inventory

Baseline: [Team 10 Business and Mission Analysis](team10-business-mission-analysis.pdf), Section 1.5, Figure 1 (p. 16) and Table 4 (p. 18). The team-authored context is now supplied. Model and interface identifiers below preserve the report's A.0–A.8 and I1–I8 numbering.

## System of interest

**A.0 DriveScope Live Platform** owns request management, association checks, orchestration, validation of external results, evidence persistence, presentation, access control, and review history. Its boundary follows operational responsibility rather than physical deployment. Independently operated model services and data sources remain external. Physical road conditions and human decisions are outside platform control.

## External elements and information exchanges

Inbound means external element → A.0; outbound means A.0 → external element. The report defines logical information exchanges, not wire protocols or implemented API endpoints.

| Model ID | Exact external element name | Kind | Interface | Exchange | Inbound to platform | Outbound from platform |
| --- | --- | --- | --- | --- | --- | --- |
| A.1 | Driver or Personal User | Human actor | I1 | Requests / Guidance | Analysis request, user context, vehicle selection | Guidance, perception and risk information, uncertainty, request status, authorized history |
| A.2 | Automotive Enterprise | Organizational actor | I2 | Fleet Queries / Analytics | Fleet queries, vehicle and organizational information, review requests | Authorized records, analytics, issue trends, review status and decisions |
| A.3 | Researcher | Human actor | I3 | Experiments / Metrics | Experiment configuration, model selection, candidate model information | Approved data, model outputs, metrics and research feedback |
| A.4 | Reviewer | Human actor | I4 | Evidence / Decisions | Review decision, comments and interpretation | Assigned evidence, original media, model output and analysis context |
| A.5 | Platform Administrator | Human actor | I5 | Configuration / Audit | Configuration, role assignments and access-control changes | Audit records, system status, data quality and operational failures |
| A.6 | Road Media Sources | External source | I6 | Road Media + Metadata | Road-scene images or video and acquisition metadata | Media validation or acquisition status |
| A.7 | Approved Model Services | External processing service | I7 | Inference / Results | Structured inference results, model identity and service status | Approved analysis inputs and processing configuration |
| A.8 | Authorized Data Sources | External data source | I8 | Authorized Data | Approved historical, reference or evaluation data | Authorized data-retrieval requests |

I6 includes returned validation/acquisition status. I8 includes outbound authorized retrieval requests; the previous offline-only import inventory was narrower than the team model. I7 covers approved model services generally, rather than only a hosted vision-language provider. No interface sends vehicle actuation commands.

## System context diagram

This Mermaid view transcribes the report's context elements and logical exchanges. Bidirectional arrows summarize the inbound/outbound pairs in Table 4.

```mermaid
flowchart LR
    A0["A.0 DriveScope Live Platform — SOI boundary"]
    A1["A.1 Driver or Personal User"] <-->|"I1 Requests / Guidance"| A0
    A2["A.2 Automotive Enterprise"] <-->|"I2 Fleet Queries / Analytics"| A0
    A3["A.3 Researcher"] <-->|"I3 Experiments / Metrics"| A0
    A4["A.4 Reviewer"] <-->|"I4 Evidence / Decisions"| A0
    A5["A.5 Platform Administrator"] <-->|"I5 Configuration / Audit"| A0
    A6["A.6 Road Media Sources"] <-->|"I6 Road Media + Metadata"| A0
    A7["A.7 Approved Model Services"] <-->|"I7 Inference / Results"| A0
    A8["A.8 Authorized Data Sources"] <-->|"I8 Authorized Data"| A0
```

## Repository boundary directories

These boundary directories preserve the supplied model vocabulary. The runnable implementation is in `frontend/`, `backend/`, and `worker/`; console names remain repository/model labels, not additional context actors.

| Model / interface | Directory |
| --- | --- |
| A.1 / I1 | [driver_interface/](../driver_interface/) |
| A.2 / I2 | [enterprise_administration_console/](../enterprise_administration_console/) |
| A.3 / I3 | [research_workbench/](../research_workbench/) |
| A.4 / I4 | [review_console/](../review_console/) |
| A.5 / I5 | [platform_administration_console/](../platform_administration_console/) |
| A.6 / I6 | [road_media_sources/](../road_media_sources/) |
| A.7 / I7 | [approved_model_services/](../approved_model_services/) |
| A.8 / I8 | [authorized_data_sources/](../authorized_data_sources/) |

The earlier EXT-01–EXT-08, BE-01–BE-08 and F-01–F-15 labels were repository draft identifiers and are superseded by the report identifiers. The source directories were renamed from `road_scene_data_source`, `vision_language_model_service`, and `reference_dataset_source` to match A.6, A.7, and A.8 respectively.

## Boundary constraints

Weather, lighting, occlusion, viewpoints, and recording quality affect evidence but are not controlled by the platform. Identity, vehicle association, enterprise membership, model version, and permissions are managed information. Valid authentication or successful upload alone does not establish adequate analytical evidence. Wider life-cycle stakeholders in N01–N21 are not additional digital interfaces unless the model is revised.
