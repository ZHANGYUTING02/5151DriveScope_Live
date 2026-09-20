# DriveScope Live

SYSEN 5151 — Team 10: Yuting Zhang, Yaqi Hu, Yirui Chen, Yunzhu Qiu, Hanjie Li.

## Operational Concept (OpsCon Narrative)

DriveScope Live is a proposed web-based road-scene analysis and evidence-management platform. Its mission is to connect understandable perception and risk information with attributable evidence, enterprise investigation, independent human review, and controlled model evaluation. This narrative follows the [Team 10 Business and Mission Analysis](docs/team10-business-mission-analysis.pdf), Sections 1.5–1.11, which supersedes the earlier project-based draft.

A Driver / Personal User starts an authorized session, selects a vehicle, supplies road-scene media, and confirms an analysis request. The platform validates access, vehicle association, and input suitability before dispatching approved analysis. It presents supported detections and, where sufficient temporal and scene evidence exists, tracking, trajectory, road-area risk, and passage guidance. A still image must not be presented as evidence of observed motion. The user can review guidance, limitations, request status, and authorized historical information.

The platform preserves a common analysis identity linking the user request, vehicle and enterprise context, original media, model identity and version, perception output, risk interpretation, and later follow-up. A successful episode includes both understandable results and retrievable evidence. If storage fails, the episode remains incomplete even if a result can be displayed. Invalid inputs, unavailable services, insufficient evidence, and authorization failures have explicit outcomes.

An Automotive Enterprise retrieves its authorized vehicle records and analytics, investigates anomalies, creates review tasks, tracks their status, receives review decisions, and publishes approved user notices. A Reviewer examines assigned original media and model context and records an independent decision and rationale, including an insufficient-evidence outcome. The human decision remains separate from the original machine result; the reviewer does not independently publish the final enterprise notice.

A Researcher accesses approved datasets, models, and reviewed problem samples, runs documented experiments, compares metrics against a declared baseline, and submits candidate model versions. A candidate is subject to subsequent validation and controlled release; submission does not deploy it. Historical records retain the model context that originally produced them.

A Platform Administrator manages users, roles, permissions, enterprises, vehicles, datasets, models, and configuration, and examines data quality, operational failures, and audit evidence. Access depends on role, enterprise, ownership, assignment, and permitted purpose. Administration governs access and configuration without replacing human review or enterprise decisions.

Enterprise investigation, review, and research are conditional follow-up workflows, not mandatory steps in every driver session. DriveScope Live provides advisory analysis and evidence management. Vehicle actuation, production autonomous-driving control, accident-liability determination, insurance pricing, and payments are outside its boundary.

## Documentation

- [Authoritative Team 10 report](docs/team10-business-mission-analysis.pdf) — original 48-page report and diagrams.
- [System context and interfaces I1–I8](docs/context.md).
- [Stakeholder needs N01–N21 and preliminary acceptance criteria](SPEC.md).
- [Behavioral model traceability and life-cycle assumptions](docs/model-traceability.md).
- [Recorded environment](docs/environment.md), [initial toolchain ADR](docs/adr/0001-initial-toolchain.md), and [prompt log](docs/prompt-log.md).

## Run

This repository contains the coursework documentation and a no-op Java scaffold. The operational capabilities and acceptance targets above are proposed, not implemented or demonstrated by this entry point.

Requires JDK 17. From the repository root:

```sh
java Scaffold.java
```

The Chapter 1 entry point exits with no output.
