# Language Coding Contract Templates

Canonical, project- and framework-agnostic coding contracts derived from root [`PRINCIPLES.md`](../../PRINCIPLES.md).

## Available Contracts

- **[Python](python.md)** (`<!-- coding:python:managed:start/end -->`)
- **[TypeScript](typescript.md)** (`<!-- coding:typescript:managed:start/end -->`)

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

# Single-language monorepo embedded directly into root AGENTS.md
python3 tools/initialize.py --repo example-org/my-ui --description "A UI kit" --reviewer @maintainer --lang typescript=.
```

Keep each contract inside its `<!-- coding:<lang>:managed:start/end -->` markers untouched so future updates from `repo-template` sync cleanly while preserving repository-specific verification commands outside the markers.
