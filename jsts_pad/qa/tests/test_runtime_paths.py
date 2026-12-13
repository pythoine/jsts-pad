#!/usr/bin/env python3
from __future__ import annotations
import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from jsts_pad.runtime_paths import RuntimePaths

class RuntimePathsTests(unittest.TestCase):
    def test_linux_paths_no_legacy_import(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'jsts_pad').mkdir(); home=root/'home'
            with patch.object(sys,'platform','linux'), patch.object(Path,'home',return_value=home), patch.dict(os.environ,{},clear=True):
                paths=RuntimePaths.detect(root/'main.py')
            self.assertEqual(paths.config_path, home/'.config/brunonlinespace/jsts-pad/jsts-pad.json')
            self.assertEqual(paths.legacy_config_paths, ())
            self.assertEqual(paths.icon_path, root/'jsts_pad/assets/icons/jsts-pad.png')
    def test_windows_paths(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'jsts_pad').mkdir(); appdata=root/'AppData/Roaming'
            with patch.object(sys,'platform','win32'), patch.dict(os.environ,{'APPDATA':str(appdata)},clear=True):
                paths=RuntimePaths.detect(root/'main.py')
            self.assertEqual(paths.config_path, appdata/'brunonlinespace/jsts-pad/jsts-pad.json')
    def test_source_appearance_paths_are_package_relative(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); styles=root/'jsts_pad/assets/styles'; styles.mkdir(parents=True)
            (styles/'breeze-dark.qss').write_text('dark')
            (styles/'breeze-light.qss').write_text('light')
            with patch.dict(os.environ,{},clear=True):
                paths=RuntimePaths.detect(root/'main.py')
            self.assertFalse(paths.running_as_appimage)
            self.assertEqual(paths.appearance_theme_paths['dark'], styles/'breeze-dark.qss')
            self.assertEqual(paths.appearance_theme_paths['light'], styles/'breeze-light.qss')

    def test_appearance_theme_paths_need_both_files(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); styles=root/'jsts_pad/assets/styles'; styles.mkdir(parents=True)
            (styles/'breeze-dark.qss').write_text('x')
            self.assertEqual(RuntimePaths.detect(root/'main.py').appearance_theme_paths,{})
            (styles/'breeze-light.qss').write_text('x')
            self.assertEqual(set(RuntimePaths.detect(root/'main.py').appearance_theme_paths),{'dark','light'})


    def test_r019_source_documentation_is_root_readme(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'jsts_pad').mkdir(); readme=root/'README.md'; readme.write_text('public')
            with patch.dict(os.environ,{},clear=True):
                paths=RuntimePaths.detect(root/'main.py')
            self.assertEqual(paths.documentation_path,readme.resolve())

    def test_r019_appimage_documentation_falls_back_to_packaged_public_readme(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'jsts_pad').mkdir(); appdir=root/'AppDir'
            readme=appdir/'usr/share/doc/jsts-pad/README.md'; readme.parent.mkdir(parents=True); readme.write_text('public')
            with patch.dict(os.environ,{'APPDIR':str(appdir)},clear=True):
                documentation_path=RuntimePaths.detect(root/'main.py').documentation_path
            self.assertEqual(documentation_path,readme.resolve())

if __name__ == "__main__": unittest.main()
