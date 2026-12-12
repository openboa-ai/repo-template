"""Integrity tests for canonical multi-language coding contracts and starter templates."""

from __future__ import annotations

import ast
import importlib.util
import json
import pathlib
import tempfile
import tomllib
import unittest

import initialize

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
CODING_DIR = REPO_ROOT / "templates" / "coding"


def _load_python_arch_template():
    path = CODING_DIR / "python-test_architecture.py"
    spec = importlib.util.spec_from_file_location("python_test_architecture_template", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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

    def test_starter_configs_parse_cleanly(self) -> None:
        pyproject = tomllib.loads(
            (CODING_DIR / "python-pyproject.toml").read_text(encoding="utf-8")
        )
        self.assertEqual(pyproject["tool"]["ruff"]["lint"]["pylint"]["max-statements"], 40)
        self.assertEqual(pyproject["tool"]["ruff"]["lint"]["mccabe"]["max-complexity"], 10)
        ruff_select = set(pyproject["tool"]["ruff"]["lint"]["select"])
        self.assertTrue({"PGH003", "PGH004", "PT", "TID252", "BLE001"} <= ruff_select)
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

        ts_arch = (CODING_DIR / "typescript-architecture.test.ts").read_text(encoding="utf-8")
        self.assertIn("ts.getLeadingCommentRanges", ts_arch)
        self.assertIn("LAYER_RANK", ts_arch)
        self.assertNotIn("ts.createScanner", ts_arch)

    def test_python_architecture_template_catches_adversarial_bypasses(self) -> None:
        mod = _load_python_arch_template()
        with tempfile.TemporaryDirectory() as tmp:
            src = pathlib.Path(tmp) / "src"
            core = src / "core"
            core.mkdir(parents=True)

            # 1. Suppression without space, flake8/mypy/ruff disable, typing.Any attribute
            ti = "#" + "type: ignore"
            fl = "#" + " flake8: noqa"
            (core / "a.py").write_text(
                f"{fl}\nimport typing as t\nfrom typing_extensions import Any\nx: t.Any = 1  {ti}\n",
                encoding="utf-8",
            )
            any_hits = mod.check_any_and_suppressions(src)
            self.assertGreaterEqual(len(any_hits), 4)

            # 2. Float money in function arg and self attribute
            (core / "b.py").write_text(
                "class Ledger:\n"
                "    def record(self, amount_micros: float) -> None:\n"
                "        self.fee_cents: float = amount_micros\n",
                encoding="utf-8",
            )
            self.assertEqual(len(mod.check_float_money_fields(src)), 2)

            # 3. Aliased from-import suppress(builtins.Exception)
            (core / "c.py").write_text(
                "import builtins\n"
                "from contextlib import suppress as ignore_all\n"
                "with ignore_all(builtins.Exception):\n"
                "    pass\n",
                encoding="utf-8",
            )
            self.assertEqual(len(mod.check_broad_suppress(src)), 1)

            # 4. ALL_CAPS mutable dict global, dict() call, and comprehension global
            (core / "d.py").write_text(
                "CACHE: dict[str, int] = {}\nitems = list()\nCOMP = {k: k for k in range(3)}\n",
                encoding="utf-8",
            )
            self.assertEqual(len(mod.check_mutable_module_globals(src)), 3)

            # 5. Dotted datetime.datetime.now, aliased os.environ, and from-imported time_ns
            (core / "e.py").write_text(
                "import datetime\n"
                "import os as _os\n"
                "from time import time_ns\n"
                "def leak() -> object:\n"
                "    return (datetime.datetime.now(datetime.UTC), _os.environ, time_ns())\n",
                encoding="utf-8",
            )
            self.assertEqual(len(mod.check_pure_core_clock_and_env(src)), 3)

            # 6. Ancestor dir named `core` must not falsely trigger on non-core adapters
            outer_core = pathlib.Path(tmp) / "core" / "svc" / "src" / "adapters"
            outer_core.mkdir(parents=True)
            (outer_core / "cfg.py").write_text(
                "import os\nPORT = os.getenv('PORT')\n", encoding="utf-8"
            )
            self.assertEqual(mod.check_pure_core_clock_and_env(outer_core.parent), [])

            # 6. DAG import extraction catches `from pkg import sub` and relative imports
            tree = ast.parse("from mypkg import adapters\nfrom .. import secret\n")
            extracted = [target for _, target in mod.extract_package_imports(tree, "mypkg")]
            self.assertIn("mypkg.adapters", extracted)
            self.assertTrue(any(item.startswith("<relative:") for item in extracted))


if __name__ == "__main__":
    unittest.main()
