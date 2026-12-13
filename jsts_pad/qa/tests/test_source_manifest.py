#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from jsts_pad.source_manifest import source_tree_hashes, verify_source_manifest


class SourceManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "README.md").write_text("hello\n", encoding="utf-8")
        package = self.root / "jsts_pad"
        package.mkdir()
        (package / "module.py").write_text("VALUE = 1\n", encoding="utf-8")
        self.manifest = package / "SOURCE_MANIFEST.sha256"
        self._write_valid_manifest()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _write_valid_manifest(self) -> None:
        hashes = source_tree_hashes(self.root, self.manifest)
        self.manifest.write_text(
            "".join(f"{digest}  {relative}\n" for relative, digest in sorted(hashes.items())),
            encoding="utf-8",
        )

    def _lines(self) -> list[str]:
        return self.manifest.read_text(encoding="utf-8").splitlines()

    def _set_lines(self, lines: list[str]) -> None:
        self.manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def assertManifestFails(self) -> None:
        self.assertTrue(verify_source_manifest(self.root, self.manifest))

    def test_valid_complete_manifest_passes(self):
        self.assertEqual(verify_source_manifest(self.root, self.manifest), [])

    def test_changed_source_hash_fails(self):
        (self.root / "README.md").write_text("changed\n", encoding="utf-8")
        self.assertManifestFails()

    def test_missing_manifest_entry_fails(self):
        self._set_lines(self._lines()[1:])
        self.assertManifestFails()

    def test_extra_nonexistent_path_fails(self):
        lines = self._lines()
        lines.append(f"{'0'*64}  missing.txt")
        self._set_lines(lines)
        self.assertManifestFails()

    def test_duplicate_path_same_hash_fails(self):
        lines = self._lines()
        lines.append(lines[0])
        self._set_lines(lines)
        self.assertManifestFails()

    def test_duplicate_path_different_hash_fails(self):
        lines = self._lines()
        relative = lines[0].split("  ", 1)[1]
        lines.append(f"{'f'*64}  {relative}")
        self._set_lines(lines)
        self.assertManifestFails()

    def test_parent_escaping_path_fails(self):
        self._set_lines([f"{'0'*64}  ../outside.txt"])
        self.assertManifestFails()

    def test_nested_parent_segment_fails(self):
        self._set_lines([f"{'0'*64}  jsts_pad/foo/../module.py"])
        self.assertManifestFails()

    def test_absolute_posix_path_fails(self):
        self._set_lines([f"{'0'*64}  /etc/passwd"])
        self.assertManifestFails()

    def test_windows_drive_path_fails(self):
        self._set_lines([f"{'0'*64}  C:/Windows/file.txt"])
        self.assertManifestFails()

    def test_backslash_path_fails(self):
        self._set_lines([f"{'0'*64}  jsts_pad\\module.py"])
        self.assertManifestFails()

    def test_dot_prefix_path_fails(self):
        self._set_lines([f"{'0'*64}  ./README.md"])
        self.assertManifestFails()

    def test_repeated_separator_path_fails(self):
        self._set_lines([f"{'0'*64}  jsts_pad//module.py"])
        self.assertManifestFails()

    def test_dot_segment_path_fails(self):
        self._set_lines([f"{'0'*64}  jsts_pad/./module.py"])
        self.assertManifestFails()

    def test_malformed_digest_fails(self):
        self._set_lines(["not-a-sha256  README.md"])
        self.assertManifestFails()

    def test_wrong_separator_fails(self):
        digest = hashlib.sha256((self.root / "README.md").read_bytes()).hexdigest()
        self._set_lines([f"{digest} README.md"])
        self.assertManifestFails()

    def test_manifest_cannot_list_itself(self):
        self._set_lines([f"{'0'*64}  jsts_pad/SOURCE_MANIFEST.sha256"])
        self.assertManifestFails()

    def test_transient_build_and_bytecode_are_not_release_coverage(self):
        (self.root / "build").mkdir()
        (self.root / "build" / "generated.bin").write_bytes(b"x")
        (self.root / "jsts_pad" / "cache.pyc").write_bytes(b"x")
        self.assertEqual(verify_source_manifest(self.root, self.manifest), [])


if __name__ == "__main__":
    unittest.main()
