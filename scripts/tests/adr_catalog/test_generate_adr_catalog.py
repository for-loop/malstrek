import pytest

from scripts.adr_catalog.generate_adr_catalog import (
    AdrRecord,
    STATUS_DEFINITIONS,
    load_adr_records,
    parse_adr,
    render_catalog,
    render_status_definitions,
    replace_catalog,
    run,
)

ADR_CONTENT = """# ADR 0001: Example decision

**Status:** Accepted
**Summary:** A concise decision summary.
"""
ADR_FILENAME = "0001-example-decision.md"
ADR_README = """# ADRs

<!-- ADR-CATALOG:START -->
<!-- ADR-CATALOG:END -->

## Decision Status

<!-- ADR-STATUSES:START -->
<!-- ADR-STATUSES:END -->
"""


def write_adr(directory, identifier, extra_lines=""):
    path = directory / f"{identifier}-example.md"
    path.write_text(ADR_CONTENT.replace("0001", identifier) + extra_lines, encoding="utf-8")


def test_parse_adr_extracts_metadata():
    record = parse_adr(ADR_FILENAME, ADR_CONTENT)

    assert record == AdrRecord(
        identifier="0001",
        filename=ADR_FILENAME,
        title="Example decision",
        status="Accepted",
        summary="A concise decision summary.",
    )


@pytest.mark.parametrize("status", [status for status, _ in STATUS_DEFINITIONS])
def test_parse_adr_accepts_documented_statuses(status):
    content = ADR_CONTENT.replace("Accepted", status)

    assert parse_adr(ADR_FILENAME, content).status == status


def test_parse_adr_rejects_unrecognized_status():
    content = ADR_CONTENT.replace("Accepted", "Accepetd")

    with pytest.raises(ValueError) as error:
        parse_adr(ADR_FILENAME, content)

    assert ADR_FILENAME in str(error.value)


@pytest.mark.parametrize(
    ("field", "line"),
    [
        ("title", "# ADR 0001: "),
        ("status", "**Status:**"),
        ("summary", "**Summary:**"),
    ],
)
@pytest.mark.parametrize("value", ["", "   "])
def test_parse_adr_rejects_empty_or_whitespace_metadata(field, line, value):
    content = ADR_CONTENT.replace(
        {
            "title": "# ADR 0001: Example decision",
            "status": "**Status:** Accepted",
            "summary": "**Summary:** A concise decision summary.",
        }[field],
        line + value,
    )

    with pytest.raises(ValueError):
        parse_adr(ADR_FILENAME, content)


def test_parse_adr_trims_metadata_fields():
    content = (
        ADR_CONTENT.replace(
            "# ADR 0001: Example decision",
            "# ADR 0001:   Example decision  ",
        )
        .replace(
            "**Status:** Accepted",
            "**Status:**   Accepted  ",
        )
        .replace(
            "**Summary:** A concise decision summary.",
            "**Summary:**   A concise decision summary.  ",
        )
    )

    record = parse_adr(ADR_FILENAME, content)

    assert record.title == "Example decision"
    assert record.status == "Accepted"
    assert record.summary == "A concise decision summary."


def test_parse_adr_rejects_missing_metadata():
    with pytest.raises(ValueError):
        parse_adr(ADR_FILENAME, "# ADR 0001: Example decision\n\n**Status:** Accepted\n")


def test_parse_adr_rejects_filename_title_mismatch():
    with pytest.raises(ValueError) as error:
        parse_adr(ADR_FILENAME, ADR_CONTENT.replace("ADR 0001", "ADR 0002"))

    assert ADR_FILENAME in str(error.value)


@pytest.mark.parametrize(
    ("field", "attribute", "other_attribute"),
    [("Amends", "amends", "amended_by"), ("Amended by", "amended_by", "amends")],
)
@pytest.mark.parametrize("line_template", ["**{field}:** {value}", "- {field}: {value}"])
def test_parse_adr_extracts_adr_references(field, attribute, other_attribute, line_template):
    line = line_template.format(field=field, value="ADR 0003, ADR 0005")

    record = parse_adr(ADR_FILENAME, ADR_CONTENT + line + "\n")

    assert getattr(record, attribute) == ("0003", "0005")
    assert getattr(record, other_attribute) == ()


def test_parse_adr_extracts_both_reference_fields():
    content = ADR_CONTENT + "**Amends:** ADR 0003\n**Amended by:** ADR 0005\n"

    record = parse_adr(ADR_FILENAME, content)

    assert record.amends == ("0003",)
    assert record.amended_by == ("0005",)


def test_parse_adr_trims_whitespace_around_adr_references():
    record = parse_adr(ADR_FILENAME, ADR_CONTENT + "**Amends:**  ADR 0003 ,  ADR 0005  \n")

    assert record.amends == ("0003", "0005")


def test_parse_adr_defaults_missing_reference_fields_to_empty():
    record = parse_adr(ADR_FILENAME, ADR_CONTENT)

    assert record.amends == ()
    assert record.amended_by == ()


@pytest.mark.parametrize("field", ["Amends", "Amended by"])
@pytest.mark.parametrize("value", ["", "   "])
def test_parse_adr_rejects_blank_reference_field(field, value):
    content = ADR_CONTENT + f"**{field}:**{value}\n"

    with pytest.raises(ValueError) as error:
        parse_adr(ADR_FILENAME, content)

    assert ADR_FILENAME in str(error.value)
    assert field in str(error.value)


@pytest.mark.parametrize("field", ["Amends", "Amended by"])
@pytest.mark.parametrize(
    "value",
    ["0003", "adr 0003", "ADR 3", "ADR 00003", "ADR 0003,", "ADR 0003 ADR 0005"],
)
def test_parse_adr_rejects_malformed_reference_entry(field, value):
    content = ADR_CONTENT + f"**{field}:** {value}\n"

    with pytest.raises(ValueError) as error:
        parse_adr(ADR_FILENAME, content)

    assert ADR_FILENAME in str(error.value)
    assert field in str(error.value)


@pytest.mark.parametrize("field", ["Amends", "Amended by"])
def test_parse_adr_rejects_duplicate_reference_entry(field):
    content = ADR_CONTENT + f"**{field}:** ADR 0003, ADR 0003\n"

    with pytest.raises(ValueError) as error:
        parse_adr(ADR_FILENAME, content)

    assert ADR_FILENAME in str(error.value)
    assert "0003" in str(error.value)
    assert "more than once" in str(error.value)


@pytest.mark.parametrize("field", ["Amends", "Amended by"])
def test_parse_adr_rejects_reference_to_itself(field):
    content = ADR_CONTENT + f"**{field}:** ADR 0002, ADR 0001\n"

    with pytest.raises(ValueError) as error:
        parse_adr(ADR_FILENAME, content)

    assert ADR_FILENAME in str(error.value)
    assert f"lists itself in {field}" in str(error.value)


def test_load_adr_records_sorts_records_by_filename(tmp_path):
    (tmp_path / "0002-second.md").write_text(
        ADR_CONTENT.replace("0001", "0002").replace("Example decision", "Second"),
        encoding="utf-8",
    )
    (tmp_path / ADR_FILENAME).write_text(ADR_CONTENT, encoding="utf-8")

    records = load_adr_records(tmp_path)

    assert [record.identifier for record in records] == ["0001", "0002"]


def test_load_adr_records_rejects_duplicate_identifiers(tmp_path):
    (tmp_path / "0001-first-decision.md").write_text(ADR_CONTENT, encoding="utf-8")
    (tmp_path / "0001-another-decision.md").write_text(ADR_CONTENT, encoding="utf-8")

    with pytest.raises(ValueError):
        load_adr_records(tmp_path)


def test_load_adr_records_accepts_matching_amendment_declarations(tmp_path):
    write_adr(tmp_path, "0001", "**Amended by:** ADR 0002\n")
    write_adr(tmp_path, "0002", "**Amends:** ADR 0001\n")

    records = load_adr_records(tmp_path)

    assert [(record.identifier, record.amends, record.amended_by) for record in records] == [
        ("0001", (), ("0002",)),
        ("0002", ("0001",), ()),
    ]


@pytest.mark.parametrize(
    ("adrs", "expected_fragments"),
    [
        pytest.param(
            {"0001": "**Amends:** ADR 0002\n", "0002": ""},
            ["0001-example.md", "ADR 0002", "Amends", "earlier"],
            id="amends_later_adr",
        ),
        pytest.param(
            {"0001": "", "0002": "**Amended by:** ADR 0001\n"},
            ["0002-example.md", "ADR 0001", "Amended by", "later"],
            id="amended_by_earlier_adr",
        ),
        pytest.param(
            {"0002": "**Amends:** ADR 0001\n"},
            ["0002-example.md", "unknown ADR 0001", "Amends"],
            id="amends_unknown_adr",
        ),
        pytest.param(
            {"0001": "**Amended by:** ADR 0002\n"},
            ["0001-example.md", "unknown ADR 0002", "Amended by"],
            id="amended_by_unknown_adr",
        ),
        pytest.param(
            {"0001": "", "0002": "**Amends:** ADR 0001\n"},
            ["0002-example.md", "0001-example.md", "ADR 0002", "Amended by"],
            id="amends_without_matching_amended_by",
        ),
        pytest.param(
            {"0001": "**Amended by:** ADR 0002\n", "0002": ""},
            ["0001-example.md", "0002-example.md", "ADR 0001", "Amends"],
            id="amended_by_without_matching_amends",
        ),
    ],
)
def test_load_adr_records_rejects_invalid_amendment_declarations(
    tmp_path, adrs, expected_fragments
):
    for identifier, extra_lines in adrs.items():
        write_adr(tmp_path, identifier, extra_lines)

    with pytest.raises(ValueError) as error:
        load_adr_records(tmp_path)

    for fragment in expected_fragments:
        assert fragment in str(error.value)


@pytest.mark.parametrize(
    "malformed_filename",
    ["002-example-decision.md", "0001_example-decision.md", "0001.md"],
)
def test_load_adr_records_rejects_malformed_numbered_filename(tmp_path, malformed_filename):
    (tmp_path / malformed_filename).write_text(
        ADR_CONTENT.replace("0001", "002"),
        encoding="utf-8",
    )

    with pytest.raises(ValueError) as error:
        load_adr_records(tmp_path)

    assert malformed_filename in str(error.value)


def test_load_adr_records_ignores_unnumbered_markdown_files(tmp_path):
    (tmp_path / "notes.md").write_text("Not an ADR.", encoding="utf-8")

    assert load_adr_records(tmp_path) == []


def test_render_catalog_creates_linked_markdown_rows():
    catalog = render_catalog(
        [AdrRecord("0001", ADR_FILENAME, "Example decision", "Accepted", "Summary.")]
    )

    assert catalog.splitlines() == [
        "| ID | Title | Status | Summary | Amendments |",
        "|---|---|---|---|---|",
        f"| [0001]({ADR_FILENAME}) | Example decision | Accepted | Summary. |  |",
    ]


def test_render_catalog_links_amendments_in_both_directions():
    catalog = render_catalog(
        [
            AdrRecord("0001", "0001-first.md", "First", "Accepted", "One.", amended_by=("0002",)),
            AdrRecord(
                "0002",
                "0002-second.md",
                "Second",
                "Accepted",
                "Two.",
                amends=("0001",),
                amended_by=("0003",),
            ),
            AdrRecord("0003", "0003-third.md", "Third", "Accepted", "Three.", amends=("0002",)),
        ]
    )

    assert catalog.splitlines()[2:] == [
        "| [0001](0001-first.md) | First | Accepted | One. | Amended by [0002](0002-second.md) |",
        "| [0002](0002-second.md) | Second | Accepted | Two. "
        "| Amends [0001](0001-first.md); Amended by [0003](0003-third.md) |",
        "| [0003](0003-third.md) | Third | Accepted | Three. | Amends [0002](0002-second.md) |",
    ]


def test_render_catalog_lists_multiple_amendment_links_in_declared_order():
    catalog = render_catalog(
        [
            AdrRecord("0001", "0001-first.md", "First", "Accepted", "One.", amended_by=("0003",)),
            AdrRecord("0002", "0002-second.md", "Second", "Accepted", "Two.", amended_by=("0003",)),
            AdrRecord(
                "0003",
                "0003-third.md",
                "Third",
                "Accepted",
                "Three.",
                amends=("0002", "0001"),
            ),
        ]
    )

    assert catalog.splitlines()[4].endswith(
        "| Amends [0002](0002-second.md), [0001](0001-first.md) |"
    )


def test_render_catalog_escapes_pipes_in_title_and_summary():
    catalog = render_catalog(
        [
            AdrRecord(
                "0001",
                ADR_FILENAME,
                "Race | timing",
                "Accepted",
                "Capture start | finish events.",
            )
        ]
    )

    assert (
        catalog.splitlines()[2] == f"| [0001]({ADR_FILENAME}) | Race \\| timing | Accepted "
        "| Capture start \\| finish events. |  |"
    )


def test_replace_catalog_preserves_content_outside_markers():
    updated = replace_catalog(ADR_README, "catalog rows")

    assert updated == """# ADRs

<!-- ADR-CATALOG:START -->
catalog rows
<!-- ADR-CATALOG:END -->

## Decision Status

<!-- ADR-STATUSES:START -->
<!-- ADR-STATUSES:END -->
"""


def test_replace_catalog_rejects_missing_markers():
    with pytest.raises(ValueError):
        replace_catalog("# ADRs\n", "catalog rows")


def test_render_status_definitions_includes_all_allowed_statuses():
    rendered = render_status_definitions()

    for status, description in STATUS_DEFINITIONS:
        assert f"- **{status}**: {description}" in rendered


def test_run_generates_index_from_adr_sources(tmp_path, capsys):
    adr_directory = tmp_path / "adr"
    adr_directory.mkdir()
    (adr_directory / ADR_FILENAME).write_text(ADR_CONTENT, encoding="utf-8")
    index_path = adr_directory / "README.md"
    index_path.write_text(ADR_README, encoding="utf-8")

    result = run(False, adr_directory, index_path)

    assert result == 0
    generated_index = index_path.read_text(encoding="utf-8")
    assert "Example decision" in generated_index
    assert render_status_definitions() in generated_index
    assert "Generated README.md." in capsys.readouterr().out


def test_run_reports_index_write_failure(tmp_path, monkeypatch, capsys):
    adr_directory = tmp_path / "adr"
    adr_directory.mkdir()
    (adr_directory / ADR_FILENAME).write_text(ADR_CONTENT, encoding="utf-8")
    index_path = adr_directory / "README.md"
    index_path.write_text(ADR_README, encoding="utf-8")

    def fail_write(*_args, **_kwargs):
        raise OSError("permission denied")

    monkeypatch.setattr(type(index_path), "write_text", fail_write)

    result = run(False, adr_directory, index_path)

    captured = capsys.readouterr()
    assert result == 1
    assert "permission denied" in captured.err
    assert "Generated" not in captured.out


def test_run_check_reports_stale_index_without_writing(tmp_path, capsys):
    adr_directory = tmp_path / "adr"
    adr_directory.mkdir()
    (adr_directory / ADR_FILENAME).write_text(ADR_CONTENT, encoding="utf-8")
    index_path = adr_directory / "README.md"
    index_path.write_text(ADR_README, encoding="utf-8")

    result = run(True, adr_directory, index_path)

    assert result == 1
    assert index_path.read_text(encoding="utf-8") == ADR_README
    assert "out of date" in capsys.readouterr().out


def test_run_check_accepts_current_index(tmp_path, capsys):
    adr_directory = tmp_path / "adr"
    adr_directory.mkdir()
    (adr_directory / ADR_FILENAME).write_text(ADR_CONTENT, encoding="utf-8")
    index_path = adr_directory / "README.md"
    index_path.write_text(ADR_README, encoding="utf-8")
    assert run(False, adr_directory, index_path) == 0

    result = run(True, adr_directory, index_path)

    assert result == 0
    assert "up to date" in capsys.readouterr().out
