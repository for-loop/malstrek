# Project general coding guidelines

## Code Style
- Use 4 spaces for indentation (Java standard)
- Use double quotes for strings
- End statements with a semicolon
- Place opening braces on the same line as the statement (e.g., `if (condition) {`)
- Limit lines to 100 characters for better readability
- **Operator spacing**: Always include a space before and after binary operators
  - Correct: `int result = x + y * 2;`
  - Avoid: `int result=x+y*2;`
- **No trailing commas**: Do not include commas after the last element in arrays or collections
  - Correct: `int[] numbers = {1, 2, 3};`
  - Avoid: `int[] numbers = {1, 2, 3,};`
- **Method calls and declarations**: No space between method name and parentheses
  - Correct: `calculateTotal()` and `public void process() {`
  - Avoid: `calculateTotal ()` and `public void process () {`
- **Control structures**: Include a space between keyword and parentheses
  - Correct: `if (condition) {` and `for (int i = 0; i < 10; i++) {`
  - Avoid: `if(condition) {` and `for(int i = 0; i < 10; i++) {`

## Naming Conventions

### Variables and Parameters
- Use camelCase (e.g., `userName`, `itemCount`)
- Use descriptive names that clearly indicate purpose
- Avoid single-letter names except for loop indices (`i`, `j`)
- **Abbreviations**: Avoid unless from the approved list below (e.g., prefer `identifier` over `id`, prefer `universallyUniqueIdentifier` over `uuid`)

### Methods
- Use camelCase (e.g., `calculateTotal()`, `getUserById()`)
- Prefix boolean methods with `is`, `has`, or `can` (e.g., `isValid()`, `hasPermission()`)
- Use verbs that describe the action
- **Abbreviations**: Avoid unless from the approved list below (e.g., prefer `getUniversallyUniqueIdentifier()` over `getUuid()`)

### Classes and Interfaces
- Use PascalCase (e.g., `UserService`, `PaymentProcessor`)
- Use nouns that describe the entity or responsibility
- **Abbreviations**: Avoid unless from the approved list below (e.g., prefer `JsonParser` over `JSONParser`, prefer `DataAccessObject` over `DAO`)

### Constants
- Use ALL_CAPS with underscores (e.g., `MAX_RETRY_ATTEMPTS`, `DEFAULT_TIMEOUT_MS`)
- Apply to static final fields and immutable values
- **Abbreviations**: Allowed from the approved list below (e.g., `DEFAULT_TIMEOUT_MS`, `MAX_HTTP_CONNECTIONS`)

### Approved Abbreviations (Variables, Methods, Classes, Constants)
Use only established abbreviations from these categories:
- **Official Java APIs**: `id`, `url`, `http`, `xml`, `json`
- **Common frameworks**: `dto`, `dao`, `mvc`
- **Industry standards**: `csv`, `uuid`, `jwt`, `oauth`
- **Project-specific**: (document in README or wiki)
- **When in doubt, spell it out** (e.g., prefer `identifier` over `id` in new code unless matching an API contract)

## Code Quality
- Use meaningful variable and method names that clearly describe their purpose
- Write modular and reusable code by breaking down complex functions into smaller, focused methods
- Avoid redundant comments that restate the code (e.g., `count++; // increment count`). Include comments only for:
  - **Non-standard algorithms or workarounds** (e.g., bitwise tricks, framework-specific hacks, performance optimizations that sacrifice clarity)
  - **Unintuitive business logic** that isn't self-evident from naming alone (e.g., why a particular calculation or validation order is required)
  - **External API quirks or constraints** that would surprise maintainers (e.g., "API returns null instead of empty list in edge cases")
  - **Rationale for architectural decisions** that might otherwise seem questionable (e.g., "Intentionally not caching to ensure fresh data per security requirement")
- Place comments near the code they describe and keep them concise (explain *why*, not *what*)
- Add error handling for user inputs and external API calls to ensure robustness and prevent crashes

## TDD
- Before writing code, list the test cases for the task
- One cycle per behavior, adding at most one new public function or class; if going green needs more, the cycle is too coarse, so split it
- Red: write the failing test(s), run them, and confirm they fail for the expected reason (not a missing import or a typo)
- Green: write the smallest production code that passes; run the tests and show the result
- Refactor only while green, as a separate step from adding behavior
- A bug fix starts with a test that reproduces it
- Before finishing, run the full test suite for each language touched

## Refactoring
- Refactor only while tests pass, in small steps, one named refactoring at a time (e.g. Extract Function, Move Function); name it in the plan and in the commit message
- A refactoring commit keeps existing test assertions unchanged; only imports, packages and wiring in tests may change; the full suite passes before and after
- Before refactoring code whose behavior tests don't pin down, add characterization tests in their own commit
- Never combine refactoring and behavior change in one commit
- Formatting-only changes go in their own commit or stay limited to lines already changed
- Refactor existing code only when a plan asks for it

## Design Principles
SOLID and Clean Code are fundamental to this codebase:

- Single responsibility: state each new class's purpose in one sentence without "and"; if you can't, split it
- Open/closed: a new event, resource or mode type adds a class implementing an interface, not a branch in an existing `if`/`switch` on type; follow `Parser<T, R>` and `KafkaResource`
- Liskov: when an interface or abstract base has two or more implementations, document its contract (return values, error behavior, idempotency) in its Javadoc or docstring, and test that contract for every implementation, with one shared parametrized test where practical
- Interface segregation: a port declares only the methods its callers use
- Dependency inversion: constructors take collaborators as interfaces; only the entry point (e.g. `App.java`) instantiates collaborators; records and value objects are exempt
- Clean Code: intention-revealing, spelled-out names; no dead or commented-out code; no duplicated logic; no exceptions for control flow
- Existing violations (e.g. `RaceEventController` creating its own parsers and throwing an `"exit"` exception) are examples, not tasks; fix them only when a plan asks for it

## Design Patterns
- Introduce a pattern only to remove a problem present in the code now: duplication, a conditional on type or mode, or a dependency that blocks testing; name the pattern and the problem in the plan
- Ports: justified by dependency direction, not by the number of implementations; when domain or application code needs something from an outer layer (Kafka, JDBC, console, HTTP, clock), the inner layer defines the port (ADR 0012); one adapter is enough
- Other abstractions (interfaces, factories, extension points within a layer): only with two or more current implementations, or a named smell they remove; don't add them just to enable mocking
- Patterns required by ADRs are not optional: Command for state changes (ADR 0010), Ports and Adapters (ADR 0012)
- Prefer the patterns already in use for similar problems
- Introduce patterns through a named refactoring under green tests, not inside a feature commit

## Architecture
Follow Clean Architecture (ADR 0012):

- Dependencies point inward only: domain ← application (use cases and ports) ← adapters (Kafka/Avro, JDBC, console, HTTP) ← entry point
- Domain and application code import no Kafka, Avro, JDBC or HTTP types
- Ports (interfaces) are owned by the inner layer that uses them; adapters implement them
- Wire dependencies in each application's entry point with manual constructor injection; no DI framework
- Existing code that does not conform yet is migrated incrementally under tests, not rewritten
- Applies to application code; `scripts/` tooling follows the design principles above but is not layered

## Verification where TDD doesn't apply
When a change can't be test-driven, name how it will be verified and show the result before finishing. These areas have no automated tests yet; don't add a test framework or library without asking.

- SQL migrations (`migrations/postgres/`): write a working `.down.sql` and check both files against the SQL conventions in `.clinerules/architecture.md`; apply `up` locally with `docker compose up migrate-pg` when Docker is available; a `down` round trip currently requires a manual edit of `compose.yml`, so don't make that edit and report the down migration as verified manually by the user, or unverified
- Avro schemas: new fields have a `default`; `./gradlew build` passes (the generated classes compile); the `EventAssemblyService` tests cover the new field
- Connector templates: check `topics`, `table.name.format` and the `TimestampConverter` on `timestamp` against the schema and migration in the same change set
- Docker and compose: build the affected service (`docker compose build <service>`) and run it where feasible; if Docker is unavailable, say so and report it as unverified

## Commits, reviews and pull requests
- Never commit, push, or open pull requests without the user's approval
- Keep each change set to one behavior, one refactoring, or one docs change that fits one commit message
- Before handing work back: run the checks for the touched areas and the full test suite for each language touched; report any file changed outside the request (lockfiles, caches, generated files) instead of committing or deleting it; state whether the change is ready to commit; suggest a one-line, imperative commit message; and say whether the branch is ready for a pull request; keep pull requests as small as possible
- Regenerate generated files (e.g. the ADR catalog) in the same change set as their source