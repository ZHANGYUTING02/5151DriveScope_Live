# F2.2 code-to-model traceability

Selected function: **F2.2 Analyze Perception and Trajectories**. It is the
second-level function selected for the Project Milestone Check 2 recording.

| Function ID | Module path | Requirement ID | Test name |
| --- | --- | --- | --- |
| F2.2 | `worker/server.py::analyze` | 3.2.1 / SRD-1.2.1 Road-user and scene-object detection | `test_3_2_1_analyze_returns_detections` |
| F2.2 | `worker/server.py::road_geometry` | 3.2.2 / SRD-1.2.2 Drivable-area estimation | `test_3_2_2_geometry_reports_insufficient_evidence` |
| F2.2 | `worker/server.py::track_summary` | 3.2.3 / SRD-1.2.3 Trajectory prediction | `test_3_2_3_tracking_requires_temporal_observations` |
| F2.2 | `worker/server.py::analyze` | 3.2.5 / SRD-1.2.5 Confidence and analysis classification | `test_3_2_5_result_exposes_status_and_limitations` |

The physical mechanism is C.1.2 **Perception and Tracking Engine**; trajectory
and visual-attention composition is allocated to C.1.3 **Trajectory and Risk
Engine**. The worker result is advisory and is persisted by the F2 workflow.
