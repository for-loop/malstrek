# Architecture Decision Records

Architecture Decision Records capture significant decisions for the Malstrek project.
Each numbered ADR is the source of truth for its title, status, and summary.

## Decision Records

The catalog and status definitions below are generated from the ADR files and catalog tool.
After adding an ADR or changing its status or summary, run
`python3 scripts/adr_catalog/generate_adr_catalog.py` to regenerate this file. To add or
change an allowed status, update `STATUS_DEFINITIONS` in
`scripts/adr_catalog/generate_adr_catalog.py` and regenerate.

<!-- ADR-CATALOG:START -->
| ID | Title | Status | Summary | Amendments |
|---|---|---|---|---|
| [0001](0001-use-kafka-for-event-streaming.md) | Use Kafka for Event Streaming | Accepted | Use Kafka and Schema Registry to reliably distribute race events to downstream consumers. |  |
| [0002](0002-use-apache-avro-for-event-serialization.md) | Use Apache Avro for Event Serialization | Accepted | Use Apache Avro and Schema Registry to serialize race events with governed schemas. |  |
| [0003](0003-use-jdbc-sink-connector-for-event-persistence.md) | Use Kafka JDBC Sink Connector for Event Persistence | Accepted | Persist Kafka race events to the relational database with Kafka JDBC Sink Connector. | Amended by [0008](0008-use-timescaledb-as-primary-application-database.md) |
| [0004](0004-use-golang-migrate-for-database-schema-versioning.md) | Use golang-migrate for Database Schema Versioning | Accepted | Manage database schema changes with versioned, reversible golang-migrate SQL migrations. |  |
| [0005](0005-containerization-with-docker-multi-stage-builds.md) | Containerization with Docker Multi-Stage Builds | Accepted | Use Docker multi-stage builds to package the application and its supporting tools. | Amended by [0008](0008-use-timescaledb-as-primary-application-database.md) |
| [0006](0006-event-driven-architecture-pattern.md) | Event-Driven Architecture Pattern | Accepted | Use asynchronous events to decouple producers from database, analytics, and future consumers. | Amended by [0008](0008-use-timescaledb-as-primary-application-database.md) |
| [0007](0007-java-17-and-gradle-build-system.md) | Java 17 and Gradle Build System | Accepted | Build the application with Java 17 and Gradle. |  |
| [0008](0008-use-timescaledb-as-primary-application-database.md) | Use TimescaleDB as Primary Application Database | Accepted | Adopt TimescaleDB as the primary application database for race data and corrections. | Amends [0003](0003-use-jdbc-sink-connector-for-event-persistence.md), [0005](0005-containerization-with-docker-multi-stage-builds.md), [0006](0006-event-driven-architecture-pattern.md) |
| [0009](0009-keep-race-admin-in-the-same-repo-but-separate-by-app-and-service-boundary.md) | Keep race administration in the same repo, but separate by app and service boundary | Accepted | Keep race administration in this repository while separating the console, admin API, and UI into distinct apps. |  |
| [0010](0010-race-editor-command-driven-architecture.md) | Use a command-driven race-editor backend with Clean Architecture | Accepted | Build the race-editor backend around command-driven use cases and Clean Architecture boundaries. | Amended by [0012](0012-adopt-clean-architecture-for-all-applications.md) |
| [0011](0011-race-editor-domain-model-and-mvp-use-cases.md) | Define the race-editor domain model and MVP use cases | Accepted | Model finisher corrections as explicit domain operations with nullable bibs, soft deletion, and audit entries. |  |
| [0012](0012-adopt-clean-architecture-for-all-applications.md) | Adopt Clean Architecture for all applications | Accepted | Apply Clean Architecture dependency rules to all application code and migrate existing code incrementally. | Amends [0010](0010-race-editor-command-driven-architecture.md) |
| [0013](0013-use-java-with-javalin-and-a-react-single-page-app-for-the-race-editor.md) | Use Java with Javalin and a React single-page app for the race-editor | Accepted | Build the race-editor API in Java with Javalin and its UI as a React and TypeScript single-page app served by the API process. |  |
<!-- ADR-CATALOG:END -->

## Decision Status

<!-- ADR-STATUSES:START -->
- **Proposed**: Under consideration
- **Accepted**: The decision is currently in force
- **Superseded**: Replaced by a later ADR, which should be referenced
- **Deprecated**: No longer applicable
<!-- ADR-STATUSES:END -->

## Creating an ADR

Use the next available four-digit number in the filename and include a title, status,
and concise summary near the beginning of the document.

To record that an ADR changes an earlier, still-accepted ADR, add `Amends: ADR NNNN` to the
new ADR and `Amended by: ADR NNNN` to each amended ADR, next to their Status fields. Separate
several ADRs with commas. The catalog tool rejects one-sided or mismatched entries.

An ADR records a decision and its reasons, not its implementation. Leave out details that
live in the artifacts implementing the decision and change more often than it does, such as
version numbers (build files, `pyproject.toml`, `package.json`), schema design
(`migrations/`) and configuration. Name the chosen technology and the constraints that drove
the choice; a dated fact (e.g. "as of 2026-12, X requires Java 17+") is fine when it explains
the decision. This applies from ADR 0013 onward; earlier ADRs may contain implementation
details and are not rewritten.

Accepted ADRs are not rewritten. Only their status and amendment references change; record a
changed decision in a new ADR that amends or supersedes the earlier one.
