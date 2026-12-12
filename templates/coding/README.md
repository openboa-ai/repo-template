# Language Coding Contract Templates

Canonical, project- and framework-agnostic coding contracts and copy-ready executable verification starters derived from root [`PRINCIPLES.md`](../../PRINCIPLES.md).

## Available Contracts & Executable Starter Kits

- **[Python](python.md)** (`<!-- coding:python:managed:start/end -->`)
  - Starter Ruff / Mypy / Pytest config: [`python-pyproject.toml`](python-pyproject.toml)
  - Starter self-teaching AST fitness suite: [`python-test_architecture.py`](python-test_architecture.py)
- **[TypeScript](typescript.md)** (`<!-- coding:typescript:managed:start/end -->`)
  - Starter strict compiler config: [`typescript-tsconfig.json`](typescript-tsconfig.json)
  - Starter Biome 2.x linter/formatter config: [`typescript-biome.json`](typescript-biome.json)
  - Starter self-teaching structural fitness suite: [`typescript-architecture.test.ts`](typescript-architecture.test.ts)
- **[Swift](swift.md)** (`<!-- coding:swift:managed:start/end -->`)
  - Starter SwiftLint config: [`swift-swiftlint.yml`](swift-swiftlint.yml)

For SHA-pinned reusable GitHub Actions CI jobs matching these stacks, see [`templates/workflows/`](../workflows/README.md).

## Placement Rule (Deterministic Auto-Loading)

Materialize each contract into the directory-scoped `AGENTS.md` that owns that language so agents load the exact rules deterministically with zero cross-language token waste:

- **Multi-language repositories:** Place each contract at its language subtree root (for example, `src/AGENTS.md` for Python and `apps/client/AGENTS.md` for TypeScript), appending repository-specific verification commands below `<!-- coding:<lang>:managed:end -->`.
- **Single-language repositories:** Place the contract at `src/AGENTS.md` (when all source lives under `src/`), or embed the managed block in the repository root `AGENTS.md` when source spans multiple top-level directories (`packages/`, `apps/`, `tests/`).

## Initializing with `tools/initialize.py`

Pass one or more `--lang <language>[=<target-dir>]` flags during repository initialization:

```sh
# Single language under src/AGENTS.md (default target directory: src)
python3 tools/initialize.py --repo example-org/my-service --description "A job scheduler" --reviewer @maintainer --lang python

# Multi-language repository
python3 tools/initialize.py --repo example-org/my-app --description "A full-stack app" --reviewer @maintainer --lang python=src --lang typescript=apps/client

# Swift package or Apple app
python3 tools/initialize.py --repo example-org/my-ios-app --description "A native app" --reviewer @maintainer --lang swift=Sources
```

Keep each contract inside its `<!-- coding:<lang>:managed:start/end -->` markers untouched so future updates from `repo-template` sync cleanly while preserving repository-specific verification commands outside the markers.
