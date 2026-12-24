#!/usr/bin/env python3
"""Dependency-free static release checks for JSTS Pad."""
from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PKG = ROOT / "jsts_pad"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jsts_pad.source_manifest import verify_source_manifest

VERSION = "0.3.0"
REPOSITORY = "https://github.com/pythoine/jsts-pad"
LICENSE_SHA256 = "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986"
README_NORMALISED_SHA256 = "3c913703e26018cd378e09c08924ccfa0bfa7d60fafc93b08777ddca3ad29c61"
ERRORS: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        ERRORS.append(message)


def main() -> int:
    # 0.3.0 source-root corrective contract.
    expected_root = {
        "README.md",
        "LICENSE",
        "main.py",
        "suite-pythoine-component.json",
        "jsts_pad",
    }
    check({path.name for path in ROOT.iterdir()} == expected_root, "0.3.0 source-root contract mismatch")
    check((ROOT / "README.md").is_file(), "source-root README.md missing")
    check((ROOT / "LICENSE").is_file(), "source-root LICENSE missing")
    check(not (PKG / "LICENSE").exists(), "duplicate package-local LICENSE remains")
    check(not (PKG / "packaging").exists(), "bundled packaging tree must be absent")
    check(not (PKG / "docs" / "BUILDING.md").exists(), "obsolete bundled build guide remains")
    if (ROOT / "LICENSE").is_file():
        check(
            hashlib.sha256((ROOT / "LICENSE").read_bytes()).hexdigest() == LICENSE_SHA256,
            "root LICENSE differs from the accepted 0.2.7 license bytes",
        )

    internal_readme = (PKG / "docs" / "README.md").read_text(encoding="utf-8")
    security_doc = (PKG / "docs" / "SECURITY_AUDIT.md").read_text(encoding="utf-8")
    appearance_doc = (PKG / "docs" / "APPEARANCE.md").read_text(encoding="utf-8")
    check("Version: **0.3.0**" in internal_readme, "0.3.0 internal README version is stale")
    check("five items at its outer root" in internal_readme, "0.3.0 internal source-root description is stale")
    for entry in ("README.md", "LICENSE", "main.py", "suite-pythoine-component.json", "jsts_pad/"):
        check(entry in internal_readme, f"internal source-root description missing {entry}")
    check("jsts_pad\\windows\\run-jsts-pad.cmd" in internal_readme, "Windows Portable launcher is undocumented internally")
    check(
        "JSTS Pad 0.3.0 intentionally minimizes execution surface." in security_doc,
        "0.3.0 security audit wording is stale",
    )
    check("bundled AppImage, PyInstaller, Fedora or other packaging/build machinery" in security_doc,
          "security audit must record packaging removal")
    check("application chrome only" in appearance_doc and "View → Dark Editor" in appearance_doc,
          "appearance/editor independence documentation regressed")
    check("Fedora AppImage builder" not in appearance_doc, "appearance doc still claims a bundled AppImage builder")

    # Application/component identity.
    init = (PKG / "__init__.py").read_text(encoding="utf-8")
    check(f'APP_VERSION = "{VERSION}"' in init, "package version mismatch")
    component_path = ROOT / "suite-pythoine-component.json"
    check(component_path.is_file(), "suite-pythoine-component.json missing")
    component: dict[str, object] = {}
    if component_path.is_file():
        try:
            component = json.loads(component_path.read_text(encoding="utf-8"))
        except Exception as exc:
            ERRORS.append(f"Suite component manifest invalid: {exc}")
        check(component.get("id") == "jsts-pad", "Suite component ID mismatch")
        check(component.get("version") == VERSION, "Suite component version mismatch")
        check(component.get("repository") == REPOSITORY, "Suite component repository mismatch")
        check(component.get("desktop_id") == "jsts-pad", "Suite component desktop_id mismatch")
        check(component.get("appstream_id") == "io.github.brunonlinespace.jsts-pad", "Suite component appstream_id mismatch")
        check(component.get("portable_command") == ["main.py"], "Suite component portable command mismatch")
        check(component.get("component_kind") == "editor", "Suite component kind mismatch")
        check(component.get("extensions") == [".js", ".mjs", ".cjs", ".ts", ".mts", ".cts", ".jsx", ".tsx"],
              "Suite component routing mismatch")
        check(component.get("tagline") == "Friendly. Fast. Focused.", "Suite component tagline mismatch")

    app = (PKG / "app.py").read_text(encoding="utf-8")
    check(f'GITHUB_URL = "{REPOSITORY}"' in app, "application repository URL is stale")
    check("application.setDesktopFileName(\"jsts-pad\")" in app, "runtime desktop basename changed unexpectedly")
    check("https://github.com/brunonlinespace/jsts-pad" not in app, "old application repository URL remains")

    # Public README: user-edited 0.2.9 baseline plus authorised sidebar and version corrections.
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check(f"Current release: **{VERSION}**" in readme, "public README version is stale")
    check(f"Repository: <{REPOSITORY}>" in readme, "public README repository is stale")
    check("## Building the AppImage" not in readme, "public README still contains bundled build instructions")
    check("jsts_pad/packaging/" not in readme, "public README still points to removed packaging")
    check("See root `LICENSE` for the complete license text." in readme, "public README license location is stale")
    check("- JSTS Pad: <https://github.com/pythoine/jsts-pad>" in readme, "JSTS Pad link missing")
    check("- Issues: <https://github.com/pythoine/jsts-pad/issues>" in readme, "Issues link missing")
    check("- Suite Pythoine: <https://github.com/pythoine/suite>" in readme, "Suite Pythoine link missing")
    check("- Publisher: <https://github.com/brunonlinespace/>" in readme, "Publisher link missing")
    check("GitHub profile:" not in readme, "obsolete GitHub profile label remains")
    if README_NORMALISED_SHA256 != "9194ec5161dc48ab2880406e5ab5ee92afd49255661956a08a25185d8f853e12":
        normalised = readme.replace(VERSION, "<VERSION>")
        check(hashlib.sha256(normalised.encode("utf-8")).hexdigest() == README_NORMALISED_SHA256,
              "0.3.0 locked README baseline changed")

    # Portable launchers.
    linux_runner = PKG / "portable" / "run-jsts-pad.sh"
    windows_runner = PKG / "windows" / "run-jsts-pad.cmd"
    check(linux_runner.is_file(), "existing Linux Portable launcher missing")
    check(windows_runner.is_file(), "Windows Portable launcher missing")
    if windows_runner.is_file():
        runner = windows_runner.read_text(encoding="utf-8")
        check(r"%~dp0..\.." in runner, "Windows runner must resolve source root two levels above itself")
        check('py -3 "%JSTS_PAD_ROOT%\\main.py" %*' in runner, "Windows runner must prefer py -3")
        check('python "%JSTS_PAD_ROOT%\\main.py" %*' in runner, "Windows runner must fall back to python")
        lowered = runner.casefold()
        for forbidden in ("pip install", "reg add", "setx ", "powershell", "pyinstaller", "appimage"):
            check(forbidden not in lowered, f"Windows runner contains forbidden installer/build behavior: {forbidden}")

    # Preserve accepted artwork and application-owned appearance resources.
    master = PKG / "assets" / "icons" / "jsts-pad-master.png"
    check(master.is_file(), "official master icon missing")
    if master.is_file():
        check(hashlib.sha256(master.read_bytes()).hexdigest() == "61b6574b4c9da7c92e01e309aa0d0fb795c0010e57f84b56f332743ab06a5e6e",
              "official master icon hash changed")
    dark_qss = PKG / "assets" / "styles" / "breeze-dark.qss"
    light_qss = PKG / "assets" / "styles" / "breeze-light.qss"
    check(dark_qss.is_file() and hashlib.sha256(dark_qss.read_bytes()).hexdigest() == "f24d6927703fef40ddf92bdebb37c0b512e9eb63252ea1309cc364f47ed1a05d",
          "approved dark QSS missing or changed")
    check(light_qss.is_file() and hashlib.sha256(light_qss.read_bytes()).hexdigest() == "c1c6626299e8a79616ccd6206404a9532783377225d360a477fceafd9d783d24",
          "approved light QSS missing or changed")
    runtime_paths_source = (PKG / "runtime_paths.py").read_text(encoding="utf-8")
    check('style_root = self.resource_root / "styles"' in runtime_paths_source,
          "appearance resources must resolve package-relatively")
    check("JSTS_PAD_APPIMAGE_THEME" not in app, "runtime still depends on legacy theme environment variable")

    # Parse all Python sources without importing Qt.
    for path in [ROOT / "main.py", *PKG.rglob("*.py")]:
        if "__pycache__" in path.parts:
            continue
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except Exception as exc:
            ERRORS.append(f"Python parse failed: {path.relative_to(ROOT)}: {exc}")

    # Preserve established editor/highlighter behavior.
    editor_source = (PKG / "code_editor.py").read_text(encoding="utf-8")
    for token, message in (
        ("self.setCenterOnScroll(False)", "EOF scrolling corrective missing"),
        ("self.centerCursor()", "Go To Line centering missing"),
        ("self._resize_gutter_above_horizontal_scrollbar()", "scrollbar-aware gutter geometry missing"),
        ("gutter_height = max(0, gutter_height - horizontal.height())", "gutter scrollbar-height correction missing"),
        ("scan_ecmascript_line(text, previous)", "state-aware highlighter integration missing"),
    ):
        check(token in editor_source, message)
    check("self.setCenterOnScroll(True)" not in editor_source, "legacy global center-on-scroll remains enabled")
    syntax_scan = (PKG / "syntax_scan.py").read_text(encoding="utf-8")
    for token in ("STATE_BLOCK_COMMENT", "STATE_TEMPLATE", "KIND_STRING", "KIND_COMMENT", "KIND_TEMPLATE", "def scan_ecmascript_line"):
        check(token in syntax_scan, f"lexical scanner contract missing {token}")

    profiles = (PKG / "document_profiles.py").read_text(encoding="utf-8")
    for extension in (".js", ".mjs", ".cjs", ".ts", ".mts", ".cts", ".jsx", ".tsx"):
        check(extension in profiles, f"profile extension missing {extension}")
    check('"json"' not in profiles.lower(), "JSON profile must remain out of scope")

    # Documentation and shortcuts remain truthful.
    documentation_block = app[app.index("    def _documentation_path"):app.index("    def open_github_repository")]
    check("return self.runtime_paths.documentation_path" in documentation_block, "F1 must use canonical runtime documentation path")
    check('self.launcher_root / "README.md"' in runtime_paths_source, "source documentation must target root README.md")
    shortcuts_block = app[app.index("    def show_shortcuts_dialog"):app.index("    def show_about_dialog")]
    check('(\"Clear Find\", \"Esc\")' in shortcuts_block, "shortcut inventory missing Clear Find / Esc")
    check('(\"Insert / Overwrite Mode\", \"Insert\")' in shortcuts_block, "shortcut inventory missing Insert/Overwrite")
    check('(\"Properties\",' not in shortcuts_block and '(\"Delete File\",' not in shortcuts_block,
          "shortcut inventory must not invent Properties/Delete File bindings")

    # Shared-state / template / text-growth contracts.
    preference_state = (PKG / "preference_state.py").read_text(encoding="utf-8")
    check("class SharedPreferenceState" in preference_state, "shared preference state module missing")
    check("store.commit(" in app and "window._receive_shared_preferences(merged)" in app, "preference merge/broadcast contract missing")
    template_manager = app[app.index("class TemplateManagerDialog"):app.index("class SnippetEditorDialog")]
    add_block = template_manager[template_manager.index("    def _add_custom"):template_manager.index("    def _duplicate_selected")]
    duplicate_block = template_manager[template_manager.index("    def _duplicate_selected"):template_manager.index("    def _save_selected")]
    save_block = template_manager[template_manager.index("    def _save_selected"):template_manager.index("    def _delete_selected")]
    check("self._begin_new_draft(" in add_block and "add_custom_template(" not in add_block, "Add Custom transaction regressed")
    check("self._begin_new_draft(" in duplicate_block and "add_custom_template(" not in duplicate_block, "Duplicate & Edit transaction regressed")
    check("self.window.add_custom_template(" in save_block and "self.window.update_custom_template(" in save_block, "Save Custom commit point regressed")
    text_safety = (PKG / "text_safety.py").read_text(encoding="utf-8")
    check("MAX_DOCUMENT_CHARACTERS = 25 * 1024 * 1024" in text_safety, "document growth ceiling changed")
    for token in (
        'self._reject_document_growth("Typing")',
        'self._reject_document_growth("Input")',
        'self._reject_document_growth("New line")',
        'self._reject_document_growth("Indentation")',
        'self._reject_document_growth("Commenting")',
    ):
        check(token in editor_source, f"document-growth guard missing {token}")
    check("if not self.editor.can_insert_text(insertion, cursor):" in app, "Library insertion growth guard missing")

    # 0.2.7 cross-platform host-integration contract remains intact.
    runtime_launcher = (PKG / "runtime_launcher.py").read_text(encoding="utf-8")
    check('getattr(os, "startfile", None)' in runtime_launcher, "Windows host opening must use native shell association")
    check("def _split_windows_command_line" in runtime_launcher and "PureWindowsPath" in runtime_launcher,
          "Windows editor override parsing/self-detection missing")
    check('"notepad.exe"' in runtime_launcher, "Windows safe external-editor fallback missing")
    check('"xdg-open"' in runtime_launcher and '"gio"' in runtime_launcher and '"xdg-mime"' in runtime_launcher,
          "accepted Linux host integration changed unexpectedly")
    check("shell=True" not in runtime_launcher and "os.system(" not in runtime_launcher and "powershell" not in runtime_launcher.casefold() and "cmd.exe" not in runtime_launcher.casefold(),
          "runtime launcher must not execute host-opening commands through a shell")
    check('"jsts-pad.desktop"' in runtime_launcher and '"io.github.brunonlinespace.jsts-pad.desktop"' in runtime_launcher,
          "external-editor self-association compatibility identities missing")

    # Current QA section remains authoritative.
    qa_text = (PKG / "docs" / "QA.md").read_text(encoding="utf-8")
    current_heading = "## Current 0.3.0 acceptance — authoritative"
    historical_heading = "## Historical release-specific QA records — not current acceptance"
    check(current_heading in qa_text and historical_heading in qa_text, "current/historical QA boundary missing")
    if current_heading in qa_text and historical_heading in qa_text:
        current_qa = qa_text[qa_text.index(current_heading):qa_text.index(historical_heading)]
        check("only hides the sidebar" in current_qa, "current QA must describe sidebar close without changing placement")
        check("Ctrl+Shift+E" in current_qa and "Properties** / **Delete File** have no shortcut" in current_qa,
              "current shortcut QA is stale")
        check("README.md`, `LICENSE`, `main.py`" in current_qa and "jsts_pad/" in current_qa and "windows/" not in current_qa.split("with no cache", 1)[0],
              "current QA source-root contract is stale")

    # Strict complete-tree source manifest and cleanliness.
    manifest = PKG / "SOURCE_MANIFEST.sha256"
    check(manifest.is_file(), "SOURCE_MANIFEST.sha256 missing")
    if manifest.is_file():
        for error in verify_source_manifest(ROOT, manifest):
            ERRORS.append(f"SOURCE_MANIFEST.sha256: {error}")
    for cache in ROOT.rglob("__pycache__"):
        ERRORS.append(f"cache directory present: {cache.relative_to(ROOT)}")
    for compiled in [*ROOT.rglob("*.pyc"), *ROOT.rglob("*.pyo")]:
        ERRORS.append(f"compiled Python artifact present: {compiled.relative_to(ROOT)}")

    if ERRORS:
        print("JSTS Pad release check: FAIL", file=sys.stderr)
        for error in ERRORS:
            print(f" - {error}", file=sys.stderr)
        return 1
    print("JSTS Pad release check: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
