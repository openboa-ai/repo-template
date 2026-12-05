# Project Engineering Philosophy and Standards

Replace placeholder notes below when initializing a new repository. Keep this document concise, concrete, and strictly grounded in this repository's real domain hazards and verification gates.

---

## 1. Domain Risk Profile and System of Record

- **System archetype:** *(e.g., Stateful service or control plane / UI library / Native client / CLI or evaluation tool)*
- **Authoritative Systems of Record:** *(Name every authoritative data store, configuration owner, or ledger and list which views, caches, or client states are strictly derived projections)*
- **Primary hazards:** *(e.g., irreversible external effects, multi-worker concurrency, untrusted external inputs, breaking public consumer APIs, latency or frame-rate budgets)*

---

## 2. Core Engineering Invariants

Every change in this repository preserves five foundational invariants:

1. **Cohesive Deep Boundaries:** Organize modules around hidden design decisions and narrow, stable interfaces rather than technical pass-through layers. Separate pure domain calculations and policy decisions from I/O, clocks, randomness, and transport shells; where hot-path performance requires in-place mutation, encapsulate it strictly inside a single module behind value-level contracts.
2. **Single Authoritative Truth & Compatibility:** Every state record and safety/security/conservation invariant has one canonical owner. Keep volatile feature code local and easy to delete, but treat public APIs, persisted schemas, and shared wire contracts as durable commitments governed by explicit versioning and compatibility checks.
3. **Explicit Trust & Boundary Parsing:** Parse untrusted external inputs once at the trust boundary into invariant-carrying domain representations that prevent illegal states. Enforce authorization and control-loop checks at the owning boundary—never cosmetically in callers or UI alone—and fail closed on invariant violations (reserving error elimination strictly for benign operational degeneracies).
4. **Bounded Execution & Unified Recovery:** Impose explicit named upper bounds on loops, queues, batches, retries, timeouts, and execution budgets. Isolate failure blast radius and converge startup and crash recovery through the same continuously exercised path; protect asynchronous or concurrent external writes with idempotency and monotonic fencing where applicable.
5. **Independent Boundary Verification & Parity:** Verify normal, denied, concurrency, and failure/recovery paths across real module and system boundaries rather than brittle mocks of private internals. Keep deterministic zero-cost suites separate from stochastic or live-environment evaluations, and synchronize specifications, master documentation, code, and tests in the same change.

---

## 3. Repository-Specific Rules and Automated Gates

Map each concrete convention or CI check in this repository to the domain hazard it mitigates:

| Domain Hazard | Concrete Standard or Convention | Automated Gate / Command |
|---|---|---|
| *(e.g., layer entanglement)* | *(e.g., strict acyclic package imports)* | *(e.g., architecture import test)* |
| *(e.g., secret leakage / hygiene)* | *(e.g., clean diffs, zero committed secrets)* | `git diff --check` + Gitleaks CI |
| *(e.g., broken boundary contracts)* | *(e.g., deterministic boundary & failure tests)* | `python3 -I .github/scripts/run_required_tests.py .github/scripts` && `python3 -I .github/scripts/run_required_tests.py tools` |

### Cohesion Over Arbitrary Counters
Treat any numeric file-size or function-size targets as **cohesion review signals**, never as incentives to fracture a cohesive module or finite state machine into thin pass-through wrappers. Split modules along genuine design decisions, distinct domain authorities, or pure-vs.-effectful boundaries.

---

## 4. Proportionality and Deliberately Omitted Ceremony

Record heavy mechanisms intentionally **not** required in this repository so contributors avoid unnecessary complexity:

| Omitted Mechanism | Why It Is Disproportionate Here | Condition That Would Reintroduce It |
|---|---|---|
| *(e.g., distributed fencing / multi-cell sharding)* | *(e.g., single-process or stateless repository scope)* | *(e.g., introducing concurrent distributed writers)* |

---

## 5. Scoped Exception Protocol

When legacy constraints or legitimate structural complexity require a temporary exception to a repository standard or gate, record it explicitly below rather than silently disabling checks:

| Exception ID & Scope | Technical Rationale | Compensating Safety Control | Expiry / Burn-Down Trigger |
|---|---|---|---|
| *(None active)* | — | — | — |
