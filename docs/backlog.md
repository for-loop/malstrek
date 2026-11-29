# Backlog

Working notes for follow-up work; not decisions. Decisions live in `docs/adr/` and the rules in
`.clinerules/`. Pick one item per session, plan it in Plan mode, then execute in Act mode.

## 1. Enforce Clean Architecture boundaries (ADR 0012)
- ADR 0012 defers the mechanism. Options discussed: separate Gradle subprojects (compiler-enforced,
  no new library; aligns with ADR 0009 `libs/`) or ArchUnit tests (new library; needs approval).
- Not decided. Likely needs its own ADR.

## 2. Migrate the console app to Clean Architecture (ADR 0012)
- Known violations, as of commit bd8ff83:
  - `model/RaceEvent` holds an Avro `SpecificRecord`
  - `EventAssemblyService` hard-codes topic names and builds Avro records
  - `RaceEventProducer` (Kafka client) lives in `services`
  - `RaceEventController` depends on concrete classes, creates its own parsers, reads
    `System.currentTimeMillis()` directly, branches on mode strings, and throws an `"exit"`
    exception for control flow; display uses `avroRecord().toString()`
- Draft order (not yet a prescriptive plan): characterization tests for
  `RaceEventController.run()` → inject `java.time.Clock` and the parsers → Avro-free domain event
  records → `RaceEventPublisher` port + Kafka adapter (retire `EventAssemblyService`) → extract
  use cases → replace the `"exit"` exception → reorganize packages (later `apps/` and `libs/` per
  ADR 0009).
- When `EventAssemblyService` is retired, update event-contract step 2 in
  `.clinerules/architecture.md`.
- Coverage of current tests is unknown; item 4 would measure it.

## 3. `KafkaResource` contract test
- Three implementations; the base docstring says `create()` "creates or updates", while
  `architecture.md` says "already exists counts as success". `KafkaTopic` skips existing topics,
  `KafkaConnector` deletes and recreates. No shared contract test exists.
- Optionally reduce the contract wording in `architecture.md` to a pointer to the docstring.

## 4. Java tooling (each needs approval)
- JaCoCo for coverage (supports the characterization-test rule).
- Checkstyle for the style rules in `.github/copilot-instructions.md`.

## 5. Test harnesses for areas without TDD
- SQL migrations (including an easier `down`; today it needs a manual edit of `compose.yml`
  line 29), Avro schema compatibility, compose smoke tests. Each needs approval for new tools.

## 6. Pre-existing lint issues
- `mypy scripts/` reports 12 errors (tests and Kafka code); `black --check scripts/` would
  reformat `scripts/services/service_monitor.py`; pylint warns about `max_line_length` in
  `pyproject.toml`. `scripts/adr_catalog/generate_adr_catalog.py` lacks type hints on older
  functions.

## 7. Re-test local file links
- Repo-relative Markdown links are not clickable in Cline's chat panel (tested 2026-11-28).
  Re-test after Cline updates; the rule is in the global `personal.md`.
