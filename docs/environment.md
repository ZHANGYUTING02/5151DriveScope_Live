# Environment and Toolchain

Recorded: 2026-09-17; documentation baseline updated 2026-09-20. Versions below are historical observations of the development machine, not tool choices confirmed by the Team 10 report.
The Chapter 1 entry point uses JDK 17 with no application dependencies; the full project toolchain is listed below.

## Languages, build tools and runtimes

| Area | Tool / version | Runtime or purpose | Evidence / status |
| --- | --- | --- | --- |
| Application backend | Java 17; installed JDK 17.0.12 | Oracle Java HotSpot JVM 17.0.12; Spring Boot 3.3.5 | `java -version`; sibling backend `pom.xml` |
| Backend build | Apache Maven 3.9.11 | Maven build, JUnit/Spring integration tests, Spring Boot launcher | `mvn -version`; project-local `.m2` dependency cache |
| Browser application | TypeScript 5.7.2; Vue 3.5.13; Vue Router 4.5.0 | JavaScript runs in the user's browser | Frontend `package.json` |
| Frontend runtime/build | Node.js 24.15.0; npm 11.12.1; Vite 6.4.3; vue-tsc 2.2.0; Vue plugin 5.2.1 | Node runs the development/build tools; it is not the production browser runtime | Local version commands and `package.json` |
| Perception worker | Python 3.10.15 | Project `worker/.venv`, a separate local HTTP worker | Worker interpreter queried directly |
| Local orchestration scripts | Python 3.13.1 observed | `scripts/run.py`, local setup/verification scripts | Shell `python --version`; distinct from worker Python |
| Development OS | macOS 15.6.1, Apple ARM64 | Current local deployment; other team machines unverified | Runtime platform output |
| Browser checked | Google Chrome 152.0.7977.85 | User interface and browser test target | Installed application metadata |
| Persistence | H2 2.2.224 and local filesystem | Embedded/file-based relational store and media/result files | Resolved backend dependency and datasource configuration |
| Version control | Git 2.39.5 (Apple Git-154) | Local version-control tooling | `git --version`; GitHub destination: ZHANGYUTING02/5151DriveScope_Live; CI not configured |

## Model runner and models

| Purpose | Runner | Model | Hosting |
| --- | --- | --- | --- |
| Object detection | Ultralytics 8.4.155 / PyTorch 2.8.0, CPU | YOLOv8n | Local |
| Scene explanation | Python HTTP adapter | Doubao / Volcano Ark in the earlier local proposal; report selects no provider/model ID | Hosted, optional, not configured |

## Team and development-tool record

Available editors: Visual Studio Code 1.136.1 and IntelliJ IDEA 2025.2.1.
The [Team 10 report](team10-business-mission-analysis.pdf), p. 1, confirms the five authors below. It does not specify individual editors, AI assistants, runtime versions, or a selected hosted model ID. Codex was used for the repository scaffold and this documentation update. The local toolchain observations above are retained separately from the report baseline.

| Team member | Editor / version in report | AI assistant / model in report | Report evidence |
| --- | --- | --- | --- |
| Yuting Zhang | Not specified | Not specified | Author listed on p. 1 |
| Yaqi Hu | Not specified | Not specified | Author listed on p. 1 |
| Yirui Chen | Not specified | Not specified | Author listed on p. 1 |
| Yunzhu Qiu | Not specified | Not specified | Author listed on p. 1 |
| Hanjie Li | Not specified | Not specified | Author listed on p. 1 |
