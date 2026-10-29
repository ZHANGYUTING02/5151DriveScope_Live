# SPEC.md

Source: [Team 10 Business and Mission Analysis](docs/team10-business-mission-analysis.pdf), Sections 1.1.3, 1.4, 1.6 and 1.7.8. These are preliminary prototype targets, not achieved results or production guarantees.

## Needs and Acceptance Criteria

The N01–N21 identifiers follow Tables 5 and 6 (pp. 21–24). The repository now contains a runnable prototype, but the stated sample sizes and stakeholder evaluations are **acceptance targets, not automatically proven by implementation**. See [implementation traceability](docs/implementation-traceability.md).

| Need ID | Stakeholder | Need | Proposed criterion | Validation method |
| --- | --- | --- | --- | --- |
| N01 | Sponsor / Acquiring Team | Demonstrate an integrated mission | At least 18 of 20 valid end-to-end episodes | Run predefined scenarios through presentation and authorized evidence retrieval |
| N02 | Platform Owner / Software Company | Establish operational value and continuation | At least 3 of 4 sponsor/enterprise representatives recognize value and a plausible continuation path | Structured post-demo interviews with a common rubric |
| N03 | Driver / Personal User | Understand results, limitations and follow-up | At least 4 of 5 users correctly explain all three | Interpret predefined outputs using a common rubric |
| N04 | Automotive Enterprise | Retrieve correctly attributed evidence | 20 of 20 seeded records correctly associated with enterprise and vehicle | Retrieve multi-vehicle records against known reference data |
| N05 | Fleet Operator / Mobility Service Provider | Identify recurring vehicle issues | All predefined recurring patterns identified | Compare seeded fleet trends with the reference set |
| N06 | Vehicle Service / Maintenance Organization | Obtain evidence for diagnosis | 4 of 5 cases contain sufficient technical context | Maintenance personnel assess representative escalation cases |
| N07 | Reviewer | Preserve independent assessment | 5 of 5 review tasks support a documented decision | Complete five tasks including an insufficient-evidence case |
| N08 | Researcher / Tester | Reproduce and compare model behavior | 3 of 3 experiments reproduced within declared tolerance | Another member repeats documented configurations |
| N09 | Platform Administrator | Control configuration with accountability | 10 of 10 changes have attributable audit records | Verify user, action, timestamp and outcome |
| N10 | Service Maintainer / DevOps Team | Recover without breaking evidence identity | 3 of 3 injected service failures recovered with request identity preserved | Restore service and reconcile records |
| N11 | Cybersecurity Team | Protect access and evidence integrity | Zero accepted unauthorized access or tampering attempts in the defined suite | Approved negative-access, credential and integrity tests |
| N12 | Data and Model Provider | Preserve provenance and permitted use | 100% of pilot resources have verified source, version and permitted-use records | Review every external dataset, model and service |
| N13 | Cloud / Infrastructure Provider | Support continuity within resource limits | Pilot scenarios meet agreed availability and resource limits; numeric limits not supplied | Record availability, storage, latency and resource failures under workloads |
| N14 | People Represented in Road-Scene Media | Prevent unauthorized exposure | Zero unauthorized protected-media disclosures in the negative-access suite | Attempt unassigned, cross-enterprise and research retrievals |
| N15 | Data Custodian / Privacy Officer | Control evidence disposition | 100% of test records have retention or disposition state | Rehearse archival, export, retention and deletion; reconcile inventory |
| N16 | Legal / Compliance Function | Govern resource and workflow use | 100% of identified pilot items reviewed for applicable conditions | Document review of data, models, claims and services |
| N17 | Transportation / Vehicle-Safety Regulators | Preserve the advisory non-control scope | All tested demonstrations preserve the declared non-control role | Inspect interface wording, outputs and documentation |
| N18 | Government Transportation Agencies / Road Authorities | Govern public roadway information use | 100% of public/external transportation sources have documented approved conditions | Review declared usage conditions per source |
| N19 | Investors / Funding Stakeholders | Establish differentiation and continuation rationale | At least 3 of 4 reviewers identify a credible rationale | Structured review of value, operating assumptions and adoption path |
| N20 | Enterprise Customer Support | Route issues to the responsible function | At least 9 of 10 test cases routed correctly | Evaluate predefined escalation scenarios |
| N21 | Transition Owner | Close or transfer responsibilities at retirement | 100% of transition tasks and obsolete access resolved | Rehearse task closure/transfer and verify retired credentials fail |

An N01 success requires correct vehicle/request association, an understandable result, stored evidence and model context, authorized retrieval of the same record, and completion of the intended follow-up without reconstructing missing information. Classify failures by input quality, association, perception, storage/retrieval, permissions, enterprise linkage, or follow-up. Negative cases are evaluated separately from the 20 valid episodes.

### Required exception and responsibility checks

- Stop unauthorized vehicle or evidence access before normal processing.
- Reject unsupported/corrupted media and identify inadequate scene or temporal evidence.
- Show unavailable, failed, or pending service states explicitly; do not fabricate normal results.
- Mark the episode incomplete when persistence fails, even if an analytical output can be displayed.
- Preserve original model results separately from human review; support an insufficient-evidence decision.
- Route final enterprise notices through enterprise approval/publication and candidate models through controlled evaluation/release.

## Data Contract

The report establishes a logical evidence contract. Detailed endpoints, field names, serialization, storage schema, retention durations, and size limits remain implementation decisions; no finalized wire contract is supplied.

| Evidence object | Required continuity / context |
| --- | --- |
| Analysis request | Common analysis identity, authorized user, selected vehicle, enterprise association and request/scene context |
| Original media | Relationship to the request, available acquisition metadata, provenance and permitted use |
| Analysis result | Original perception output, applicable risk interpretation, model identity/version, configuration, limitations and processing status |
| Review task / decision | Assigned evidence, originating analysis, separate human decision, rationale and review history |
| Experiment / candidate | Approved sample provenance, model versions, configuration, declared comparison baseline and metrics; candidate release status |
| Administrative / disposition record | Attributable change and outcome, access scope, retention/archive/export/deletion state |

## Model Response Contract

Approved services return structured results, model identity, confidence information and service status (I7). The platform validates those results and associates them with the originating analysis before reuse. Versioned context must support later review and repeatable experiments.

Detection evidence must precede risk interpretation. Tracking and trajectory conclusions require adequate temporal evidence. Uncertainty and limitations remain visible; confidence is not a calibrated probability of safety without separate evidence. Unavailable services, invalid responses, and insufficient evidence must remain distinguishable from successful analysis.

The report does not choose a provider/model ID, JSON Schema, numeric confidence thresholds, or latency limits. Those values must be defined and verified for the prototype before executing the relevant acceptance scenarios.
