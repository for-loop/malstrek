# Engineering Principles

Goal: evolve Malstrek incrementally so it stays flexible and maintainable, not rigid and fragile.
Project facts, conventions and check commands are in `architecture.md`; style and naming in
`.github/copilot-instructions.md`. Rules that restate an ADR cite it (e.g. "ADR 0012") so every
copy can be found with grep when the ADR changes.

## TDD
- Before writing code, list the test cases for the task.
- One cycle per behavior, adding at most one new public function or class. If going green needs
  more, the cycle is too coarse; split it.
- Red: write the failing test(s), run them, and confirm they fail for the expected reason (not a
  missing import or a typo).
- Green: write the smallest production code that passes; run the tests and show the result.
- Refactor only while green, as a separate step from adding behavior.
- A bug fix starts with a test that reproduces it.
- Before finishing, run the full test suite for each language touched.

## Refactoring
- Refactor only while tests pass, in small steps, one named refactoring at a time (e.g. Extract
  Function, Move Function). Name it in the plan and in the commit message.
- A refactoring commit keeps existing test assertions unchanged; only imports, packages and
  wiring in tests may change. The full suite passes before and after.
- Before refactoring code whose behavior tests don't pin down, add characterization tests in
  their own commit.
- Never combine refactoring and behavior change in one commit.
- Formatting-only changes go in their own commit or stay limited to lines already changed.
- Refactor existing code only when a plan asks for it (see the migration rule in
  `architecture.md`).

## SOLID and Clean Code
- Single responsibility: state each new class's purpose in one sentence without "and"; if you
  can't, split it.
- Open/closed: a new event, resource or mode type adds a class implementing an interface, not a
  branch in an existing `if`/`switch` on type. Follow `Parser<T, R>` and `KafkaResource`.
- Liskov: when an interface or abstract base has two or more implementations, document its
  contract (return values, error behavior, idempotency) in its Javadoc or docstring, and test
  that contract for every implementation, with one shared parametrized test where practical.
- Interface segregation: a port declares only the methods its callers use.
- Dependency inversion: constructors take collaborators as interfaces; only the entry point
  (e.g. `App.java`) instantiates collaborators. Records and value objects are exempt.
- Clean Code: intention-revealing, spelled-out names; no dead or commented-out code; no
  duplicated logic; no exceptions for control flow.
- Existing violations (e.g. `RaceEventController` creating its own parsers and throwing an
  `"exit"` exception) are examples, not tasks; fix them only when a plan asks for it.

## Design patterns
- Introduce a pattern only to remove a problem present in the code now: duplication, a
  conditional on type or mode, or a dependency that blocks testing. Name the pattern and the
  problem in the plan.
- Ports: justified by dependency direction, not by the number of implementations. When domain or
  application code needs something from an outer layer (Kafka, JDBC, console, HTTP, clock), the
  inner layer defines the port (ADR 0012); one adapter is enough.
- Other abstractions (interfaces, factories, extension points within a layer): only with two or
  more current implementations, or a named smell they remove. Don't add them just to enable
  mocking.
- Patterns required by ADRs are not optional: Command for state changes (ADR 0010), Ports and
  Adapters (ADR 0012).
- Prefer the patterns already in use for similar problems.
- Introduce patterns through a named refactoring under green tests, not inside a feature commit.

## Verification where TDD doesn't apply
When a change can't be test-driven, the plan still names how it will be verified, and the result
is shown before finishing. These areas have no automated tests yet; don't add a test framework or
library without asking.
- SQL migrations: write a working `.down.sql` and check both files against the SQL conventions in
  `architecture.md`. Apply `up` locally with `docker compose up migrate-pg` when Docker is
  available. A `down` round trip currently requires a manual edit of `compose.yml`; don't make
  that edit. Report the down migration as verified manually by the user, or unverified.
- Avro schemas: new fields have a `default`; `./gradlew build` passes (the generated classes
  compile); the `EventAssemblyService` tests cover the new field.
- Connector templates: check `topics`, `table.name.format` and the `TimestampConverter` on
  `timestamp` against the schema and migration in the same change set.
- Docker and compose: build the affected service (`docker compose build <service>`) and run it
  where feasible. If Docker is unavailable, say so and report it as unverified.

## Commits, reviews and pull requests
- Agents never run `git commit`, `git push`, `git merge` or `git rebase`, and never open pull
  requests; the user does.
- Each stop is one change set (one behavior, one refactoring, or one docs change) that fits one
  commit message.
- At each stop:
  - run the checks for the touched areas (see Verification in `architecture.md`) and the full
    test suite for each language touched;
  - show `git status` and report any file outside the plan; report side effects (lockfiles,
    caches, generated files) instead of committing or deleting them;
  - state whether the tree is committable, and if not, why and which step fixes it;
  - suggest a one-line, imperative commit message that matches the repository history;
  - say whether the branch is ready for a pull request (a complete unit of work that should pass
    CI); keep pull requests as small as possible;
  - stop and wait.
- Regenerate generated files (e.g. the ADR catalog) in the same change set as their source.

## Plans
- Plans meant for Act mode are prescriptive: affected paths, test cases per cycle, named
  refactorings, verification per artifact, commit boundaries with suggested messages, and the
  pull-request boundary.
- Name the principle or smell behind each design choice, and the trade-off accepted.
