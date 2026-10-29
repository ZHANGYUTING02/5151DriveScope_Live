#!/usr/bin/env python3
"""Fail when a numbered leaf SRD requirement in the committed Innoslate XML lacks a crosswalk row."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
exports = sorted((ROOT / "docs/innoslate-exports").glob("*.xml"))
if not exports:
    raise SystemExit("No Innoslate XML export found")
xml_path = exports[-1]
root = ET.parse(xml_path).getroot()
requirement_class = next(
    item.get("id") for item in root.findall("./schema/schemaClass")
    if item.findtext("name") == "Requirement"
)
requirements = {}
for entity in root.findall(".//entity"):
    if entity.findtext("schemaClassId") != requirement_class:
        continue
    number = (entity.findtext("number") or "").strip()
    if re.fullmatch(r"SRD-\d+\.\d+\.\d+", number):
        requirements[number] = (entity.findtext("name") or "").strip()

trace = (ROOT / "docs/implementation-traceability.md").read_text(encoding="utf-8")
missing = [f"{number} {name}" for number, name in sorted(requirements.items()) if number not in trace]
if missing:
    print("Missing implementation crosswalk rows:")
    print("\n".join(missing))
    sys.exit(1)

print(f"OK: {len(requirements)} leaf SRD requirements from {xml_path.name} are represented")
