#!/usr/bin/env python3
"""Export exact architecture/traceability tables from the committed Innoslate XML.

The output is deliberately literal: no names or relationships are inferred.
"""
from __future__ import annotations

import csv
import html
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
XML = ROOT / "docs/innoslate-exports/innoslate-project-814-2026-10-29.xml"
OUT = ROOT / "docs/innoslate-exports/architecture-extract"
RELATIONS = {"traced to", "traced from", "satisfies", "satisfied by", "derives", "derived by", "performs", "performed by", "related to"}


def clean(value: str | None) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(value or ""))).strip()


def write(name: str, fields: list[str], rows: list[dict[str, str]]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    tree = ET.parse(XML)
    root = tree.getroot()
    classes = {item.attrib["id"]: clean(item.findtext("name")) for item in root.iter() if item.tag.endswith("schemaClass")}
    relation_names = {item.attrib["id"]: clean(item.findtext("name")) for item in root.iter() if item.tag.endswith("schemaRelation")}
    entities = []
    for item in root.iter():
        if not item.tag.endswith("entity"):
            continue
        entities.append({
            "Database ID": item.attrib["id"], "Entity ID": clean(item.findtext("number")),
            "Entity Name": clean(item.findtext("name")), "Entity Type/Class": classes.get(clean(item.findtext("schemaClassId")), clean(item.findtext("schemaClassId"))),
            "Description": clean(item.findtext("description")), "Global ID": clean(item.findtext("globalId")),
        })
    by_global = {row["Global ID"]: row for row in entities if row["Global ID"]}
    decomposes = []
    links = []
    for item in root.iter():
        if not item.tag.endswith("relationship"):
            continue
        relation = relation_names.get(clean(item.findtext("schemaRelationId")), clean(item.findtext("schemaRelationId")))
        source, target = by_global.get(clean(item.findtext("sourceId"))), by_global.get(clean(item.findtext("targetId")))
        if not source or not target:
            continue
        row = {
            "Source ID": source["Entity ID"], "Source Name": source["Entity Name"], "Source Database ID": source["Database ID"],
            "Relationship Type": relation, "Target ID": target["Entity ID"], "Target Name": target["Entity Name"],
            "Target Database ID": target["Database ID"], "Source File/Location": str(XML.relative_to(ROOT)),
        }
        if relation in RELATIONS:
            links.append(row)
        if relation in {"decomposes", "decomposed by"}:
            # Normalize to child -> parent regardless of which inverse relation was exported.
            decomposes.append((source, target) if relation == "decomposes" else (target, source))
    parents: dict[str, list[dict[str, str]]] = {}
    children: dict[str, list[dict[str, str]]] = {}
    for child, parent in decomposes:
        parents.setdefault(child["Global ID"], []).append(parent)
        children.setdefault(parent["Global ID"], []).append(child)

    requirements = [row for row in entities if re.fullmatch(r"3\.[1-6](?:\.\d+)?", row["Entity ID"])]
    physical = [row for row in entities if re.fullmatch(r"(?:C|X)\.\d+(?:\.\d+)*", row["Entity ID"])]
    functions = [row for row in entities if re.fullmatch(r"F\d+(?:\.\d+)?", row["Entity ID"])]
    def unique(items: list[dict[str, str]]) -> list[dict[str, str]]:
        return list({item["Database ID"]: item for item in items}.values())

    for collection in (requirements, physical, functions):
        for row in collection:
            row["Parent"] = " | ".join(f"{p['Entity ID']} {p['Entity Name']}" for p in unique(parents.get(row["Global ID"], [])))
            row["Child Entities"] = " | ".join(f"{c['Entity ID']} {c['Entity Name']}" for c in unique(children.get(row["Global ID"], [])))
    req_fields = ["Entity ID", "Entity Name", "Description", "Parent", "Entity Type/Class", "Database ID", "Global ID"]
    physical_fields = ["Entity ID", "Entity Name", "Entity Type/Class", "Parent", "Child Entities", "Description", "Database ID", "Global ID"]
    function_fields = ["Entity ID", "Entity Name", "Parent", "Child Entities", "Entity Type/Class", "Description", "Database ID", "Global ID"]
    write("requirements-3.1-to-3.6.tsv", req_fields, sorted(requirements, key=lambda row: (row["Entity ID"], row["Database ID"])))
    write("functional-architecture.tsv", function_fields, sorted(functions, key=lambda row: (row["Entity ID"], row["Database ID"])))
    write("physical-entities-c-and-x.tsv", physical_fields, sorted(physical, key=lambda row: (row["Entity ID"], row["Database ID"])))
    link_fields = ["Source ID", "Source Name", "Source Database ID", "Relationship Type", "Target ID", "Target Name", "Target Database ID", "Source File/Location"]
    write("explicit-relationships.tsv", link_fields, sorted(links, key=lambda row: tuple(row[field] for field in link_fields)))

    # Matrices contain only direct explicit trace links. Blank cells mean no model relationship.
    # The C.1 platform with seven children is the coherent architecture tree.
    # C.1 "DriveScope Live" remains a separate explicit trace target in the XML.
    canonical_columns = [row for row in physical if row["Database ID"] == "219949"]
    canonical_columns += [row for row in physical if re.fullmatch(r"C\.1\.[1-7]", row["Entity ID"]) and "C.1 DriveScope Live Platform" in row["Parent"]]
    canonical_columns += [row for row in physical if row["Database ID"] == "220480"]
    columns = [f"{row['Entity ID']} {row['Entity Name']} [{row['Database ID']}]" for row in canonical_columns]
    trace_pairs = set()
    for row in links:
        if row["Relationship Type"] == "traced to":
            trace_pairs.add((row["Source Database ID"], row["Target Database ID"]))
        elif row["Relationship Type"] == "traced from":
            trace_pairs.add((row["Target Database ID"], row["Source Database ID"]))
    matrix_rows = []
    for requirement in sorted(requirements, key=lambda row: (row["Entity ID"], row["Database ID"])):
        out = {"Requirement ID": requirement["Entity ID"], "Requirement Name": requirement["Entity Name"], "Requirement Database ID": requirement["Database ID"]}
        for label in columns:
            target = next(row for row in canonical_columns if f"{row['Entity ID']} {row['Entity Name']} [{row['Database ID']}]" == label)
            out[label] = "X" if (requirement["Database ID"], target["Database ID"]) in trace_pairs else ""
        matrix_rows.append(out)
    write("matrix-a-explicit-requirement-traces.tsv", ["Requirement ID", "Requirement Name", "Requirement Database ID", *columns], matrix_rows)
    second_level = [row for row in requirements if row["Entity ID"].count(".") == 2]
    write("matrix-b-second-level-requirements.tsv", ["Requirement ID", "Requirement Name", "Requirement Database ID", *columns], [row for row in matrix_rows if row["Requirement Database ID"] in {item["Database ID"] for item in second_level}])
    print(f"Wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
