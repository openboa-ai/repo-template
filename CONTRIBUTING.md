# Contributing

Start a short-lived branch from the default branch and open a pull request for one cohesive, reviewable change. Follow the [AI-Native SDLC Playbook](docs/sdlc.md) and include the risk tier, reason, observed verification evidence, and related issue when applicable.

| Item | Example | Rule |
| --- | --- | --- |
| Topic branch | `fix/42-retry-timeout` | Use `<type>/<lowercase-kebab-slug>`. An existing issue number is optional. |
| PR title | `fix(queue): retry interrupted jobs` | Use `type(scope): summary`. The scope is optional. Add `!` before the colon for a breaking change. |
| Working commits | `WIP`, `fixup! retry` | Choose messages that help you develop and review the change. |
| Squash commit on the default branch | `fix(queue): retry interrupted jobs (#42)` | Keep the conventional PR title in the GitHub squash dialog. The PR number suffix is allowed. |

Types are `feat`, `fix`, `docs`, `refactor`, `test`, `ci`, `build`, `chore`, `perf`, `style`, and `revert`. Use a short, nonempty scope and a descriptive summary. `Fix My Thing` fails as a branch name and `WIP` fails as a PR title. Managed branches may use `codex/<kebab-slug>`. Dependabot can use its generated branch names and follows the same title convention.

## Small-Batch PR & Verifiable Quality Gates

Large monolithic pull requests overwhelm review and degrade delivery stability. Slice large initiatives into an ordered stack of small, independently green PRs targeting the default branch.

GitHub runs **Contribution names** when you open a PR, push commits, or edit its title, and **Repository hygiene** on every PR and default-branch push. **Repository hygiene** combines proven open-source security scanners (`actionlint`, `zizmor`, and full-history `gitleaks`), whitespace verification, and `.github/scripts/check_pr_budget.py` on pull requests:

- **Small-batch budget** (excluding lockfiles, generated schemas, and binary assets; pure deletions never fail):
  - `<= 1,000` added production source lines
  - `<= 2,500` total added non-lockfile lines
  - `<= 25` added or modified production source files
  - A repository maintainer may apply the `allow-large-batch` PR label for a rare clean-slate reset or atomic migration; all other security and quality checks remain mandatory.
- **Substantive PR contract:** Fill in the PR description with the actual risk tier, scope, and observed verification evidence rather than leaving template placeholders unmodified.
- **Language-native quality & security gates:** Formatting, strict types, complexity bounds, anti-suppression/anti-skip rules, dependency vulnerabilities (`osv-scanner`), and SAST belong in native language/security tools (`ruff`, `mypy`, `import-linter`, `deptry`, `biome`, `tsc`, `knip`, `swiftlint`, `osv-scanner`, `zizmor`)—not custom regex scripts.
- **Bounded review rounds:** Cap automated review-and-fix loops at 2–3 focused rounds. If findings continue cascading past round 3, split the PR or escalate the design ambiguity rather than looping indefinitely.

A Gitleaks finding remains relevant even if a later commit removed the value. If a real credential was exposed, revoke it and use the [private reporting channel](SECURITY.md). Keep example credentials inactive.

All changes to the default branch go through a squash PR. Resolve review conversations before merging. The designated code owner reviews changes to CI, ownership, scanner policy, and security reporting. A push check validates the final subject written to the default branch. GitHub Free allows the merger to edit that subject, so keep the default title in the merge dialog.

For a README change, select **Enable auto-merge** on the PR while checks are pending. GitHub squashes the PR once all branch requirements are met. **Required CI** checks that both naming and hygiene jobs finished successfully.

The format follows [Conventional Commits 1.0](https://www.conventionalcommits.org/en/v1.0.0/). Package-specific build and test commands will be documented when the project has an application manifest.

## Running checks locally

Run the required suites, PR budget check, workflow security checks, and secret/dependency scanners before pushing a topic branch (or automate them with [`templates/hooks/lefthook.yml`](templates/hooks/lefthook.yml)). Each test suite must run at least one test and report zero skips.

```sh
python3 -I .github/scripts/run_required_tests.py .github/scripts
python3 -I .github/scripts/run_required_tests.py tools
python3 -I .github/scripts/check_pr_budget.py --base origin/main --head HEAD
git diff --check origin/HEAD...HEAD
```

With the standard security floor tools installed (`gitleaks`, `actionlint`, `zizmor`, `osv-scanner`):

```sh
gitleaks git --redact --log-opts="--full-history HEAD" .
gitleaks dir --redact .
actionlint .github/workflows/*.yml
zizmor --offline .github/workflows
osv-scanner scan source --allow-no-lockfiles -r .
```
