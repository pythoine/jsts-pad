#!/usr/bin/env python3
from __future__ import annotations

import unittest

from jsts_pad.preference_state import PersistenceFailureGuard, SharedPreferenceState


class SharedPreferenceStateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = {
            "layout_mode": 1,
            "dark_editor": True,
            "library_sidebar_position": "left",
            "favourite_library_items": ["js:console-log"],
            "custom_snippets": [],
            "custom_templates": [],
            "default_new_type": "ask",
            "default_new_template": "",
        }

    def test_unrelated_stale_window_change_does_not_erase_new_favourite(self):
        store = SharedPreferenceState(self.base)
        a = store.snapshot()
        b = store.snapshot()
        a["favourite_library_items"].append("js:fetch")
        merged, changed = store.commit(a, self.base)
        self.assertEqual(changed, {"favourite_library_items"})
        self.assertIn("js:fetch", merged["favourite_library_items"])
        b["layout_mode"] = 4
        merged, changed = store.commit(b, self.base)
        self.assertEqual(changed, {"layout_mode"})
        self.assertEqual(merged["layout_mode"], 4)
        self.assertIn("js:fetch", merged["favourite_library_items"])

    def test_stale_window_does_not_resurrect_removed_favourite(self):
        store = SharedPreferenceState(self.base)
        stale = store.snapshot()
        removal = store.snapshot()
        removal["favourite_library_items"] = []
        store.commit(removal, self.base)
        stale["dark_editor"] = False
        merged, _changed = store.commit(stale, self.base)
        self.assertEqual(merged["favourite_library_items"], [])
        self.assertFalse(merged["dark_editor"])

    def test_custom_snippet_and_template_survive_unrelated_changes(self):
        store = SharedPreferenceState(self.base)
        stale = store.snapshot()
        library = store.snapshot()
        library["custom_snippets"] = [{"key": "user:one", "name": "One"}]
        library["custom_templates"] = [{"template_id": "user:t1", "name": "T1"}]
        store.commit(library, self.base)
        stale["library_sidebar_position"] = "right"
        merged, _changed = store.commit(stale, self.base)
        self.assertEqual(merged["custom_snippets"], library["custom_snippets"])
        self.assertEqual(merged["custom_templates"], library["custom_templates"])
        self.assertEqual(merged["library_sidebar_position"], "right")

    def test_default_document_change_survives_unrelated_stale_save(self):
        store = SharedPreferenceState(self.base)
        stale = store.snapshot()
        defaults = store.snapshot()
        defaults["default_new_type"] = "typescript"
        defaults["default_new_template"] = "typescript:module"
        store.commit(defaults, self.base)
        stale["layout_mode"] = 2
        merged, _changed = store.commit(stale, self.base)
        self.assertEqual(merged["default_new_type"], "typescript")
        self.assertEqual(merged["default_new_template"], "typescript:module")

    def test_last_explicit_change_wins_for_same_scalar(self):
        store = SharedPreferenceState(self.base)
        a = store.snapshot()
        b = store.snapshot()
        a["library_sidebar_position"] = "right"
        store.commit(a, self.base)
        b["library_sidebar_position"] = "disabled"
        merged, changed = store.commit(b, self.base)
        self.assertEqual(changed, {"library_sidebar_position"})
        self.assertEqual(merged["library_sidebar_position"], "disabled")

    def test_snapshots_are_deep_copies(self):
        store = SharedPreferenceState(self.base)
        snapshot = store.snapshot()
        snapshot["favourite_library_items"].append("mutated-only-in-copy")
        self.assertNotIn("mutated-only-in-copy", store.snapshot()["favourite_library_items"])


class PersistenceFailureGuardTests(unittest.TestCase):
    def test_reports_once_until_success_then_can_report_again(self):
        guard = PersistenceFailureGuard()
        path = "/tmp/jsts-pad.json"
        self.assertTrue(guard.record_failure(path))
        self.assertFalse(guard.record_failure(path))
        self.assertTrue(guard.is_failed(path))
        guard.record_success(path)
        self.assertFalse(guard.is_failed(path))
        self.assertTrue(guard.record_failure(path))

    def test_paths_are_independent(self):
        guard = PersistenceFailureGuard()
        self.assertTrue(guard.record_failure("/tmp/a.json"))
        self.assertTrue(guard.record_failure("/tmp/b.json"))
        self.assertFalse(guard.record_failure("/tmp/a.json"))


if __name__ == "__main__":
    unittest.main()
