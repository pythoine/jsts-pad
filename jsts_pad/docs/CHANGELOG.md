## 0.3.0 — 2026-12-24

- Persist embedded Library visibility independently of left/right placement.
- Replace Ctrl+L with F9 to toggle the selected Library; Shift+F9 cycles Left → Floating → Right → Floating → Left, including from the floating dialog.
- Preserve the manually edited public README except authorised sidebar and version corrections.

## 0.2.9 — 2026-12-13

- Corrected the 0.2.8 source-root layout so `jsts_pad/` is again the only root-level directory.
- Moved the Windows Portable launcher to `jsts_pad/windows/run-jsts-pad.cmd`.
- Updated the runner to resolve root `main.py` two levels above its new location.
- Updated current QA and source-manifest coverage only; all other 0.2.8 corrections remain unchanged.

## 0.2.8 — 2026-12-13

- Moved the canonical repository to `https://github.com/pythoine/jsts-pad`.
- Moved GPL `LICENSE` byte-for-byte to the source root.
- Removed all bundled packaging/build machinery and the obsolete build guide.
- Removed AppImage build instructions from the public README and reconciled its authorised Links section.
- Added `windows/run-jsts-pad.cmd` as a minimal Windows Portable launcher for root `main.py`.
- Updated QA/source-root contracts and source-manifest coverage for the new six-item root.

## 0.2.7 — 2026-12-13

- Made host file/folder/URL handoff platform-aware while preserving the accepted Linux `xdg-open` / `gio open` path.
- Added native Windows shell opening via the standard-library host association API for existing files, folders and HTTP(S) URLs.
- Added Windows external-editor resolution through `JSTS_PAD_EDITOR` and known graphical/text editors, with `notepad.exe` as the safe final fallback and no blind default `.js`/`.ts` association.
- Added Windows command-line parsing for explicit editor overrides without shell execution and retained JSTS self-recursion protection.
- Preserved the 0.2.6 appearance, 0.2.5 identity and 0.2.4 strict source-integrity contracts; no native Windows artifact acceptance is claimed from source QA.

## 0.2.6 — 2026-12-13

- Made JSTS application chrome appearance application-owned and runtime-neutral rather than AppImage-only.
- Moved the existing Dark/Light QSS resources byte-for-byte to `jsts_pad/assets/styles/`.
- Added persistent System/Dark/Light appearance selection while keeping Dark Editor independent.
- Removed AppRun theme translation, `JSTS_PAD_APPIMAGE_THEME` dependency and AppImage-specific QSS staging.
- Added neutral `--appearance` launch overrides while retaining `--appimage-theme` as a compatibility alias handled by JSTS itself.
- Preserved 0.2.5 identity separation and 0.2.4 strict source-manifest/version contracts.

## 0.2.5 — 2026-12-13

- Corrected the Suite component identity contract to `desktop_id: jsts-pad` and explicit `appstream_id: io.github.brunonlinespace.jsts-pad`.
- Preserved the established native desktop filename `jsts-pad.desktop`, `StartupWMClass=jsts-pad`, AppStream component/filename, Python package, executable identity, icon identity, MIME routing and configuration/user-data paths.
- AppImage source validation now resolves and cross-checks native desktop and AppStream identities independently from the root component manifest.
- Retained the reverse-DNS desktop association in JSTS's external-editor self-recursion guard as defensive compatibility recognition.
- No 0.2.6 appearance migration, factory modification or runtime/editor feature work included.

## 0.2.4 — 2026-12-13

- Removed manual AppImage/test-script release-number drift by resolving the current version from `suite-pythoine-component.json` while retaining independent version cross-checks.
- Added strict complete-tree `SOURCE_MANIFEST.sha256` parsing and verification with duplicate, malformed, ambiguous, absolute and escaping path rejection.
- AppImage source validation now invokes the same dependency-free source-manifest verifier before packaging.
- Added negative tamper QA plus dependency-free `python -S main.py --version` coverage.
- No 0.2.5 identity migration or 0.2.6 appearance migration work included.

## 0.2.3 — 2026-12-13

- Closed the 0.1.4–0.2.2 corrective audit line at source/automated-QA level after a fresh whole-app re-audit.
- Added one authoritative Current 0.2.3 GUI Acceptance section and explicitly marked older contradictory QA blocks as historical records only.
- Completed the existing public document-growth safety contract: ordinary typing, IME commits, newline/indent growth, comment insertion and Library insertion now respect the same bounded in-memory document ceiling as paste/replace/duplicate paths.
- Added dependency-free text-growth helpers and direct regression coverage; no new runtime/build dependency or IDE/runtime feature was added.
- Locked root README content remains unchanged except for permitted 0.2.2 → 0.2.3 version substitutions.

## 0.2.2 — 2026-12-13

- Ported Sheepy Pad's horizontal-scrollbar gutter geometry correction.
- When the native horizontal scrollbar is visible, the line-number gutter now ends immediately above it instead of extending behind it.
- Existing `setCenterOnScroll(False)` EOF behavior and explicit Go To Line `centerCursor()` remain unchanged.
- Main and embedded `CodeEditor` instances share the same correction.
- No 0.2.3 audit-closure or unrelated editor/UI work included.

## 0.2.1 — 2026-12-13

- Replaced bare custom template/snippet text controls with embedded JSTS `CodeEditor` instances.
- Added embedded language, Dark/Light Editor, line-number, tab-width and source-font parity.
- Reused existing syntax highlighting and bracket/tag matching without introducing a second editor/highlighter implementation.
- Embedded editors reject local-file drop semantics and remain dialog-local draft controls.
- Preserved 0.2.0 template transactions and all earlier audit corrections.
- No new dependency or 0.2.2+ gutter/audit work included.

## 0.2.0 — 2026-12-11

- Made Add Custom and Duplicate & Edit transactional: they now prepare unsaved in-dialog drafts rather than persisting template records immediately.
- Save Custom is now the sole creation commit point for new/duplicated templates.
- Existing custom-template edits continue to target stable template IDs and commit only on explicit save.
- Centralised custom-template draft validation before persistence.
- No embedded-editor redesign, gutter parity, Library expansion, dependency or execution/lint/compiler/LSP work included.

## 0.1.9 — 2026-12-11

- Removed the stale AppStream source-check claim.
- Routed Help → Documentation / F1 to the canonical public root `README.md` across source/frozen/AppImage modes.
- AppImage and frozen packaging now carry the canonical public README rather than substituting the internal documentation copy.
- Reconciled the internal current-facing source-root description.
- Added Clear Find (`Esc`) and Insert / Overwrite Mode (`Insert`) to the Keyboard Shortcuts inventory without adding new bindings.
- No application editing, Library, lifecycle, template or dependency behavior changed.

## 0.1.8 — 2026-12-11

- Made Open in External Editor prefer explicit/known external editors and use desktop association only when verified not to route back to JSTS Pad.
- Failed startup-file loads now enter the canonical Start a Document state.
- Preference/Library persistence failures are reported once per failure episode while keeping the authoritative in-process state intact for later retry.
- No 0.1.9+ metadata/help or later audit work included.

## 0.1.7 — 2026-12-11

- Replaced overlapping string/comment/template highlighting with a small state-aware lexical scanner.
- `//` and `/* ... */` inside quoted strings, JSX/TSX attribute strings and template literals no longer become comments.
- Real multiline block comments and multiline template literals carry state across text blocks; escaped quotes/backticks no longer terminate ranges early.
- Existing keyword/type/function/number/JSX/regex colour rules remain and now run only on scanner-confirmed code regions.
- No parser, runtime, linter, compiler, LSP or dependency was added.
- Application version: **0.1.7**.

## 0.1.6 — 2026-12-10

- Custom snippet manager now targets snippets by stable internal key, so duplicate visible names remain independently editable/removable.
- `All` and `Favourites` are reserved custom category names, case-insensitively; legacy collisions migrate to `Custom` on load rather than disappearing.
- `Manage Custom Snippets...` now provides explicit Add, Edit and Remove controls.
- Preserve all 0.1.4 shared-state and 0.1.5 cursor/category-length behavior.
- Application version: **0.1.6**.

## 0.1.5 — 2026-12-10

- Preserve custom snippet `[[cursor]]` markers at start, middle, end, and marker-only positions.
- Make selection wrapping depend on explicit marker presence rather than non-empty closing text.
- Enforce the existing 64-character custom snippet category limit before persistence using the same validation rule as loading.
- Preserve 0.1.4 shared-state behavior and existing snippet/config compatibility.
- Application version: **0.1.5**.

## 0.1.4 — 2026-12-09

- Added authoritative shared in-process preference state for simultaneous JSTS windows.
- Preference saves now merge only keys actually changed by the saving window, preventing stale-window loss or resurrection of favourites, snippets, templates, defaults and unrelated UI settings.
- Open windows adopt the merged authoritative state after a successful preference commit.
- Atomic persistence and existing config format remain unchanged.
- Application version: **0.1.4**.

## 0.1.3 — 2026-11-03

- Corrected the locked public source-root filename from `README` to `README.md`.
- AppImage/source packaging and QA now require `README.md` at source root.
- No application behavior changes from 0.1.2.

## 0.1.2 — 2026-11-03

- Ported Sheepy Pad's EOF scrolling correction by changing the editor from global `setCenterOnScroll(True)` to `setCenterOnScroll(False)`.
- Go To Line retains its explicit `centerCursor()` behavior.
- No unrelated editor, gutter, layout, Library, shortcut, theme, file-handling, dependency or workflow changes.

## 0.1.1 — 2026-11-03

- Added the approved public-facing source-root `README` and locked its future content except for version-number updates unless explicitly instructed otherwise.
- Updated the AppImage builder and source QA contract to require the new root README and record its SHA-256 in build provenance.
- No application behavior changes from 0.1.0.

## 0.1.0 — 2026-09-23

- Promote JSTS Pad to **0.1.0** on the `0.0.1-exp1-r9` behavioral baseline.
- Adopt the canonical Suite Pythoine portable/AppImage packaging contract and authoritative component manifest.
- Standardize PyInstaller build requirements and harden build-root cleanup.
- Correct the Pad-family slogan to **Friendly. Fast. Focused.**
- No editor, Library, document, theme, shortcut or workflow behavior changes.

## 0.0.1-exp1-r9 — 2026-08-23

- Library defaults to Favourites when the active document type has favourites; otherwise it defaults to All.
- Applies to embedded and floating Library surfaces and follows document-type changes.
- Empty Favourites view falls back to All after the last favourite is removed.
- Application version remains **0.0.1-exp1**.

## 0.0.1-exp1-r8 — 2026-08-23

- Corrected the embedded Library sidebar **×** so it transiently hides the sidebar instead of switching the saved placement to Floating Only.
- Left/Right placement is preserved; `Ctrl+L` reopens the preferred sidebar.
- Application version remains **0.0.1-exp1**.

## 0.0.1-exp1-r7 — 2026-08-23

- Changed **Open in External Editor** to `Ctrl+Shift+E`.
- Removed the **Properties** keyboard shortcut.
- Application version remains **0.0.1-exp1**.

## 0.0.1-exp1-r6 — 2026-08-23

- Simplified embedded Left/Right Library sidebar mode by removing the lower custom-snippet management buttons there only.
- Floating Library remains fully featured, including custom snippet creation/edit/removal/management controls.
- Application version remains **0.0.1-exp1**.

# Changelog

## 0.0.1-exp1-r5 — 2026-08-23

- Expanded the built-in JS/TS/JSX/TSX Library without removing any existing built-in snippet.
- Added **Comment** and **Duplicate** permanent toolbar buttons using the existing Toggle Comment and Duplicate Line / Selection actions.
- Changed Library to `Ctrl+L` and made the shortcut toggle the user-selected embedded or floating Library presentation.
- Removed the Delete File shortcut and reassigned Properties (`Alt+Enter`), External Editor (`Ctrl+Alt+O`), Rename (`F2`), Duplicate File (`Ctrl+Shift+D`) and Open Containing Folder (`Ctrl+Shift+O`).
- Application version remains **0.0.1-exp1**.

## 0.0.1-exp1-r4 — 2026-08-23

- Removed automatic source checking/status and checker implementation.
- Removed the toolbar Document Type shortcut while retaining File → Document Type.
- Added compact drop-down + × close treatment to embedded Library sidebars; floating Library stays tabbed.
- Moved Split Find into a dedicated editor column so sidebars span the full workspace height.
- Suppressed embedded Library visibility on Start a Document while preserving the saved placement preference.
- Application version remains **0.0.1-exp1**.

## 0.0.1-exp1-r3 — 2026-08-22

- On the no-document **Start a Document** screen, every visible command in the **Edit** menu is now disabled/greyed while the menu itself remains discoverable.
- Edit commands are re-enabled automatically whenever a document is created or opened. **View Only** continues to disable only document-changing Edit commands while leaving copy/navigation/select commands available.
- Centralised Edit-state refresh in the Start/document workspace transitions so files opened at application launch receive the correct active-document state.
- Application version remains **0.0.1-exp1**.

## 0.0.1-exp1-r2 — 2026-08-22

- Corrected **View → File Drag Drop** to **File Drag and Drop**; choices remain **Opens on Active Window** and **Opens on New Window**.
- The Find bar now remains visible but disabled on the no-document **Start a Document** screen, in the exact position selected by the persisted Layout.
- The Find bar is automatically re-enabled when a document becomes active.
- Application version remains **0.0.1-exp1**.

## 0.0.1-exp1-r1 — 2026-08-22

- Fixed the no-document **Start a Document** layout by placing it and the normal editor/Library splitter in one `QStackedWidget` workspace slot, matching the Timblee Pad startup-layout correction.
- All four persisted Layout choices now apply identically on the initial screen and after opening/creating a document; the Start screen no longer force-hides the Find bars.
- Added persistent **View → Dark Editor**, enabled by default, switching the editor canvas and JavaScript/TypeScript/JSX/TSX syntax palette together between dark and light independently of AppImage chrome theme.
- Relabelled **View → Behaviour** to **File Drag Drop**, with **Opens on Active Window** and **Opens on New Window**.
- Application version remains **0.0.1-exp1**.

## 0.0.1-exp1 — 2026-08-16

- Initial experimental JSTS Pad source release.
- Added JavaScript, TypeScript, JSX and TSX document profiles.
- Added dependency-free JavaScript-family highlighter and conservative structure/type checks.
- Retained hardened Pad-family source editing: safe paste/file bounds, line numbers, search/replace, bracket matching, View Only, line operations and guarded saves.
- Added in-window **Start a Document** state with configurable default type/template and **Always Ask** factory default.
- Added editable custom templates, immutable factory templates and `[[cursor]]` placement.
- Added language-aware searchable Library with favourites and bounded custom snippets.
- Added toolbar document-type selector and non-destructive type switching.
- Added filename/type mismatch warning.
- Adopted the approved parchment notebook with thick crimson JSTS monogram as the official application artwork.
- Added portable source/AppImage packaging and dependency-free QA.
- Deliberately omitted source execution, Node/npm, JSON, debugger/LSP, WebEngine and IDE/project machinery.
