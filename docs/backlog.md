# Backlog

Working notes for follow-up work; not decisions. Decisions live in `docs/adr/` and the rules in
`.clinerules/`. Pick one item per session, plan it in Plan mode, then execute in Act mode.
Update an item's status in the change set that completes it.

## Order
The race-editor is optional for the next race; the fallback is the previous release (see item 12).

| Step | Item | Status |
|---|---|---|
| 1 | 8. Choose the race-editor runtime | Done (ADR 0013) |
| 2 | 1. Enforce Clean Architecture boundaries (together with the layout part of item 9) | Not started |
| 3 | 9. Design the race-editor | Not started |
| 4 | 10. Restructure into `apps/` and `libs/` | Not started |
| 5 | 11. Build the race-editor MVP | Not started |
| 6 | 4. Java tooling (JaCoCo first) | Not started |
| 7 | 2. Migrate the console app | Not started |

Items 3, 5, 6 and 7 have no fixed position; pick them up between steps.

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

## 8. Choose the race-editor runtime (ADR 0010 leaves it open)
- Done: decided in ADR 0013 (Java with Javalin; React and TypeScript single-page app served by
  the API process).

## 9. Design the race-editor (ADRs 0009–0011)
- API contract and command DTOs.
- Domain package layout and repository ports; discuss together with item 1.
- First pass at the audit/history data model (fields listed in ADR 0011); leads to a migration.
- Test strategy for correction commands and validation rules.
- Still open in ADR 0010: authorization model and audit persistence format. The audit entry's
  "who changed it" needs some user identity before authorization is decided.
- More than one editor at the same time may come later; consider conflict detection for
  concurrent edits of one row.
- Check for lock contention between editor updates and the sink's inserts on `finishers`
  (editor failures must not affect race-event capture, ADR 0013).

## 10. Restructure into `apps/` and `libs/` (ADR 0009)
- First a pure move of `app/` to `apps/race-console` with unchanged test assertions; then
  extract only what the editor needs into `libs/` (bib parsing, per ADR 0011).
- Paths to update: `settings.gradle.kts`, `Dockerfile` (`COPY app/...`), `compose.yml`
  (Avro mount), `.clinerules/architecture.md`.

## 11. Build the race-editor MVP
- New code conforms to ADR 0012 from the start.
- Ready for the race only after an end-to-end dry run; otherwise race on the fallback.
- Frontend toolchain, each needing approval when the UI is scaffolded: Node LTS line, test
  runner, lint and formatting, package manager. Use current stable versions at that time;
  versions live in the build files, not in ADRs.
- Check that Javalin's JSON mapper works with the project's Jackson; choose between
  `javalin-testtools` and `java.net.http` for HTTP tests.
- Add a TypeScript section to `.clinerules/architecture.md`, CI jobs for the UI, and an
  editor compose service that `malstrek-app` does not depend on.

## 12. Document release pairing with streamer
- The fallback needs both repos at matching releases: malstrek `v1.0.0` (MariaDB sink) runs
  only with streamer `v1.0.0`, because streamer #9 removed the MariaDB JDBC driver.
- Intent, not a rule: the same version in both repos. A patch in one repo (e.g. `v1.0.1`) may
  still pair with `v1.0.0` in the other, so record pairs rather than require identical tags.
- Where to record it (READMEs, release notes, a compatibility table) is undecided.
