# Operational Concept (OpsCon Narrative)

DriveScope Live is a multi-role road-scene perception platform for drivers, automotive enterprises, researchers, reviewers, and platform administrators. Its operational purpose is to help people inspect visual evidence from road scenes, understand perception results, and resolve questionable results through an accountable human review process. The platform provides information for human interpretation; it does not control a vehicle or replace the driver's responsibility for driving.

An automotive enterprise is represented by an Enterprise Admin and its associated Researchers and Reviewers. The Enterprise Admin registers a vehicle identifier and model, manages enterprise personnel, and provides a one-time binding credential to the intended driver. The Driver submits the vehicle identifier, enterprise name, and credential. The system verifies them before establishing the Driver–Vehicle–Enterprise relationship. When ownership changes, the Enterprise Admin ends the existing binding and issues a new credential, and the new driver initiates a new binding. A change of owner does not grant access to the previous driver's private media and analysis records.

A Driver selects a bound vehicle and supplies road images, a video, or camera input. In live mode, the platform samples camera or locally played video frames, analyzes one sample at a time, and displays the completed result with its capture time and corresponding image. Local perception identifies visible objects and presents detection labels, confidence values, and image-space bounding boxes. When an authorized administrator has configured and enabled a vision language model service, the user may also request a scene explanation based on sampled images and detection evidence. The explanation distinguishes observations, matters requiring attention, and limitations. A delayed result is associated with its sampled image rather than presented as a prediction of the current instant.

Researchers use authorized test media and a reference road-scene dataset to inspect perception behavior and examine recorded analyses. Reference scenes provide synchronized camera views and supplied annotations. Dataset annotations are identified as ground truth and kept distinct from model predictions. Researchers can contribute findings and improvement proposals when a reviewed case indicates a model or interpretation problem; such a proposal does not itself change or deploy a model.

A Driver who considers a result inaccurate reports the issue against the relevant analysis record. The report enters the associated enterprise's review workflow. A Reviewer examines the available evidence, records a conclusion, and, for a confirmed issue, may draft a notice. The Enterprise Admin approves and publishes notices affecting a vehicle model, a wider audience, or a high-risk issue. A low-risk notice for one vehicle may be published automatically only when it satisfies an explicitly enabled enterprise rule. Editing an approved draft invalidates its previous approval. The Driver can follow the review outcome and receive applicable published notices, while Researchers can provide improvement findings linked to the case.

Platform administrators manage platform accounts and enterprise setup and configure the optional model service. Each interaction is subject to authentication, role permissions, resource ownership, and enterprise scope. Stored media and analysis records retain their relevant enterprise association, and significant changes are recorded for audit. Temporary sampled media expires after its retention period and becomes inaccessible; cleanup of the files and derived outputs follows the retention process. If an input, inference service, or optional language model is unavailable or returns an invalid response, the platform displays the failure explicitly. It preserves any valid local perception output when only the optional language-model step fails rather than inventing an analysis result.

## Run

Requires JDK 17. From the repository root:

```sh
java Scaffold.java
```

The Chapter 1 entry point exits with no output.
