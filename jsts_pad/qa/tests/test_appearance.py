#!/usr/bin/env python3
from __future__ import annotations
import hashlib, unittest
from pathlib import Path
from jsts_pad.appearance import migrate_appearance_theme

ROOT=Path(__file__).resolve().parents[3]
PKG=ROOT/'jsts_pad'

class AppearanceTests(unittest.TestCase):
    def test_r026_approved_qss_moved_byte_identical(self):
        dark=PKG/'assets/styles/breeze-dark.qss'; light=PKG/'assets/styles/breeze-light.qss'
        self.assertTrue(dark.is_file()); self.assertTrue(light.is_file())
        self.assertEqual(hashlib.sha256(dark.read_bytes()).hexdigest(),'f24d6927703fef40ddf92bdebb37c0b512e9eb63252ea1309cc364f47ed1a05d')
        self.assertEqual(hashlib.sha256(light.read_bytes()).hexdigest(),'c1c6626299e8a79616ccd6206404a9532783377225d360a477fceafd9d783d24')
        self.assertFalse((PKG/'packaging').exists())

    def test_r026_preference_migration(self):
        self.assertEqual(migrate_appearance_theme({'appearance_theme':'dark'},running_as_appimage=False),'dark')
        self.assertEqual(migrate_appearance_theme({'appearance_theme':'system'},running_as_appimage=True),'system')
        self.assertEqual(migrate_appearance_theme({'appimage_theme':'light'},running_as_appimage=False),'light')
        self.assertEqual(migrate_appearance_theme({'appimage_theme':'dark'},running_as_appimage=False),'system')
        self.assertEqual(migrate_appearance_theme({'appimage_theme':'dark'},running_as_appimage=True),'dark')
        self.assertEqual(migrate_appearance_theme({'appimage_dark_mode':False},running_as_appimage=True),'light')
        self.assertEqual(migrate_appearance_theme({'appimage_dark_mode':True},running_as_appimage=False),'system')

    def test_r028_source_contains_no_bundled_packaging(self):
        self.assertFalse((PKG/'packaging').exists())
        self.assertFalse((PKG/'docs/BUILDING.md').exists())

    def test_r026_runtime_resource_contract_is_package_owned(self):
        text=(PKG/'runtime_paths.py').read_text()
        self.assertIn('style_root = self.resource_root / "styles"',text)
        self.assertNotIn('packaging/appimage/styles',text)
        self.assertNotIn('JSTS_PAD_APPIMAGE_THEME',(PKG/'app.py').read_text())

    def test_r026_runtime_contract_is_application_owned(self):
        app=(PKG/'app.py').read_text()
        self.assertIn('"appearance_theme": self.appearance_theme',app)
        self.assertIn('def apply_appearance_theme',app)
        self.assertIn('def set_appearance_theme',app)
        self.assertIn('self.appearance_menu = self.view_menu.addMenu("Appearance")',app)
        self.assertIn('"--appearance"',app)
        self.assertIn('"--appimage-theme"',app)
        self.assertNotIn('JSTS_PAD_APPIMAGE_THEME',app)
        block=app[app.index('    def apply_appearance_theme'):app.index('    def set_appearance_theme')]
        self.assertNotIn('set_color_scheme',block)


    def test_r026_launch_override_is_not_persisted(self):
        app=(PKG/'app.py').read_text()
        payload=app[app.index('    def _preference_payload'):app.index('    def _read_preference_file')]
        self.assertIn('"appearance_theme": self.appearance_theme',payload)
        self.assertNotIn('appearance_theme_override',payload)
        self.assertIn('data.pop("appimage_theme", None)',app)
        self.assertIn('data.pop("appimage_dark_mode", None)',app)
        self.assertIn('application.setProperty("jsts_pad_appearance_override", arguments.appearance)',app)

if __name__=='__main__': unittest.main()
