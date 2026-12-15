"""Integrity tests for canonical multi-language coding contracts and native floor starter configs."""

from __future__ import annotations

import json
import pathlib
import tomllib
import unittest

import initialize

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
CODING_DIR = REPO_ROOT / "templates" / "coding"


class CodingTemplatesTests(unittest.TestCase):
    def test_all_markdown_coding_contracts_have_valid_managed_blocks(self) -> None:
        expected = {"python", "swift", "typescript"}
        found = {path.stem for path in CODING_DIR.glob("*.md") if path.name != "README.md"}
        self.assertTrue(expected <= found, f"Missing coding contracts: {expected - found}")
        for lang in sorted(found):
            with self.subTest(lang=lang):
                start, end, block = initialize.load_coding_contract(REPO_ROOT, lang)
                self.assertTrue(block.startswith(start))
                self.assertTrue(block.rstrip("\r\n").endswith(end))
                self.assertNotIn("PLR0915", block)
                self.assertNotIn("DEEP_MODULE_EXCEPTIONS", block)
                self.assertNotIn("<= 550", block)

    def test_starter_configs_parse_cleanly(self) -> None:
        pyproject = tomllib.loads(
            (CODING_DIR / "python-pyproject.toml").read_text(encoding="utf-8")
        )
        pylint_cfg = pyproject["tool"]["ruff"]["lint"]["pylint"]
        self.assertEqual(pylint_cfg["max-branches"], 12)
        self.assertNotIn("max-statements", pylint_cfg)
        self.assertEqual(pyproject["tool"]["ruff"]["lint"]["mccabe"]["max-complexity"], 10)
        ruff_select = set(pyproject["tool"]["ruff"]["lint"]["select"])
        self.assertTrue({"PGH003", "PGH004", "PT", "TID252", "BLE001"} <= ruff_select)
        self.assertFalse({"PLR0913", "PLR0915"} & ruff_select)
        self.assertTrue(pyproject["tool"]["mypy"]["strict"])

        tsconfig = json.loads((CODING_DIR / "typescript-tsconfig.json").read_text(encoding="utf-8"))
        opts = tsconfig["compilerOptions"]
        for flag in (
            "strict",
            "noUncheckedIndexedAccess",
            "exactOptionalPropertyTypes",
            "verbatimModuleSyntax",
            "erasableSyntaxOnly",
        ):
            self.assertIs(opts[flag], True)

        biome = json.loads((CODING_DIR / "typescript-biome.json").read_text(encoding="utf-8"))
        rules = biome["linter"]["rules"]
        self.assertEqual(rules["preset"], "recommended")
        self.assertEqual(rules["nursery"]["noFloatingPromises"], "error")
        self.assertEqual(rules["nursery"]["noMisusedPromises"], "error")
        self.assertEqual(rules["style"]["noDefaultExport"], "error")
        self.assertEqual(rules["suspicious"]["noSkippedTests"], "error")
        self.assertEqual(rules["suspicious"]["noFocusedTests"], "error")

        swiftlint = (CODING_DIR / "swift-swiftlint.yml").read_text(encoding="utf-8")
        self.assertIn("force_unwrapping: error", swiftlint)
        self.assertIn("cyclomatic_complexity:", swiftlint)
        self.assertNotIn("file_length:", swiftlint)

        hooks_cfg = (REPO_ROOT / "templates" / "hooks" / "lefthook.yml").read_text(encoding="utf-8")
        self.assertIn("glob_matcher: doublestar", hooks_cfg)
        for tool_name in ("gitleaks", "check_pr_budget.py", "actionlint", "zizmor", "osv-scanner"):
            self.assertIn(tool_name, hooks_cfg)

        sec_snippet = (
            REPO_ROOT / "templates" / "workflows" / "security-jobs.yml.snippet"
        ).read_text(encoding="utf-8")
        self.assertIn("google/osv-scanner-action/osv-scanner-action@", sec_snippet)
        self.assertIn("--allow-no-lockfiles", sec_snippet)

        py_snippet = (
            REPO_ROOT / "templates" / "workflows" / "python-jobs.yml.snippet"
        ).read_text(encoding="utf-8")
        self.assertIn("--junitxml=", py_snippet)
        self.assertIn("skipped > 0", py_snippet)

        formal_snippet = (
            REPO_ROOT / "templates" / "workflows" / "formal-jobs.yml.snippet"
        ).read_text(encoding="utf-8")
        self.assertIn("needs.naming.outputs.run_formal == 'true'", formal_snippet)
        self.assertIn("actions/setup-node@", formal_snippet)
        self.assertIn("actions/setup-java@", formal_snippet)
        self.assertIn("774020b648a887f511d040fd564a8223c62a996b80f8dc50ea24d8630235be51", formal_snippet)
        self.assertIn("936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88", formal_snippet)
        self.assertIn("-metadir", formal_snippet)
        self.assertIn("error: Invariant violated", formal_snippet)
        self.assertIn('\n          for obs in "${observations[@]}"; do', formal_snippet)
        self.assertIn('\n          for mutant_step in "${mutant_steps[@]}"; do', formal_snippet)
        self.assertIn('if [[ "${#observations[@]}" -lt 1 || "${#mutant_steps[@]}" -lt 1 ]]; then', formal_snippet)


if __name__ == "__main__":
    unittest.main()
