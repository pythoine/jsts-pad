#!/usr/bin/env python3
from __future__ import annotations
import os, sys, tempfile, types, unittest
from pathlib import Path
from unittest import mock
try:
    import PyQt6.QtCore  # noqa
except ModuleNotFoundError:
    qtcore=types.ModuleType('PyQt6.QtCore')
    class Signal:
        def emit(self,*a,**k): pass
    class QObject:
        def __init__(self,*a,**k): pass
    class QProcess: pass
    class QProcessEnvironment:
        @staticmethod
        def systemEnvironment(): return QProcessEnvironment()
        def remove(self,*a): pass
        def insert(self,*a): pass
    qtcore.QObject=QObject; qtcore.QProcess=QProcess; qtcore.QProcessEnvironment=QProcessEnvironment; qtcore.pyqtSignal=lambda *a,**k: Signal()
    package=types.ModuleType('PyQt6'); package.QtCore=qtcore
    sys.modules.setdefault('PyQt6',package); sys.modules.setdefault('PyQt6.QtCore',qtcore)
from jsts_pad.runtime_launcher import LaunchCommand, RuntimeLauncher
from jsts_pad.runtime_paths import RuntimePaths

class RuntimeLauncherTests(unittest.TestCase):
    def paths(self,root): return RuntimePaths(root,root/'jsts_pad',root/'jsts_pad/assets',root/'config',False,False)

    def test_http_only_url(self):
        with tempfile.TemporaryDirectory() as d:
            launcher=RuntimeLauncher(self.paths(Path(d)))
            with mock.patch.object(launcher,'start_detached') as detached:
                self.assertFalse(launcher.open_url('javascript:alert(1)')); self.assertFalse(launcher.open_url('file:///tmp/x'))
            detached.assert_not_called()

    def test_linux_open_path_prefers_xdg_open(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.js'; p.write_text('x')
            launcher=RuntimeLauncher(self.paths(root))
            def resolve(name): return '/usr/bin/xdg-open' if name == 'xdg-open' else None
            with mock.patch.object(sys,'platform','linux'), mock.patch.object(launcher,'_resolve_executable',side_effect=resolve), mock.patch.object(launcher,'start_detached',return_value=True) as detached:
                self.assertTrue(launcher.open_path(p))
            self.assertEqual(detached.call_args.args[0],LaunchCommand('/usr/bin/xdg-open',(str(p),)))

    def test_linux_open_path_falls_back_to_gio(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.js'; p.write_text('x')
            launcher=RuntimeLauncher(self.paths(root))
            def resolve(name): return '/usr/bin/gio' if name == 'gio' else None
            with mock.patch.object(sys,'platform','linux'), mock.patch.object(launcher,'_resolve_executable',side_effect=resolve), mock.patch.object(launcher,'start_detached',return_value=True) as detached:
                self.assertTrue(launcher.open_path(p))
            self.assertEqual(detached.call_args.args[0],LaunchCommand('/usr/bin/gio',('open',str(p))))

    def test_windows_open_path_uses_native_shell_not_xdg(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.js'; p.write_text('x')
            launcher=RuntimeLauncher(self.paths(root))
            with mock.patch.object(sys,'platform','win32'), \
                 mock.patch.object(os,'startfile',create=True) as startfile, \
                 mock.patch.object(launcher,'_desktop_open_command') as desktop:
                self.assertTrue(launcher.open_path(p))
            startfile.assert_called_once_with(str(p)); desktop.assert_not_called()

    def test_windows_open_url_uses_native_shell_and_retains_scheme_guard(self):
        with tempfile.TemporaryDirectory() as d:
            launcher=RuntimeLauncher(self.paths(Path(d)))
            with mock.patch.object(sys,'platform','win32'), mock.patch.object(os,'startfile',create=True) as startfile:
                self.assertTrue(launcher.open_url('https://github.com/pythoine/jsts-pad'))
                self.assertFalse(launcher.open_url('file:///C:/tmp/x'))
                self.assertFalse(launcher.open_url('javascript:alert(1)'))
            startfile.assert_called_once_with('https://github.com/pythoine/jsts-pad')

    def test_external_editor_override_is_argument_safe(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.js'; p.write_text('x')
            launcher=RuntimeLauncher(self.paths(root))
            with mock.patch.object(sys,'platform','linux'), mock.patch.dict(os.environ,{'JSTS_PAD_EDITOR':'editor --new-window'},clear=False), mock.patch.object(launcher,'_resolve_executable',return_value='/usr/bin/editor'), mock.patch.object(launcher,'start_detached',return_value=True) as detached:
                self.assertTrue(launcher.open_in_external_editor(p))
            command=detached.call_args.args[0]
            self.assertEqual(command, LaunchCommand('/usr/bin/editor',('--new-window',str(p)),p.parent))

    def test_windows_override_preserves_quoted_path_and_arguments(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.ts'; p.write_text('x')
            launcher=RuntimeLauncher(self.paths(root))
            override=r'"C:\Program Files\Example Editor\editor.exe" --new-window'
            resolved=r'C:\Program Files\Example Editor\editor.exe'
            with mock.patch.object(sys,'platform','win32'), mock.patch.dict(os.environ,{'JSTS_PAD_EDITOR':override},clear=False), \
                 mock.patch.object(launcher,'_resolve_executable',side_effect=lambda name: resolved if name == resolved else None), \
                 mock.patch.object(launcher,'start_detached',return_value=True) as detached:
                self.assertTrue(launcher.open_in_external_editor(p))
            self.assertEqual(detached.call_args.args[0],LaunchCommand(resolved,('--new-window',str(p)),p.parent))

    def test_windows_override_parser_preserves_backslashes(self):
        command=r'"C:\Program Files\Example Editor\editor.exe" --flag "C:\Temp\with space"'
        self.assertEqual(
            RuntimeLauncher._split_windows_command_line(command),
            [r'C:\Program Files\Example Editor\editor.exe','--flag',r'C:\Temp\with space'],
        )
        with self.assertRaises(ValueError):
            RuntimeLauncher._split_windows_command_line(r'"C:\Program Files\broken.exe')

    def test_external_editor_prefers_known_editor_before_desktop(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.js'; p.write_text('x')
            launcher=RuntimeLauncher(self.paths(root))
            def resolve(name):
                return '/usr/bin/kate' if name == 'kate' else ('/usr/bin/xdg-open' if name == 'xdg-open' else None)
            with mock.patch.object(sys,'platform','linux'), mock.patch.dict(os.environ,{'JSTS_PAD_EDITOR':''},clear=False), \
                 mock.patch.object(launcher,'_resolve_executable',side_effect=resolve), \
                 mock.patch.object(launcher,'_query_default_desktop_id',return_value='other.desktop') as query, \
                 mock.patch.object(launcher,'start_detached',return_value=True) as detached:
                self.assertTrue(launcher.open_in_external_editor(p))
            command=detached.call_args.args[0]
            self.assertEqual(command.program,'/usr/bin/kate')
            query.assert_not_called()

    def test_windows_known_editor_uses_notepad_without_desktop_association(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.js'; p.write_text('x')
            launcher=RuntimeLauncher(self.paths(root))
            notepad=r'C:\Windows\System32\notepad.exe'
            def resolve(name): return notepad if name == 'notepad.exe' else None
            with mock.patch.object(sys,'platform','win32'), mock.patch.dict(os.environ,{'JSTS_PAD_EDITOR':''},clear=False), \
                 mock.patch.object(launcher,'_resolve_executable',side_effect=resolve), \
                 mock.patch.object(launcher,'_verified_desktop_editor_command') as desktop, \
                 mock.patch.object(launcher,'start_detached',return_value=True) as detached:
                self.assertTrue(launcher.open_in_external_editor(p))
            self.assertEqual(detached.call_args.args[0],LaunchCommand(notepad,(str(p),),p.parent))
            desktop.assert_not_called()

    def test_external_editor_rejects_jsts_desktop_association(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.js'; p.write_text('x')
            launcher=RuntimeLauncher(self.paths(root))
            def resolve(name):
                if name == 'xdg-open': return '/usr/bin/xdg-open'
                return None
            with mock.patch.object(sys,'platform','linux'), mock.patch.dict(os.environ,{'JSTS_PAD_EDITOR':''},clear=False), \
                 mock.patch.object(launcher,'_resolve_executable',side_effect=resolve), \
                 mock.patch.object(launcher,'_query_default_desktop_id',return_value='jsts-pad.desktop'), \
                 mock.patch.object(launcher,'start_detached',return_value=True) as detached:
                self.assertFalse(launcher.open_in_external_editor(p))
            detached.assert_not_called()

    def test_external_editor_uses_verified_desktop_as_last_linux_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.js'; p.write_text('x')
            launcher=RuntimeLauncher(self.paths(root))
            def resolve(name):
                if name == 'xdg-open': return '/usr/bin/xdg-open'
                return None
            with mock.patch.object(sys,'platform','linux'), mock.patch.dict(os.environ,{'JSTS_PAD_EDITOR':''},clear=False), \
                 mock.patch.object(launcher,'_resolve_executable',side_effect=resolve), \
                 mock.patch.object(launcher,'_query_default_desktop_id',return_value='org.gnome.TextEditor.desktop'), \
                 mock.patch.object(launcher,'start_detached',return_value=True) as detached:
                self.assertTrue(launcher.open_in_external_editor(p))
            self.assertEqual(detached.call_args.args[0], LaunchCommand('/usr/bin/xdg-open',(str(p),)))

    def test_explicit_override_cannot_point_to_jsts_itself(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.js'; p.write_text('x')
            launcher=RuntimeLauncher(self.paths(root))
            with mock.patch.object(sys,'platform','linux'), mock.patch.dict(os.environ,{'JSTS_PAD_EDITOR':'jsts-pad'},clear=False), \
                 mock.patch.object(launcher,'_resolve_executable',side_effect=lambda name: '/usr/bin/jsts-pad' if name == 'jsts-pad' else None), \
                 mock.patch.object(launcher,'start_detached',return_value=True) as detached:
                self.assertFalse(launcher.open_in_external_editor(p))
            detached.assert_not_called()

    def test_windows_explicit_override_cannot_point_to_jsts_itself(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.js'; p.write_text('x')
            launcher=RuntimeLauncher(self.paths(root))
            jsts=r'C:\Program Files\JSTS Pad\jsts-pad.exe'
            with mock.patch.object(sys,'platform','win32'), mock.patch.dict(os.environ,{'JSTS_PAD_EDITOR':f'"{jsts}"'},clear=False), \
                 mock.patch.object(launcher,'_resolve_executable',return_value=jsts), \
                 mock.patch.object(launcher,'start_detached',return_value=True) as detached:
                self.assertFalse(launcher.open_in_external_editor(p))
            detached.assert_not_called()

    def test_no_shell_execution_in_runtime_launcher(self):
        src=(Path(__file__).resolve().parents[2]/'runtime_launcher.py').read_text()
        self.assertNotIn('shell=True',src)
        self.assertNotIn('os.system(',src)
        self.assertNotIn('cmd.exe',src.lower())
        self.assertNotIn('powershell',src.lower())

    def test_no_script_execution_api(self):
        forbidden={'run','launch_script','run_script','python_command','shell_command','script_command','terminal_command','node_command','npm_command'}
        self.assertTrue(forbidden.isdisjoint(set(dir(RuntimeLauncher))))

    def test_appimage_sanitizer_no_longer_needs_theme_variable(self):
        src=(Path(__file__).resolve().parents[2]/'runtime_launcher.py').read_text()
        self.assertNotIn('JSTS_PAD_APPIMAGE_THEME',src); self.assertIn('APPIMAGE_ORIGINAL_PATH',src)

if __name__ == "__main__": unittest.main()
