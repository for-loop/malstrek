#!/usr/bin/env python3

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ADR_DIRECTORY = ROOT / "docs" / "adr"
INDEX_PATH = ADR_DIRECTORY / "README.md"
START_MARKER = "<!-- ADR-CATALOG:START -->"
END_MARKER = "<!-- ADR-CATALOG:END -->"
STATUS_START_MARKER = "<!-- ADR-STATUSES:START -->"
STATUS_END_MARKER = "<!-- ADR-STATUSES:END -->"
STATUS_DEFINITIONS = (
    ("Proposed", "Under consideration"),
    ("Accepted", "The decision is currently in force"),
    ("Superseded", "Replaced by a later ADR, which should be referenced"),
    ("Deprecated", "No longer applicable"),
)
VALID_STATUSES = {status for status, _ in STATUS_DEFINITIONS}
TITLE_PATTERN = re.compile(r"^# ADR (\d{4}):[ \t]*(.*?)[ \t]*$", re.MULTILINE)


def metadata_field_pattern(field_name: str) -> re.Pattern[str]:
    return re.compile(
        rf"^(?:[-*][ \t]*)?(?:\*\*)?{re.escape(field_name)}:(?:\*\*)?[ \t]*(.*?)[ \t]*$",
        re.MULTILINE,
    )


STATUS_PATTERN = metadata_field_pattern("Status")
SUMMARY_PATTERN = metadata_field_pattern("Summary")
AMENDS_FIELD = "Amends"
AMENDED_BY_FIELD = "Amended by"
AMENDS_PATTERN = metadata_field_pattern(AMENDS_FIELD)
AMENDED_BY_PATTERN = metadata_field_pattern(AMENDED_BY_FIELD)
ADR_REFERENCE_PATTERN = re.compile(r"ADR (\d{4})")
ADR_FILE_PATTERN = re.compile(r"(\d{4})-.+\.md$")
NUMBERED_ADR_FILE_PATTERN = re.compile(r"\d+.*\.md$")


@dataclass(frozen=True)
class AdrRecord:
    identifier: str
    filename: str
    title: str
    status: str
    summary: str
    amends: tuple[str, ...] = ()
    amended_by: tuple[str, ...] = ()


@dataclass(frozen=True)
class AdrMetadata:
    identifier: str
    title: str
    status: str
    summary: str
    amends: tuple[str, ...] = ()
    amended_by: tuple[str, ...] = ()


def parse_adr_references(
    filename: str, field_name: str, match: re.Match[str] | None
) -> tuple[str, ...]:
    if match is None:
        return ()

    raw_value = match.group(1).strip()
    if not raw_value:
        raise ValueError(f"{filename} has blank fields: {field_name}")

    identifiers: list[str] = []
    for entry in (entry.strip() for entry in raw_value.split(",")):
        reference_match = ADR_REFERENCE_PATTERN.fullmatch(entry)
        if reference_match is None:
            raise ValueError(
                f"{filename} has invalid {field_name} entry {entry!r}; expected 'ADR NNNN'"
            )
        identifier = reference_match.group(1)
        if identifier in identifiers:
            raise ValueError(f"{filename} lists ADR {identifier} more than once in {field_name}")
        identifiers.append(identifier)
    return tuple(identifiers)


def parse_adr_metadata(filename, content):
    title_match = TITLE_PATTERN.search(content)
    status_match = STATUS_PATTERN.search(content)
    summary_match = SUMMARY_PATTERN.search(content)

    missing = []
    if title_match is None:
        missing.append("title in '# ADR NNNN: Title' format")
    if status_match is None:
        missing.append("Status field")
    if summary_match is None:
        missing.append("Summary field")
    if missing:
        raise ValueError(f"{filename} is missing " + ", ".join(missing))

    return AdrMetadata(
        identifier=title_match.group(1),
        title=title_match.group(2).strip(),
        status=status_match.group(1).strip(),
        summary=summary_match.group(1).strip(),
        amends=parse_adr_references(filename, AMENDS_FIELD, AMENDS_PATTERN.search(content)),
        amended_by=parse_adr_references(
            filename, AMENDED_BY_FIELD, AMENDED_BY_PATTERN.search(content)
        ),
    )


def validate_adr_metadata(filename, metadata):
    filename_match = ADR_FILE_PATTERN.fullmatch(filename)
    if filename_match is None:
        raise ValueError(f"{filename} is missing a four-digit ADR filename")

    blank_fields = [
        field
        for field, value in (
            ("title", metadata.title),
            ("Status", metadata.status),
            ("Summary", metadata.summary),
        )
        if not value
    ]
    if blank_fields:
        raise ValueError(f"{filename} has blank fields: " + ", ".join(blank_fields))
    if metadata.status not in VALID_STATUSES:
        raise ValueError(
            f"{filename} has unrecognized status {metadata.status!r}; "
            f"expected one of: {', '.join(status for status, _ in STATUS_DEFINITIONS)}"
        )
    if metadata.identifier != filename_match.group(1):
        raise ValueError(f"{filename} title number does not match filename")
    for field_name, references in (
        (AMENDS_FIELD, metadata.amends),
        (AMENDED_BY_FIELD, metadata.amended_by),
    ):
        if metadata.identifier in references:
            raise ValueError(f"{filename} lists itself in {field_name}")


def parse_adr(filename, content):
    metadata = parse_adr_metadata(filename, content)
    validate_adr_metadata(filename, metadata)

    return AdrRecord(
        identifier=metadata.identifier,
        filename=filename,
        title=metadata.title,
        status=metadata.status,
        summary=metadata.summary,
        amends=metadata.amends,
        amended_by=metadata.amended_by,
    )


def find_referenced_adr(
    record: AdrRecord,
    field_name: str,
    identifier: str,
    records_by_identifier: dict[str, AdrRecord],
) -> AdrRecord:
    referenced = records_by_identifier.get(identifier)
    if referenced is None:
        raise ValueError(f"{record.filename} lists unknown ADR {identifier} in {field_name}")
    return referenced


def validate_amendments(records: list[AdrRecord]) -> None:
    records_by_identifier = {record.identifier: record for record in records}
    for record in records:
        for target in record.amends:
            if int(target) >= int(record.identifier):
                raise ValueError(
                    f"{record.filename} lists ADR {target} in {AMENDS_FIELD}; "
                    "an ADR can only amend an earlier ADR"
                )
            amended = find_referenced_adr(record, AMENDS_FIELD, target, records_by_identifier)
            if record.identifier not in amended.amended_by:
                raise ValueError(
                    f"{record.filename} lists ADR {target} in {AMENDS_FIELD}, but "
                    f"{amended.filename} does not list ADR {record.identifier} "
                    f"in {AMENDED_BY_FIELD}"
                )
        for source in record.amended_by:
            if int(source) <= int(record.identifier):
                raise ValueError(
                    f"{record.filename} lists ADR {source} in {AMENDED_BY_FIELD}; "
                    "an ADR can only be amended by a later ADR"
                )
            amender = find_referenced_adr(record, AMENDED_BY_FIELD, source, records_by_identifier)
            if record.identifier not in amender.amends:
                raise ValueError(
                    f"{record.filename} lists ADR {source} in {AMENDED_BY_FIELD}, but "
                    f"{amender.filename} does not list ADR {record.identifier} "
                    f"in {AMENDS_FIELD}"
                )


def load_adr_records(adr_directory):
    paths = sorted(
        path
        for path in adr_directory.glob("*.md")
        if NUMBERED_ADR_FILE_PATTERN.fullmatch(path.name)
    )
    records = [parse_adr(path.name, path.read_text(encoding="utf-8")) for path in paths]
    identifiers = [record.identifier for record in records]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("ADR identifiers must be unique")
    validate_amendments(records)
    return records


def escape_table_cell(value):
    return value.replace("\\", "\\\\").replace("|", "\\|")


def render_amendment_links(
    label: str, identifiers: tuple[str, ...], filenames: dict[str, str]
) -> str:
    links = ", ".join(f"[{identifier}]({filenames[identifier]})" for identifier in identifiers)
    return f"{label} {links}"


def render_amendments(record: AdrRecord, filenames: dict[str, str]) -> str:
    parts = []
    if record.amends:
        parts.append(render_amendment_links(AMENDS_FIELD, record.amends, filenames))
    if record.amended_by:
        parts.append(render_amendment_links(AMENDED_BY_FIELD, record.amended_by, filenames))
    return "; ".join(parts)


def render_catalog(records):
    filenames = {record.identifier: record.filename for record in records}
    rows = [
        "| ID | Title | Status | Summary | Amendments |",
        "|---|---|---|---|---|",
    ]
    for record in records:
        rows.append(
            f"| [{record.identifier}]({record.filename}) "
            f"| {escape_table_cell(record.title)} | {record.status} "
            f"| {escape_table_cell(record.summary)} "
            f"| {render_amendments(record, filenames)} |"
        )
    return "\n".join(rows)


def render_status_definitions():
    return "\n".join(f"- **{status}**: {description}" for status, description in STATUS_DEFINITIONS)


def replace_section(content, start_marker, end_marker, section_content):
    if content.count(start_marker) != 1 or content.count(end_marker) != 1:
        raise ValueError("ADR README must contain one pair of section markers")

    before, remainder = content.split(start_marker, 1)
    _, after = remainder.split(end_marker, 1)
    return f"{before}{start_marker}\n{section_content}\n{end_marker}{after}"


def replace_catalog(content, catalog):
    return replace_section(content, START_MARKER, END_MARKER, catalog)


def replace_status_definitions(content):
    return replace_section(
        content,
        STATUS_START_MARKER,
        STATUS_END_MARKER,
        render_status_definitions(),
    )


def parse_arguments(arguments=None):
    parser = argparse.ArgumentParser(description="Generate or verify the ADR catalog.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail if the ADR catalog in docs/adr/README.md is out of date",
    )
    return parser.parse_args(arguments)


def execute_catalog_command(check, adr_directory, index_path):
    current = index_path.read_text(encoding="utf-8")
    catalog = render_catalog(load_adr_records(adr_directory))
    generated = replace_status_definitions(replace_catalog(current, catalog))
    if check:
        if current != generated:
            print(
                "ADR catalog is out of date; "
                "run python3 scripts/adr_catalog/generate_adr_catalog.py."
            )
            return 1
        print("ADR catalog is up to date.")
        return 0

    index_path.write_text(generated, encoding="utf-8")
    print(f"Generated {index_path.name}.")
    return 0


def run(check, adr_directory=ADR_DIRECTORY, index_path=INDEX_PATH):
    try:
        return execute_catalog_command(check, adr_directory, index_path)
    except (OSError, ValueError) as error:
        print(f"ADR catalog error: {error}", file=sys.stderr)
        return 1


def main():
    arguments = parse_arguments()
    return run(arguments.check)


if __name__ == "__main__":
    sys.exit(main())
