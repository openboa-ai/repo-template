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

## Governing Stack & Passive Routing Map

Follow one strict top-down precedence order (**higher layers always govern lower layers**):
`TASTE.md` -> `WHITEPAPER.md` *(Founder Gate: stop before architecture if `<!-- starter:whitepaper-draft -->` is present)* -> `PRINCIPLES.md` -> directory-scoped `<lang>/AGENTS.md` + executable configs & AST tests.

| When Your Task Touches | Read / Run Immediately |
|---|---|
| Product scope, non-goals, core thesis | [`WHITEPAPER.md`](WHITEPAPER.md) + [`TASTE.md`](TASTE.md) |
| Architecture, specs, boundaries, or risk tiers | [`PRINCIPLES.md`](PRINCIPLES.md) + [`docs/sdlc.md`](docs/sdlc.md) |
| Python / TypeScript / Swift / Rust code | Nearest directory-scoped `AGENTS.md` + [`templates/coding/`](templates/coding/README.md) |
| CI workflows, security scans, or git hooks | [`templates/workflows/`](templates/workflows/README.md) + [`templates/hooks/lefthook.yml`](templates/hooks/lefthook.yml) |
| Opening, slicing, or verifying any PR | [`CONTRIBUTING.md`](CONTRIBUTING.md) + `python3 -I .github/scripts/check_pr_budget.py --staged` |

## Non-Negotiable Execution Rules

- **Borrow mature floor tools, never hand-roll commodity checks:** rely on native strict formatters, linters, type checkers, AST tests, `gitleaks`, `osv-scanner`, `actionlint`, `zizmor`, and `lefthook`.
- **Keep 1:1 parity in the same PR:** specs, evergreen `docs/`, generated schemas, implementation, and public-boundary tests ship together; executable configs are the single source of truth for flags.
- **Draft-Until-Green & Small Batches:** finish local checks + tiered fresh-context skeptic audit before marking any PR Ready (`<= 1,000` added prod LOC); cap autonomous fix loops at 2–3 rounds.
- **Direct Requirements & Evidence:** document this repository's own requirements, architectural trade-offs, and observed verification evidence directly.
