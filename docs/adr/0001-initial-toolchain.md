# ADR-0001: Initial Toolchain and Model Hosting

Date: 2026-09-17

Status: Proposed — implementation toolchain; Team 10 mission baseline incorporated 2026-09-20

## Context

DriveScope requires enterprise account and vehicle management, browser interaction, road-scene inference, and human review. The existing prototype separates its application service from its perception worker.

The [Team 10 report](../team10-business-mission-analysis.pdf), Sections 1.2 and 1.5, prefers an integrated evidence platform and defines external Approved Model Services without choosing a vendor or runtime. The following toolchain remains the earlier prototype proposal, not a decision approved by that report.

## Decision

Use Java 17 on the JVM with Spring Boot 3.3.5 for the application service, TypeScript 5.7.2 with Vue 3.5.13 for the browser interface, and Python 3.10.15 with Ultralytics 8.4.155 and PyTorch 2.8.0 for inference. Node.js 24.15.0 supports frontend development and builds.

Run YOLOv8n locally on CPU. Use an optional hosted vision-language model through Doubao / Volcano Ark for scene explanations. The report does not specify a hosted model ID. Local detection is a platform-controlled implementation choice; independently operated services belong to A.7 / I7 regardless of provider.

## Rationale

- Retain the existing Java authorization and workflow implementation and Python perception tooling.
- Local detection works without a cloud account and keeps images local when hosted explanation is disabled.
- Hosted explanation avoids requiring a larger vision-language model to run on the development laptop.

## Consequences

The project maintains Java, TypeScript and Python environments. Hosted explanation requires network access, provider credentials, image transfer and usage charges. If it fails, local detection results remain available.

## Evidence that would change the decision

Revisit the choice during the Week 12 trade study using:

- Measured latency, throughput and memory usage on representative images and video frames.
- Detection and explanation quality, including unsupported claims and invalid responses.
- Hosted-service reliability and cost per analysis session.
- Restrictions on transferring road images to an external provider.
- Evidence that a local vision-language model meets quality and latency needs on available hardware.
- Integration defects and maintenance effort caused by the language split.
