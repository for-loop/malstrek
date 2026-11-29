# ADR 0012: Adopt Clean Architecture for all applications

- Status: Accepted
- Amends: ADR 0010
- Summary: Apply Clean Architecture dependency rules to all application code and migrate existing code incrementally.
- Date: 2026-11-28

## Context

ADR 0010 adopted Clean Architecture for the race-editor only. The existing console app follows a classic layered style (ui → controller → services → model) in which infrastructure leaks inward:

- `model/RaceEvent` holds an Avro `SpecificRecord`
- `services/EventAssemblyService` hard-codes Kafka topic names and builds Avro records
- `services/RaceEventProducer` contains the Kafka client
- `controller/RaceEventController` depends on concrete classes and reads the system clock directly

ADR 0009 plans a shared `libs/race-domain` used by both the console and the admin API. A domain that imports Avro cannot be that shared core. Project guidance also diverged: one document prescribed logical layers, another Clean Architecture.

## Decision

All application code follows Clean Architecture:

- Domain: entities, value objects and invariants. No framework or infrastructure imports.
- Application: use cases and commands, plus the ports (interfaces) they need. Depends only on the domain.
- Adapters: implement ports or drive use cases, such as Kafka/Avro publishing, JDBC persistence, console input/output and HTTP. Avro-generated classes and topic names exist only here.
- Composition root: each application's entry point (for example `App.java`) wires adapters to use cases with manual constructor injection.

Dependency rule: source dependencies point inward only. Ports are owned by the inner layer that uses them.

Scope: application code (`app/`, and `apps/` and `libs/` per ADR 0009). Tooling in `scripts/` and frontend internals follow SOLID and Clean Code but are not required to be layered.

Migration: existing code is brought into conformance incrementally through small, behavior-preserving refactorings under tests, not a rewrite. Non-conforming code is tolerated until it is migrated, but new code must conform. Boundaries will be enforced mechanically; the mechanism is decided separately.

This ADR extends the scope of ADR 0010 beyond the race-editor. The command-driven design, the audit requirement and the rule that the UI never writes to the database in ADR 0010 remain in force.

## Rationale

- Lets the console app and the admin API share one domain (ADR 0009)
- Keeps Kafka, Avro and the JDBC sink (ADRs 0001–0003) replaceable behind adapters
- Domain and use cases are testable with plain JUnit, without infrastructure types
- One architectural rule for the whole codebase removes conflicting guidance

## Consequences

### Positive consequences

- Infrastructure changes are contained in one adapter
- Business rules have one home instead of being spread across controller and services
- Supports the command and audit model of ADRs 0010 and 0011

### Negative consequences

- More types: ports, adapters, and mapping between domain and Avro records
- More indirection when tracing a flow end to end
- Mixed styles during migration; the event-contract workflow must point at adapters

## Alternatives considered

### 1. Keep logical layers for the console app and use Clean Architecture only for the editor

Rejected because the shared domain planned in ADR 0009 cannot depend on Avro, and two architectural styles in one repository keep guidance in conflict.

### 2. Rewrite the console app in one step

Rejected because a big-bang change is hard to review and risks regressions in live race capture.

## Related ADRs

- ADR 0009: Keep race administration in the same repo, but separate by app and service boundary
- ADR 0010: Use a command-driven race-editor backend with Clean Architecture (scope extended by this ADR)
- ADR 0011: Define the race-editor domain model and MVP use cases
