#!/usr/bin/env python3
from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsts_pad.library_catalog import builtins_for_language
from jsts_pad.text_safety import MAX_DOCUMENT_CHARACTERS

ROOT = Path(__file__).resolve().parents[3]
PKG = ROOT / "jsts_pad"


class AuditClosureTests(unittest.TestCase):
    def test_library_counts_still_match_public_contract(self):
        self.assertEqual(len(builtins_for_language("javascript")), 97)
        self.assertEqual(len(builtins_for_language("typescript")), 145)
        self.assertEqual(len(builtins_for_language("jsx")), 139)
        self.assertEqual(len(builtins_for_language("tsx")), 213)

    def test_document_growth_claim_has_current_guards(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("Paste and document growth are bounded", readme)
        self.assertEqual(MAX_DOCUMENT_CHARACTERS, 25 * 1024 * 1024)
        editor = (PKG / "code_editor.py").read_text(encoding="utf-8")
        app = (PKG / "app.py").read_text(encoding="utf-8")
        for token in (
            'self._reject_document_growth("Typing")',
            'self._reject_document_growth("Input")',
            'self._reject_document_growth("New line")',
            'self._reject_document_growth("Indentation")',
            'self._reject_document_growth("Commenting")',
            "if not self.can_insert_text(text, cursor):",
        ):
            self.assertIn(token, editor)
        self.assertIn("if not self.editor.can_insert_text(insertion, cursor):", app)

    def test_current_qa_is_authoritative_and_old_conflicts_are_historical(self):
        qa = (PKG / "docs/QA.md").read_text(encoding="utf-8")
        current = qa.index("## Current 0.2.9 acceptance — authoritative")
        historical = qa.index("## Historical release-specific QA records — not current acceptance")
        self.assertLess(current, historical)
        self.assertIn("only hides the sidebar", qa[current:historical])
        self.assertIn("Open in External Editor** (`Ctrl+Shift+E`)", qa[current:historical])
        self.assertIn("Properties** / **Delete File** have no shortcut", qa[current:historical])
        obsolete = "Click × and confirm the View choice becomes **Floating Only**"
        self.assertIn(obsolete, qa)
        self.assertGreater(qa.index(obsolete), historical)


    def test_current_facing_internal_docs_are_reconciled(self):
        internal = (PKG / "docs/README.md").read_text(encoding="utf-8")
        security = (PKG / "docs/SECURITY_AUDIT.md").read_text(encoding="utf-8")
        themes = (PKG / "docs/APPEARANCE.md").read_text(encoding="utf-8")
        self.assertIn("Version: **0.2.9**", internal)
        self.assertFalse((PKG / "docs/BUILDING.md").exists())
        self.assertIn("JSTS Pad 0.2.9 intentionally minimizes execution surface.", security)
        self.assertNotIn("experimental source release", security)
        self.assertIn("application chrome only", themes)
        self.assertIn("View → Dark Editor", themes)

    def test_scope_and_dependencies_remain_editor_only(self):
        requirements = (PKG / "requirements.txt").read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(requirements, ["PyQt6>=6.6,<7"])
        app = (PKG / "app.py").read_text(encoding="utf-8").lower()
        for forbidden in (
            '"run javascript"',
            '"run typescript"',
            '"preview in default browser"',
            "node_command",
            "npm_command",
        ):
            self.assertNotIn(forbidden, app)

    def test_component_identity_and_source_root_contract(self):
        self.assertEqual(
            {path.name for path in ROOT.iterdir()},
            {"README.md", "LICENSE", "main.py", "suite-pythoine-component.json", "jsts_pad"},
        )
        component = json.loads((ROOT / "suite-pythoine-component.json").read_text(encoding="utf-8"))
        self.assertEqual(component["id"], "jsts-pad")
        self.assertEqual(component["extensions"], [".js", ".mjs", ".cjs", ".ts", ".mts", ".cts", ".jsx", ".tsx"])


if __name__ == "__main__":
    unittest.main()
