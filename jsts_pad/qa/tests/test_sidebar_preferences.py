"""Real Qt regression tests for the 0.3.0 Library sidebar corrective.

Use isolated preferences and Qt's offscreen platform. Skip cleanly if PyQt6
is unavailable; the dependency-free source gates still run.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

try:
    from PyQt6.QtCore import QCoreApplication, QEvent, Qt
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import QApplication
except ImportError:
    QApplication = None
else:
    from jsts_pad import app


@unittest.skipIf(QApplication is None, "PyQt6 unavailable")
class SidebarQtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.qt = QApplication.instance() or QApplication([])
        cls.qt.setQuitOnLastWindowClosed(False)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.env = patch.dict(os.environ, {"HOME": self.temp.name, "APPDATA": self.temp.name})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.path = app.RuntimePaths.detect(Path(app.__file__).parents[1] / "main.py").config_path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.windows = []
        app.PREFERENCE_STORES.clear()
        self.addCleanup(self.close_windows)

    def drain(self):
        self.qt.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.qt.processEvents()

    def close_windows(self):
        for window in self.windows:
            window.editor.document().setModified(False)
            window.close()
        self.windows.clear()
        self.drain()
        app.PREFERENCE_STORES.clear()

    def seed(self, **values):
        self.path.write_text(json.dumps(values), encoding="utf-8")

    def saved(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def open_window(self, active=True, initial_file=None):
        window = app.JSTSPadWindow(initial_file=initial_file)
        self.windows.append(window)
        window.show()
        if active and not window.document_active:
            window._create_document("javascript", app.default_template_id("javascript"))
        self.drain()
        return window

    def restart(self, active=True):
        # Closing all windows plus clearing the in-process store emulates a
        # fresh launch: the next constructor must read the actual saved file.
        self.close_windows()
        return self.open_window(active=active)

    def press(self, window, *, shift=False, key=None, modifiers=None):
        if key is None:
            key = Qt.Key.Key_F9
        target = window.library_dialog if window.library_dialog is not None and window.library_dialog.isVisible() else window
        target.activateWindow()
        self.drain()
        focus = target.focusWidget() or target
        QTest.keyClick(focus, key, modifiers if modifiers is not None else (
            Qt.KeyboardModifier.ShiftModifier if shift else Qt.KeyboardModifier.NoModifier
        ))
        self.drain()

    def assert_placement(self, window, side, *, hidden=False):
        self.assertEqual(window.library_sidebar_position, side)
        self.assertTrue(window.library_sidebar_actions[side].isChecked())
        self.assertEqual(window.library_sidebar.isVisible(), side != "disabled" and not hidden)
        if side != "disabled" and not hidden:
            self.assertEqual(window.workspace_splitter.indexOf(window.library_sidebar), 0 if side == "left" else 1)

    def test_close_and_f9_persist_both_sides(self):
        for side in ("left", "right"):
            with self.subTest(side=side):
                self.close_windows()
                self.seed(library_sidebar_position=side)
                window = self.open_window()
                self.assert_placement(window, side)
                QTest.mouseClick(window.library_sidebar.close_sidebar_button, Qt.MouseButton.LeftButton)
                self.drain()
                self.assert_placement(window, side, hidden=True)
                self.assertIs(self.saved()["library_sidebar_hidden"], True)
                window = self.restart()
                self.assert_placement(window, side, hidden=True)
                self.press(window)
                self.assert_placement(window, side)
                self.assertIs(self.saved()["library_sidebar_hidden"], False)
                window = self.restart()
                self.assert_placement(window, side)
                self.press(window)
                self.assert_placement(self.restart(), side, hidden=True)

    def test_start_page_keeps_visibility_and_shortcuts_disabled(self):
        for hidden in (True, False):
            with self.subTest(hidden=hidden):
                self.close_windows()
                self.seed(library_sidebar_position="left", library_sidebar_hidden=hidden)
                window = self.open_window(active=False)
                self.assertFalse(window.library_sidebar.isVisible())
                self.assertFalse(window.library_action.isEnabled())
                self.assertFalse(window.library_cycle_action.isEnabled())
                before = self.path.read_bytes()
                self.press(window)
                self.press(window, shift=True)
                self.assertEqual(self.path.read_bytes(), before)
                self.assertIs(window._library_sidebar_shortcut_hidden, hidden)
                window._create_document("javascript", app.default_template_id("javascript"))
                self.drain()
                self.assert_placement(window, "left", hidden=hidden)

    def test_active_document_on_launch_respects_saved_sidebar(self):
        source = Path(self.temp.name) / "example.ts"
        source.write_text("const answer: number = 42;\n", encoding="utf-8")
        for hidden in (True, False):
            with self.subTest(hidden=hidden):
                self.close_windows()
                self.seed(library_sidebar_position="right", library_sidebar_hidden=hidden)
                window = self.open_window(active=False, initial_file=source)
                self.assertTrue(window.document_active)
                self.assertEqual(window.file_path, source)
                self.assert_placement(window, "right", hidden=hidden)
                self.close_windows()
                self.seed(
                    library_sidebar_position="left", library_sidebar_hidden=hidden,
                    default_new_type="javascript",
                    default_new_template=app.default_template_id("javascript"),
                )
                window = self.open_window(active=False)
                self.assertTrue(window.document_active)
                self.assert_placement(window, "left", hidden=hidden)

    def test_explicit_placement_reopens_hidden_sidebar(self):
        self.seed(library_sidebar_position="right", library_sidebar_hidden=True)
        window = self.open_window()
        window.library_sidebar_actions["left"].trigger()
        self.drain()
        self.assert_placement(window, "left")
        self.assertIs(self.saved()["library_sidebar_hidden"], False)
        self.assert_placement(self.restart(), "left")

    def test_four_stage_cycle_actual_keys_and_dialog_focus(self):
        for app_menu in (True, False):
            with self.subTest(app_menu=app_menu):
                self.close_windows()
                self.seed(library_sidebar_position="left", use_app_menu=app_menu)
                window = self.open_window()
                for side, next_side in (("disabled", "right"), ("right", "right"), ("disabled", "left"), ("left", "left")):
                    self.press(window, shift=True)
                    self.assert_placement(window, side)
                    self.assertEqual(self.saved()["library_cycle_next_sidebar"], next_side)
                    if side == "disabled":
                        self.assertTrue(window.library_dialog.isVisible())
                        self.assertIn(window.library_cycle_action, window.library_dialog.actions())
                    else:
                        self.assertIsNone(window.library_dialog)

    def test_cycle_direction_survives_restart_and_manual_floating_choice(self):
        self.seed(library_sidebar_position="left")
        window = self.open_window()
        self.press(window, shift=True)
        window = self.restart()
        self.assert_placement(window, "disabled")
        self.press(window, shift=True)
        self.assert_placement(window, "right")
        window.library_sidebar_actions["disabled"].trigger()
        self.assertEqual(self.saved()["library_cycle_next_sidebar"], "left")
        self.press(self.restart(), shift=True)
        self.assert_placement(self.windows[-1], "left")

    def test_default_floating_and_f9_from_floating_focus(self):
        self.seed(library_sidebar_position="disabled")
        window = self.open_window()
        self.press(window)
        self.assertTrue(window.library_dialog.isVisible())
        self.press(window)
        self.assertIsNone(window.library_dialog)
        self.assertEqual(window.library_sidebar_position, "disabled")
        self.press(window, shift=True)
        self.assert_placement(window, "left")

    def test_invalid_preferences_default_safely(self):
        for value in (None, "true", 1, []):
            with self.subTest(value=value):
                self.close_windows()
                self.seed(library_sidebar_position="right", library_sidebar_hidden=value, library_cycle_next_sidebar=value)
                window = self.open_window()
                self.assertIs(window._library_sidebar_shortcut_hidden, False)
                self.assertEqual(window.library_cycle_next_sidebar, "left")
                self.assert_placement(window, "right")

    def test_shared_window_saves_do_not_resurrect_hidden_sidebar(self):
        self.seed(library_sidebar_position="left", future_key="preserved")
        first = self.open_window()
        second = self.open_window()
        first.close_library_sidebar()
        self.drain()
        self.assert_placement(first, "left", hidden=True)
        self.assert_placement(second, "left", hidden=True)
        second.word_wrap = True
        second._save_preferences()
        self.assertIs(self.saved()["library_sidebar_hidden"], True)
        self.assertIs(self.saved()["word_wrap"], True)
        self.assertEqual(self.saved()["future_key"], "preserved")
        self.assert_placement(self.restart(), "left", hidden=True)

    def test_old_ctrl_l_no_longer_toggles_and_hidden_cycle_reveals(self):
        self.seed(library_sidebar_position="left", library_sidebar_hidden=True)
        window = self.open_window()
        self.press(window, key=Qt.Key.Key_L, modifiers=Qt.KeyboardModifier.ControlModifier)
        self.assert_placement(window, "left", hidden=True)
        self.press(window, shift=True)
        self.assert_placement(window, "disabled")
        self.press(window, shift=True)
        self.assert_placement(window, "right")
        self.assertIs(self.saved()["library_sidebar_hidden"], False)


if __name__ == "__main__":
    unittest.main()
