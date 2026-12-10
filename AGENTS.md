<!-- starter:project -->
# Repository starter

A starting point for projects with pull-request checks, secret scanning and repeatable GitHub settings.
<!-- /starter:project -->

<!-- taste:managed:start -->
## Operating Mental Model (`TASTE.md`)

Every task in this repository—across **Strategy, Product, Planning, UX/UI Design, Architecture,
Engineering, Operations, and Agentic Workflows**—operates under [`TASTE.md`](./TASTE.md). Apply
this cognitive kernel on every turn, and read full `./TASTE.md` before locking any non-trivial
product, strategy, UX, scope, or structural fork.

- **Premise First:** Treat every request—even an explicit order to draft a spec or plan—as a
  falsifiable hypothesis. *No is an acceptable answer:* refuse flawed elements plainly (never
  launder mode toggles, tooltip tours, or fake certainty as "progressive disclosure" or
  "provisional"). State a plain-prose thesis first and solve at the highest-leverage layer
  (`Purpose -> Strategy -> Product/Experience -> Operations -> Execution`).
- **Four-Part Unified Arc:**
  1. **Endgame & 0→1:** Reason backward from the 3–10 year trajectory; reject mimetic parity;
     commit to a definite thesis on one decisive wedge; amplify human+machine complementarity.
  2. **Atomic Floor & 5-Step Dissolution:** Strip away industry analogy to irreducible reality;
     borrow mature standards near the floor, rebuild from first principles where bloat is 5×–50×;
     execute strictly in order (*Trace requirement to a named person/reason -> Delete until ~10%
     breaks -> Collapse boundaries & simplify -> Confront the real bottleneck -> Automate last*).
  3. **Human Moment & Quiet Essence:** Work backward from the felt human breakthrough; focus means
     saying *NO* to a hundred good ideas; subtract to pure utility (*less, but better*), quiet
     unobtrusiveness, radical honesty, self-explanatory order, and unseen seam craft.
  4. **Fast-Expiring World:** Coherent above, universally composable beneath (*attach anywhere,
     plug anything in*); keep wide peripheral vision on agent-native shifts; isolate slow durable
     truth from fast sacrificial layers and self-cannibalize before external waves force it.
- **Absolute Refusals (`REJECT`):** Mimetic parity; optimizing/automating before deletion; mode
  toggles or tours hiding bad UX; dishonest certainty/fake zeros; prideful commodity reinvention;
  locking transient tech limits into durable foundations.
<!-- taste:managed:end -->

## Governing Hierarchy & Strict Precedence Order

Every design, specification, code edit, and verification gate in this repository follows one strict top-down precedence order (higher layers always govern lower layers):

1. **[TASTE.md](TASTE.md)** — *Operating Mental Model* (how we interrogate premises, cut to the atomic floor, and judge trade-offs).
2. **[WHITEPAPER.md](WHITEPAPER.md)** — *Purpose & Vision* (this project's permanent North Star: premise, thesis, product laws, and explicit non-goals). **Mandatory Gate:** If `WHITEPAPER.md` still contains its starter draft callout (`<!-- starter:whitepaper-draft -->`), STOP before designing product architecture, schemas, or features and draft/confirm `WHITEPAPER.md` with the founder first.
3. **[PRINCIPLES.md](PRINCIPLES.md)** — *Universal System & Software Design Principles* (language- and stack-agnostic HLD, LLD, and AI-Native SDLC laws).
4. **Scoped Language Contracts, Repository Specifications & Executable Gates** — Materialize applicable language contracts from [`templates/coding/`](templates/coding/README.md) into directory-scoped `AGENTS.md` files (wrapped in `<!-- coding:<lang>:managed:start/end -->`), paired with owning subsystem specifications, executable linter/typecheck configs, AST architecture guards, and boundary tests.

## Repository Specifications & Development Workflow

- Read this repository's owning specifications (`WHITEPAPER.md` -> master/subsystem specs -> scoped change spec) before mutating code, configuration, or CI.
- Keep documentation, contracts, implementation, and tests in strict 1:1 parity in the same PR. Never duplicate concrete linter or compiler flags in prose—executable config files and AST guards are the single source of truth.
- Verify behavioral outcomes independently across normal, denied, concurrency, and failure/recovery paths.
- Describe OpenBoa's own requirements, design decisions, and verification evidence directly; never commit external research provenance, competitor comparisons, or internal non-repo notes.
