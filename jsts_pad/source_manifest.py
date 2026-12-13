#!/usr/bin/env python3
"""Strict SOURCE_MANIFEST.sha256 validation for JSTS Pad source trees."""
from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path, PurePosixPath

SHA256_RE = re.compile(r"^[0-9A-Fa-f]{64}$")
WINDOWS_DRIVE_RE = re.compile(r"^[A-Za-z]:/")
TRANSIENT_DIR_NAMES = {".git", ".venv", "venv", "__pycache__", "build", "dist"}
TRANSIENT_SUFFIXES = {".pyc", ".pyo"}


def _manifest_relative(root: Path, manifest_path: Path) -> str:
    return manifest_path.resolve().relative_to(root.resolve()).as_posix()


def _is_release_file(path: Path, root: Path, manifest_path: Path) -> bool:
    if not path.is_file() or path.resolve() == manifest_path.resolve():
        return False
    relative = path.relative_to(root)
    if any(part in TRANSIENT_DIR_NAMES for part in relative.parts):
        return False
    if path.suffix in TRANSIENT_SUFFIXES:
        return False
    return True


def source_tree_hashes(root: Path, manifest_path: Path) -> dict[str, str]:
    root = root.resolve()
    manifest_path = manifest_path.resolve()
    hashes: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if not _is_release_file(path, root, manifest_path):
            continue
        relative = path.relative_to(root).as_posix()
        hashes[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def _validate_relative_path(relative: str, manifest_relative: str) -> str | None:
    if not relative:
        return "empty manifest path"
    if "\\" in relative:
        return f"non-POSIX manifest path: {relative!r}"
    if relative.startswith("/") or WINDOWS_DRIVE_RE.match(relative):
        return f"absolute manifest path: {relative!r}"
    parts = relative.split("/")
    if any(part == "" for part in parts):
        return f"ambiguous manifest path with repeated separator: {relative!r}"
    if any(part in {".", ".."} for part in parts):
        return f"ambiguous or escaping manifest path: {relative!r}"
    canonical = PurePosixPath(*parts).as_posix()
    if canonical != relative:
        return f"non-canonical manifest path: {relative!r}"
    if relative == manifest_relative:
        return "SOURCE_MANIFEST.sha256 must not list itself"
    return None


def parse_source_manifest(root: Path, manifest_path: Path) -> tuple[dict[str, str], list[str]]:
    root = root.resolve()
    manifest_path = manifest_path.resolve()
    errors: list[str] = []
    expected: dict[str, str] = {}
    try:
        manifest_relative = _manifest_relative(root, manifest_path)
        lines = manifest_path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError, ValueError) as exc:
        return {}, [f"cannot read SOURCE_MANIFEST.sha256: {exc}"]

    for lineno, line in enumerate(lines, 1):
        if not line:
            continue
        match = re.fullmatch(r"([0-9A-Fa-f]{64})  (.+)", line)
        if match is None:
            errors.append(f"line {lineno}: malformed SOURCE_MANIFEST.sha256 entry")
            continue
        digest, relative = match.groups()
        if not SHA256_RE.fullmatch(digest):
            errors.append(f"line {lineno}: malformed SHA-256 digest")
            continue
        path_error = _validate_relative_path(relative, manifest_relative)
        if path_error is not None:
            errors.append(f"line {lineno}: {path_error}")
            continue
        if relative in expected:
            errors.append(f"line {lineno}: duplicate manifest path: {relative}")
            continue
        expected[relative] = digest.lower()
    return expected, errors


def verify_source_manifest(root: Path, manifest_path: Path) -> list[str]:
    root = root.resolve()
    manifest_path = manifest_path.resolve()
    expected, errors = parse_source_manifest(root, manifest_path)
    if errors:
        return errors

    actual = source_tree_hashes(root, manifest_path)
    expected_paths = set(expected)
    actual_paths = set(actual)
    for relative in sorted(actual_paths - expected_paths):
        errors.append(f"source file missing from manifest: {relative}")
    for relative in sorted(expected_paths - actual_paths):
        errors.append(f"manifest path does not exist in issued source: {relative}")
    for relative in sorted(expected_paths & actual_paths):
        if expected[relative] != actual[relative]:
            errors.append(f"SHA-256 mismatch: {relative}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args(argv)
    errors = verify_source_manifest(args.root, args.manifest)
    if errors:
        print("SOURCE_MANIFEST.sha256 verification: FAIL")
        for error in errors:
            print(f" - {error}")
        return 1
    print("SOURCE_MANIFEST.sha256 verification: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
