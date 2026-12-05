# ADR 0013: Use Java with Javalin and a React single-page app for the race-editor

- Status: Accepted
- Summary: Build the race-editor API in Java with Javalin and its UI as a React and TypeScript single-page app served by the API process.
- Date: 2026-12-05

## Context

ADR 0010 left the race-editor's backend language, runtime and frontend framework open. The choice is constrained by:

- ADR 0011: finisher rules are shared by the console app and the editor, not duplicated. The console app is Java (ADR 0007). A second implementation drifts easily: as of 2026-12, Python's `int()` accepts `"1_000"` and values beyond Java's `int` range, both of which the console's bib parser treats as invalid.
- ADR 0012: each entry point wires adapters with manual constructor injection; no dependency-injection container.
- Race day: the editor runs on the timing laptop with no Internet access. Later it may serve other devices on a local network, more than one concurrent editor, or move to the cloud.
- ADR 0009: the editor is isolated from the console app; the UI interacts only through the admin API.

## Decision

- `apps/race-admin-api` is written in Java in the repository's Gradle build, on the same Java line as the console app. Shared libraries target the lowest Java version used by any app that depends on them.
- Its HTTP adapter uses Javalin, created and started in the application's entry point.
- `apps/race-admin-ui` is a React and TypeScript single-page app built with Vite into static files. Node (an active LTS line) is a build-time tool only; nothing is fetched at runtime.
- The UI reaches the backend only through the HTTP API, using relative paths.
- For now the API process serves the built UI files, so race day runs one editor process.
- The editor runs as its own process. The console app has no runtime dependency on it, so stopping the editor does not affect race-event capture.

## Rationale

- Shared finisher rules stay compiled code in one language, as ADR 0011 requires.
- Javalin is a library rather than a container, so wiring stays manual (ADR 0012), and handlers remain thin adapters over use cases.
- A single-page app over a JSON API gives the editor an explicit API contract and matches the UI/API split in ADR 0009, which supports other devices, concurrent editors and a cloud move.
- Static files built ahead of time work offline. Serving them from the API process keeps race day to one editor process; because the UI uses only relative API paths, serving it from its own container later is a deployment change, not a code change.
- The deployment boundary in ADR 0009 separates the console app from the admin apps; the admin API and UI remain separate source and build units.

## Consequences

### Positive consequences

- One language for all domain and application code.
- Race-event capture is unaffected by editor failures.
- No Node runtime on race day.

### Negative consequences

- A second application language and toolchain (TypeScript, Node, Vite) with its own build, test and lint setup, CI steps and rules.
- The admin API and UI are released together until the UI gets its own container.
- Validation, transactions and authorization are wired by hand rather than provided by a framework.
- Relative API paths in the UI are a rule that must be kept.

## Alternatives considered

### 1. Python, TypeScript or Go backend

Rejected: finisher rules would be duplicated, which ADR 0011 rejects.

### 2. Kotlin backend

Rejected: it could share the Java domain, but adds a second JVM language for convenience only; ADR 0007 already rejected Kotlin.

### 3. JDK built-in HTTP server

Rejected: routing, JSON binding and static file serving would be framework code we own.

### 4. Spring Boot or another container-based framework

Rejected: its dependency-injection container conflicts with manual wiring (ADR 0012).

### 5. Server-rendered HTML from the API

Rejected: fewer toolchains, but no API contract, and it merges the UI into the API.

### 6. A React framework with server-side rendering

Rejected: adds a Node runtime on race day without benefit for a single local user.

### 7. Serving the UI from its own container now

Deferred: more to run on one laptop without a current need; possible later without code changes.

## Related ADRs

- ADR 0007: Java 17 and Gradle Build System (Java choice extended to the editor)
- ADR 0009: Keep race administration in the same repo, but separate by app and service boundary
- ADR 0010: Use a command-driven race-editor backend with Clean Architecture (open choices decided here)
- ADR 0011: Define the race-editor domain model and MVP use cases
- ADR 0012: Adopt Clean Architecture for all applications
