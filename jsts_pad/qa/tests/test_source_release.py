#!/usr/bin/env python3
from __future__ import annotations
import hashlib, json, os, struct, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
PKG=ROOT/'jsts_pad'

class SourceReleaseTests(unittest.TestCase):
    def test_portable_outer_tree(self):
        self.assertEqual(
            {p.name for p in ROOT.iterdir()},
            {'README.md','LICENSE','main.py','suite-pythoine-component.json','jsts_pad'},
        )

    def test_packaging_is_absent(self):
        self.assertFalse((PKG/'packaging').exists())
        self.assertFalse((PKG/'docs/BUILDING.md').exists())
        self.assertNotIn('## Building the AppImage',(ROOT/'README.md').read_text(encoding='utf-8'))
        self.assertNotIn('jsts_pad/packaging/',(ROOT/'README.md').read_text(encoding='utf-8'))

    def test_root_license_is_authoritative_and_preserved(self):
        license_path=ROOT/'LICENSE'
        self.assertTrue(license_path.is_file())
        self.assertFalse((PKG/'LICENSE').exists())
        self.assertEqual(
            hashlib.sha256(license_path.read_bytes()).hexdigest(),
            '3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986',
        )

    def test_root_public_readme_contract(self):
        text=(ROOT/'README.md').read_text(encoding='utf-8')
        self.assertIn('Current release: **0.2.9**',text)
        self.assertIn('Repository: <https://github.com/pythoine/jsts-pad>',text)
        links=text[text.index('## Links'):]
        expected=[
            '- JSTS Pad: <https://github.com/pythoine/jsts-pad>',
            '- Issues: <https://github.com/pythoine/jsts-pad/issues>',
            '- Suite Pythoine: <https://github.com/pythoine/suite>',
            '- Publisher: <https://github.com/brunonlinespace/>',
        ]
        positions=[links.index(item) for item in expected]
        self.assertEqual(positions,sorted(positions))
        self.assertNotIn('GitHub profile:',links)
        self.assertIn('See root `LICENSE`',text)

    def test_suite_component_manifest(self):
        data=json.loads((ROOT/'suite-pythoine-component.json').read_text(encoding='utf-8'))
        self.assertEqual(data['id'],'jsts-pad')
        self.assertEqual(data['version'],'0.2.9')
        self.assertEqual(data['repository'],'https://github.com/pythoine/jsts-pad')
        self.assertEqual(data['portable_command'],['main.py'])
        self.assertEqual(data['desktop_id'],'jsts-pad')
        self.assertEqual(data['appstream_id'],'io.github.brunonlinespace.jsts-pad')

    def test_dependency_free_version_probe(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            env=os.environ.copy()
            env.update({
                'HOME': temp_dir,
                'XDG_CONFIG_HOME': str(Path(temp_dir)/'.config'),
                'XDG_CACHE_HOME': str(Path(temp_dir)/'.cache'),
                'XDG_DATA_HOME': str(Path(temp_dir)/'.local/share'),
                'PYTHONDONTWRITEBYTECODE': '1',
            })
            result=subprocess.run(
                [sys.executable,'-S',str(ROOT/'main.py'),'--version'],
                cwd=temp_dir,env=env,text=True,capture_output=True,timeout=15,check=False,
            )
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(result.stdout,'JSTS Pad 0.2.9\n')
            self.assertEqual(result.stderr,'')
            self.assertFalse((Path(temp_dir)/'.config').exists())

    def test_windows_portable_runner_contract(self):
        runner=PKG/'windows/run-jsts-pad.cmd'
        self.assertTrue(runner.is_file())
        text=runner.read_text(encoding='utf-8')
        self.assertIn(r'%~dp0..\..',text)
        self.assertIn('py -3 "%JSTS_PAD_ROOT%\\main.py" %*',text)
        self.assertIn('python "%JSTS_PAD_ROOT%\\main.py" %*',text)
        lowered=text.casefold()
        for forbidden in ('pip install','registry','reg add','setx ','powershell','curl ','wget ','pyinstaller','appimage'):
            self.assertNotIn(forbidden,lowered)

    def test_internal_docs_describe_current_source_root(self):
        text=(PKG/'docs/README.md').read_text(encoding='utf-8')
        self.assertIn('five items at its outer root',text)
        for entry in ('README.md','LICENSE','main.py','suite-pythoine-component.json','jsts_pad/'):
            self.assertIn(entry,text)
        self.assertIn('jsts_pad\\windows\\run-jsts-pad.cmd',text)

    def test_application_repository_url(self):
        app=(PKG/'app.py').read_text(encoding='utf-8')
        self.assertIn('GITHUB_URL = "https://github.com/pythoine/jsts-pad"',app)
        self.assertNotIn('https://github.com/brunonlinespace/jsts-pad',app)

    def test_no_old_repository_url_in_current_facing_files(self):
        paths=(
            ROOT/'README.md', ROOT/'suite-pythoine-component.json', PKG/'app.py',
            PKG/'docs/README.md', PKG/'docs/RELEASE_NOTES.md', PKG/'docs/RELEASE_AUDIT.md',
            PKG/'docs/APPEARANCE.md', PKG/'docs/SECURITY_AUDIT.md',
        )
        for path in paths:
            with self.subTest(path=path.name):
                self.assertNotIn('https://github.com/brunonlinespace/jsts-pad',path.read_text(encoding='utf-8'))

    def test_source_manifest_tracks_new_layout(self):
        text=(PKG/'SOURCE_MANIFEST.sha256').read_text(encoding='utf-8')
        self.assertIn('  LICENSE\n',text)
        self.assertIn('  jsts_pad/windows/run-jsts-pad.cmd\n',text)
        self.assertIn('  jsts_pad/qa/tests/test_source_release.py\n',text)

    def test_removed_packaging_paths_not_in_manifest(self):
        text=(PKG/'SOURCE_MANIFEST.sha256').read_text(encoding='utf-8')
        self.assertNotIn('jsts_pad/packaging/',text)
        self.assertNotIn('jsts_pad/LICENSE',text)
        self.assertNotIn('jsts_pad/docs/BUILDING.md',text)
        self.assertNotIn('jsts_pad/qa/tests/test_packaging.py',text)

    def test_windows_runner_uses_crlf_and_propagates_process_exit_code(self):
        data=(PKG/'windows/run-jsts-pad.cmd').read_bytes()
        self.assertIn(b'\r\n:use_py\r\n',data)
        text=data.decode('utf-8')
        self.assertIn('exit /b %ERRORLEVEL%',text)
        self.assertNotIn('if %ERRORLEVEL% EQU 0 (',text)

    def test_linux_portable_runner_is_preserved(self):
        text=(PKG/'portable/run-jsts-pad.sh').read_text(encoding='utf-8')
        self.assertIn('ROOT=',text)
        self.assertIn('exec "$PYTHON" "$ROOT/main.py" "$@"',text)

    def test_gitignore_no_longer_carries_packaging_output_policy(self):
        text=(PKG/'.gitignore').read_text(encoding='utf-8')
        for token in ('*.AppImage','*.build-info.txt','*.build-python-lock.txt','dist/','build/'):
            self.assertNotIn(token,text)

    def test_current_release_documents_identify_029(self):
        self.assertTrue((PKG/'docs/RELEASE_NOTES.md').read_text(encoding='utf-8').startswith('# JSTS Pad 0.2.9'))
        self.assertTrue((PKG/'docs/RELEASE_AUDIT.md').read_text(encoding='utf-8').startswith('# JSTS Pad 0.2.9'))
        self.assertIn('## 0.2.9 — 2026-12-13',(PKG/'docs/CHANGELOG.md').read_text(encoding='utf-8'))

    def test_source_tree_contains_no_symlinks(self):
        self.assertEqual([p for p in ROOT.rglob('*') if p.is_symlink()],[])

    def test_official_logo_exact_hash_and_rgba(self):
        p=PKG/'assets/icons/jsts-pad-master.png'; data=p.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(),'61b6574b4c9da7c92e01e309aa0d0fb795c0010e57f84b56f332743ab06a5e6e')
        self.assertEqual(data[:8],b'\x89PNG\r\n\x1a\n')
        width,height,bit_depth,color_type=struct.unpack('>IIBB',data[16:26])
        self.assertEqual((width,height,bit_depth,color_type),(1024,1024,8,6))

    def test_no_execution_stack_in_runtime_requirements(self):
        req=(PKG/'requirements.txt').read_text(encoding='utf-8').lower()
        for token in ('node','npm','typescript','eslint','prettier','webengine'):
            self.assertNotIn(token,req)

if __name__=='__main__': unittest.main()
