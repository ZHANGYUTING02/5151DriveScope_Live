# Environment and Toolchain

Recorded: 2026-09-17. Versions describe the current development machine.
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
| Scene explanation | Python HTTP adapter | Doubao / Volcano Ark; exact model ID pending | Hosted, optional, not configured |

## Editor and AI assistants

Available editors: Visual Studio Code 1.136.1 and IntelliJ IDEA 2025.2.1.
Codex was used for this scaffold. Individual team-member tool choices remain unconfirmed.

| Team member | Actual editor / version | Actual AI assistant / model | Confirmation |
| --- | --- | --- | --- |
| Yuting Zhang | TBD — member to confirm | TBD — member to confirm | Not supplied |
| Yaqi Hu | TBD — member to confirm | TBD — member to confirm | Not supplied |
| Yirui Chen | TBD — member to confirm | TBD — member to confirm | Not supplied |
| Yunzhu Qiu | TBD — member to confirm | TBD — member to confirm | Not supplied |
| Hanjie Li | TBD — member to confirm | TBD — member to confirm | Not supplied |
