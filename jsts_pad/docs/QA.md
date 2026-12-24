# JSTS Pad QA

## Current 0.3.0 acceptance — authoritative

This section is the authoritative acceptance checklist for current JSTS Pad 0.3.0 behavior. Historical release-specific checks are retained below as records only; where an older check conflicts with this section, **this section wins**.

### Automated gate

From the portable source root:

```bash
bash jsts_pad/qa/run-qa.sh
```

The current gate covers document profiles, templates, Library data, shared preference state, bounded text growth, file I/O, runtime paths/launcher safety, source-release identity, dependency-free `--version`, strict complete-tree source-manifest parsing/tamper rejection, syntax scanning, official artwork, no-execution boundaries and current UI/shortcut source contracts.

### Current GUI acceptance

1. Launch with no file and **Always Ask**. Confirm **Start a Document** is shown in the real main window; Edit is visible but disabled, the selected Find bar is visible but disabled, and the embedded Library is hidden.
2. Switch among all four **View → Layout** modes on the Start screen and after opening a document. Confirm toolbar/Find ordering is preserved exactly across the Start/editor transition.
3. Create JavaScript, TypeScript, JSX and TSX documents. Confirm document type, template, syntax colours and Library catalogue follow the selected type.
4. Confirm supported extensions `.js`, `.mjs`, `.cjs`, `.ts`, `.mts`, `.cts`, `.jsx`, `.tsx` select the expected document type on open.
5. Confirm **File → Document Type** changes interpretation without rewriting source text and there is no permanent Document Type toolbar button.
6. Confirm an extension/type mismatch warns on Save and offers Save Anyway / Save As… / Cancel.
7. Confirm **View → Dark Editor** is enabled by default with fresh preferences and independently switches the source canvas/syntax palette between Dark and Light.
8. Confirm **View → Appearance → System / Dark / Light** is available in source/Portable and remains independent from **Dark Editor**.
9. Confirm the toolbar provides **File / Edit / View / Library / Help** plus **Comment** and **Duplicate**; Comment/Duplicate are disabled with no active document and follow View Only state.
10. Confirm **View → File Drag and Drop** contains **Opens on Active Window** and **Opens on New Window** and persists the choice.
11. Select **Left Sidebar**, click the Library `×`, and confirm it **only hides the sidebar**: Left Sidebar remains the saved/checked placement. Restart JSTS and open a document: the sidebar remains hidden. `F9` restores it; restart and confirm it stays shown. Repeat for Right Sidebar.
12. Select **Floating Only** and confirm `F9` opens/closes the floating Library without changing placement, including with focus inside the floating dialog. Confirm `Shift+F9` cycles Left → Floating → Right → Floating → Left (also after restarting between the two floating phases). Confirm the Start screen does not change the saved visibility.
13. Confirm an embedded sidebar uses the catalogue drop-down and omits custom-snippet management buttons; the floating Library remains tabbed and retains full Add/Edit/Remove/Manage controls.
14. Confirm Library defaults to **Favourites** only when the active document type has at least one visible favourite; otherwise it defaults to **All**. Removing the last favourite while viewing Favourites falls back to All.
15. Confirm duplicate visible custom-snippet names remain independently editable/removable, and new categories named `All` or `Favourites` (any case) are rejected.
16. Confirm custom snippet `[[cursor]]` works at start, middle, end and marker-only positions and wraps selected text according to marker position.
17. Confirm custom snippet categories accept 64 characters and reject 65 before persistence.
18. Confirm **Add Custom** and **Duplicate & Edit** template flows do not persist until **Save Custom**; Cancel/Close leaves stored state unchanged. Built-in templates remain immutable.
19. Confirm embedded snippet/template editors use JSTS source-editor presentation: correct JS/TS/JSX/TSX highlighting, current Dark/Light Editor palette, source font/tab width, line numbers, no wrap, matching behavior, and no local-file drop/document ownership.
20. Spot-check syntax highlighting with quoted URLs/comment delimiters, escaped quotes, real multiline block comments, multiline template literals and JSX/TSX quoted attributes. Comment-looking text inside strings/templates must remain string/template content.
21. Confirm ordinary typing, IME commit, Enter/indent, Toggle Comment, paste, duplicate, replace and Library insertion cannot grow a document beyond the configured document character safety ceiling.
22. Confirm files larger than **25 MiB** are rejected and Save refuses encoded output above the same file-size safety limit.
23. Confirm encoding/BOM and predominant LF/CRLF/CR line endings survive ordinary open/edit/save where representable.
24. Confirm binary-looking source is rejected and unsupported filename extensions are not opened as JSTS documents.
25. Exercise external-change protection and verify Reload / Save As… / Overwrite / Cancel behavior.
26. Exercise Rename, Duplicate File and Delete File and confirm filesystem identity is rechecked around destructive/replace operations.
27. Confirm **Open in External Editor** (`Ctrl+Shift+E`) prefers an explicit/known external editor and does not recurse into JSTS when JSTS owns the desktop association.
28. Confirm **Open Containing Folder** is `Ctrl+Shift+O`, **Duplicate File** is `Ctrl+Shift+D`, **Rename** is `F2`, and **Properties** / **Delete File** have no shortcut.
29. Confirm editing shortcuts: `Ctrl+/` Toggle Comment, `Ctrl+D` Duplicate Line / Selection, `Ctrl+Shift+K` Delete Line, `Ctrl+F` Find, `F3` / `Shift+F3` navigation, `Esc` Clear Find, `Ctrl+H` Replace, `Ctrl+G` Go To Line, `Insert` Insert/Overwrite.
30. Confirm **Help → Keyboard Shortcuts** lists the implemented bindings above without inventing Properties/Delete File bindings.
31. Confirm **View Only** prevents mutating Edit operations while Copy, Select All and Go To Line remain usable, and the first blocked edit explains how to disable View Only.
32. Confirm no status/Properties field reports **Structure OK**, source validation, lint or inferred content type.
33. Confirm there is no Run/Launch source action, Node/npm control, compiler, debugger, LSP/autocomplete engine, embedded terminal, browser preview or project/workspace manager.
34. Open a short document and scroll to EOF. Confirm there is no excessive blank scroll region below the final line; Go To Line still explicitly centres its destination.
35. Disable Word Wrap, create a long line and confirm the line-number gutter ends **above** the visible native horizontal scrollbar. With no horizontal scrollbar, the gutter uses the normal full editor height.
36. With two windows open, modify favourites/snippets/templates/defaults in one and unrelated layout/theme/sidebar settings in the other. Confirm unrelated newer state is neither erased nor resurrected.
37. Simulate/uncover a preference persistence failure and confirm one warning is shown for the failure episode, current in-memory state remains usable, and a later successful save persists the latest authoritative state.
38. Launch with a nonexistent/unreadable startup path and confirm JSTS returns to the canonical Start state rather than a partially active document state.
39. Confirm **F1 / Help → Documentation** opens the canonical public root `README.md` (or its identical packaged AppImage copy) without network access.
40. Confirm About identifies **JSTS Pad 0.3.0**; the Suite component declares `desktop_id: jsts-pad` and `appstream_id: io.github.brunonlinespace.jsts-pad`; those desktop/AppStream fields remain declarations for external generic packaging; **Friendly. Fast. Focused.** and the no-execution/lint/source-check scope remain unchanged.
41. Verify System/Dark/Light application appearance through the application-owned resources in Portable/source. Native packaged-runtime parity remains an external factory/platform validation step. Confirm official transparent JSTS artwork is unchanged.
42. On Linux, confirm **Documentation**, GitHub/Issues, **Open Containing Folder** and ordinary host opening still use the native freedesktop path (`xdg-open`, with `gio open` fallback), and that external-editor desktop fallback is used only after `xdg-mime` confirms it is not JSTS.
43. On native Windows validation, confirm Documentation/files/folders/HTTPS URLs use the Windows shell association, **Open in External Editor** honours `JSTS_PAD_EDITOR` then known editors with Notepad as a safe final fallback, and an override pointing to `jsts-pad.exe` is rejected. Do not mark this item passed from source simulation alone.
44. Confirm the source archive root contains exactly `README.md`, `LICENSE`, `main.py`, `suite-pythoine-component.json`, `jsts_pad/`, with no cache/build artefacts or bundled packaging tree.
45. On Windows Portable source, confirm `jsts_pad\windows\run-jsts-pad.cmd` launches the canonical root `main.py`, handles a source path containing spaces, prefers `py -3`, falls back to `python`, and performs no installation/system modification.

## Historical release-specific QA records — not current acceptance

The sections below are preserved as historical release records. They may intentionally describe behavior that was later changed. They must **not** be used as the current acceptance checklist.

## 0.2.2 horizontal-scrollbar gutter parity acceptance

- Confirm `setCenterOnScroll(False)` remains enabled and `setCenterOnScroll(True)` remains absent.
- Confirm Go To Line retains explicit `centerCursor()`.
- Confirm `resizeEvent()` uses `_resize_gutter_above_horizontal_scrollbar()`.
- Confirm the helper subtracts native horizontal-scrollbar height only while the scrollbar is visible and clamps height at zero.
- Confirm main and embedded `CodeEditor` instances share the same geometry implementation.
- Confirm all 0.2.1 and earlier regression contracts remain green.

## 0.2.1 embedded editor completion acceptance

- Confirm custom template and custom snippet editing surfaces use `CodeEditor(..., embedded=True)` rather than bare `QPlainTextEdit`.
- Confirm embedded editors follow JS/TS/JSX/TSX language selection, Dark/Light Editor scheme, source font and tab width, with line numbers visible and word wrap off.
- Confirm existing syntax scanner and bracket/tag matching are reused.
- Confirm embedded editors reject local-file drop semantics and do not replace the main document editor.
- Confirm all 0.2.0 transaction and earlier audit regression contracts remain green.

## 0.2.0 template transaction acceptance

- Add Custom and Duplicate & Edit must not call persistent creation before Save Custom.
- Invalid template drafts are rejected by a pure pre-commit validator.
- Existing records remain unchanged after invalid validation.
- Existing-template save remains stable-ID based.
- All 0.1.4–0.1.9 regression contracts remain green.

## 0.1.9 distribution/help truthfulness acceptance

- Confirm AppStream no longer advertises source checks or automatic lint capability.
- Confirm Help → Documentation / F1 opens the canonical public root `README.md` in source mode and the identical packaged public README in AppImage mode.
- Confirm AppImage/Frozen packaging carries the root public README rather than using the internal docs README as F1 content.
- Confirm internal current-facing docs list the four-item source root including `README.md`.
- Confirm Keyboard Shortcuts contains **Clear Find — Esc** and **Insert / Overwrite Mode — Insert**, retains the current file/Library mappings, and still shows no Properties/Delete File binding.

## 0.1.8 focused regression

- Verify external-editor override stays first, known external editors precede desktop association, JSTS self-targets are rejected, and a verified non-JSTS desktop association remains a final fallback.
- Verify a failed startup-file load calls the canonical Start-panel transition.
- Verify persistence failures are reported once until a later success, shared state remains current, and later writes can retry.

## 0.1.7 syntax highlighter correctness acceptance

- Verify quoted `https://...`, `//` and `/* ... */` sequences remain strings.
- Verify real line/block comments retain comment formatting and multiline block state closes correctly.
- Verify escaped single/double quotes do not terminate strings early.
- Verify template literals protect comment-looking text, escaped backticks and multiline template state.
- Verify JSX/TSX quoted attributes protect URL/comment delimiters.
- Verify regex literals remain code spans for the existing regex-literal colour rule.
- Verify ordinary code resumes after strings/comments/templates close.
- Verify no parser/runtime/compiler/linter/LSP dependency is added.

## 0.1.6 Library manager integrity acceptance

- Duplicate visible snippet labels retain distinct stable keys through normalisation/serialization.
- Manager list rows target snippets by `Qt.UserRole` key for Edit and Remove.
- Manager exposes Add, Edit and Remove.
- New/edit categories named `All` or `Favourites`, in any case, are rejected before persistence.
- Legacy persisted reserved-category collisions retain their snippet data and migrate to `Custom`.
- Retain all 0.1.4 shared-state and 0.1.5 custom-snippet correctness regression coverage.

## 0.1.5 custom snippet correctness acceptance

- Verify marker round-trip at beginning, middle, end, marker-only, and unmarked cases.
- Verify selected text is wrapped according to explicit marker position, including an end marker.
- Verify marker-only insertion is safe and deterministic.
- Verify exactly 64 category characters are accepted and 65 are rejected by the shared validation rule before persistence.
- Verify older custom snippet records still normalize and serialize correctly.
- Retain all 0.1.4 shared-state regression coverage.

## 0.1.4 shared preference/data integrity acceptance

- Verify stale-window layout/theme/sidebar saves cannot erase newer favourites, custom snippets, custom templates or default-new-document state.
- Verify removal of a favourite is not resurrected by an unrelated stale-window save.
- Verify same-setting conflicts remain last-explicit-change-wins.
- Verify authoritative snapshots are deep copies rather than shared mutable collections.
- Verify transient Library sidebar hide is not part of persisted preference state.
- Verify existing 0.1.3 configuration loads without migration.
- Verify atomic config replacement remains in use.
- Final dependency-light regression suite: **71/71 pass**.

## 0.1.3 README filename contract acceptance

- Source root must contain `README.md` and must not contain extensionless `README`.
- AppImage builder must require `${PROJECT_ROOT}/README.md`.
- Locked public README must differ from 0.1.2 only by version-number substitutions.
- 0.1.2 EOF scrolling regression remains green.

## 0.1.2 editor scrolling acceptance

- Open a short document with many empty viewport rows, move to the final line and scroll. Confirm the final lines remain naturally near the bottom and the former excessive blank scroll region below EOF is gone.
- Use Go To Line and confirm the destination line is still explicitly centered.
- Confirm no unrelated gutter/layout behavior changed.

## 0.1.1 publication/package-contract acceptance

- Confirm source root contains exactly `README`, `main.py`, `suite-pythoine-component.json`, and `jsts_pad/`.
- Confirm root `README` is the approved public README with only the release version advanced to 0.1.1.
- Confirm the Fedora AppImage builder requires root `README` and records its SHA-256 in build provenance.
- Confirm application behavior remains identical to 0.1.0.

## 0.1.0 packaging acceptance

- Confirm Suite Pythoine identifies JSTS Pad as editor `jsts-pad`, version `0.1.0`, with `.js`, `.mjs`, `.cjs`, `.ts`, `.mts`, `.cts`, `.jsx` and `.tsx` routing.
- Build through `jsts_pad/packaging/fedora/build-appimage.sh` and confirm AppDir plus final-AppImage default/dark/light/system GUI and version smoke tests pass.
- Confirm About displays **Friendly. Fast. Focused.**
- Confirm editor, Library, document, theme, shortcut and workflow behavior matches `0.0.1-exp1-r9`.

## 0.0.1-exp1-r9 focused GUI regression

- With favourites for the active document type, open Library and confirm Favourites is selected by default.
- With no favourites for the active document type, open Library and confirm All is selected by default.
- Confirm the behavior in both sidebar and floating Library modes and after changing document type.
- Remove the final favourite while Favourites is selected and confirm Library falls back to All.

## 0.0.1-exp1-r8 focused GUI regression

- Select View → Library → Left Sidebar, click the sidebar `×`, and confirm the sidebar closes without changing the checked placement to Floating Only.
- Press `Ctrl+L` and confirm the same Left Sidebar returns. Repeat for Right Sidebar.
- Confirm Floating Only behavior remains unchanged.

## 0.0.1-exp1-r7 focused GUI regression

- Confirm **Open in External Editor** uses `Ctrl+Shift+E`.
- Confirm **Properties** has no keyboard shortcut and is absent from the Keyboard Shortcuts listing.

## 0.0.1-exp1-r6 focused GUI regression

- Confirm embedded Left/Right Library sidebar mode omits the lower custom snippet management buttons.
- Confirm Floating Library still shows Add/Edit/Remove/Manage custom snippet controls.

## Historical baseline QA record

## Automated

From the portable source root:

```bash
bash jsts_pad/qa/run-qa.sh
```

The dependency-free suite covers document profiles, templates, Library data, file I/O, runtime paths/launcher safety, packaging identity, official artwork, no-execution boundaries, portable-tree policy and release metadata.

## Fedora GUI acceptance checklist

1. Start JSTS Pad with no file and fresh preferences. Confirm the **real main window** shows **Start a Document** and no splash/dialog can be dismissed into an untyped editor.
2. Confirm factory behavior is **Always Ask**.
3. Create JavaScript, TypeScript, JSX and TSX documents; confirm title, template, syntax colour and Library follow the selected type.
4. Check **Use this type and template as my default**, restart, and confirm file-less launch directly creates that selection.
5. Use **File → Default New Document… → Always Ask**, restart, and confirm Start a Document returns.
6. Confirm `Ctrl+N` uses the configured default or opens the New chooser when set to Always Ask; **File → New Type…** always asks.
7. Open `.js`, `.mjs`, `.cjs`, `.ts`, `.mts`, `.cts`, `.jsx`, `.tsx`; confirm extension-driven type selection.
8. Switch type with **File → Document Type**. Confirm source text is unchanged and only interpretation changes; confirm there is no permanent Document Type toolbar shortcut.
9. Switch a saved `.js` to TypeScript and press Save. Confirm the mismatch warning offers Save Anyway / Save As… / Cancel.
10. Verify JavaScript/TypeScript brace/bracket/parenthesis matching and JSX/TSX named-tag matching.
11. Verify `Ctrl+/`, `Ctrl+D`, `Ctrl+Shift+K`, Find/Replace and Go To Line.
12. Exercise the Library for each type; add/edit/remove a custom snippet; favourites survive restart.
13. Duplicate & Edit a factory template, include `[[cursor]]`, create from it, and verify caret placement. Factory template remains unchanged.
14. Confirm JSTS Pad does not display automatic structure/type/lint results in the status bar or Properties and does not silently inspect content to guess another type.
15. Confirm there is no Run/Launch JavaScript action, Node/npm control, embedded terminal, debugger, project manager or browser preview.
16. Confirm toolbar order begins **File / Edit / View / Library / Help** with no permanent Document Type button.
17. Confirm View Only blocks editing and its first blocked edit explains how to disable protection.
18. Exercise external-change protection, rename/duplicate/delete, drag/drop and 25 MiB file/paste safety paths.
19. On AppImage, verify System/Dark/Light chrome modes and the official transparent JSTS artwork.
## 0.0.1-exp1-r1 focused GUI regression

21. With **Always Ask** enabled, select each of the four **View → Layout** modes, restart with no file, and confirm the initial **Start a Document** screen preserves the exact toolbar/Find-bar ordering. Inline modes keep Find inline; split modes show the dedicated Find bar on the chosen top/bottom side.
22. On the no-document Start screen, switch between all four layouts without opening a file and confirm the Find bar never disappears or drops below the requested side.
23. Create/open a document after each Start-screen layout and confirm the same ordering is retained when the workspace switches from Start to editor/Library.
24. Confirm **View → Dark Editor** is checked by default with fresh preferences. Untick it and verify the editor canvas, gutter, syntax colours, search highlights, current-line and bracket colours switch to the paired light palette; restart and confirm persistence.
25. In an AppImage, toggle **Dark Mode** independently from **Dark Editor** in all four combinations and confirm chrome changes do not override the editor choice.
26. Confirm **View → File Drag and Drop** contains exactly **Opens on Active Window** and **Opens on New Window**, and both retain their existing drag/drop behavior and persistence.


## 0.0.1-exp1-r2 focused GUI regression

27. Launch with **Always Ask** and no document. In each of the four Layout modes, confirm the configured Find bar is still visible in its correct inline/top/bottom position but all Find controls are disabled/greyed.
28. Create or open a document and confirm the visible Find bar immediately becomes enabled without changing layout. Return to the no-document Start state through a file-removal path and confirm it becomes disabled again.
29. Confirm the View submenu is labelled exactly **File Drag and Drop**, with **Opens on Active Window** and **Opens on New Window** unchanged.
30. On **Start a Document**, open **Edit** and confirm every command is visible but disabled/greyed. Create or open a document and confirm the commands become available again; enable **View Only** and confirm only mutating Edit commands are disabled while Copy, Select All and Go To Line remain usable.


## 0.0.1-exp1-r4 focused GUI regression

31. With **View → Library → Left Sidebar**, open a document and confirm the embedded Library uses a catalogue drop-down rather than tabs and has a small **×** close button. Click × and confirm the View choice becomes **Floating Only**. Repeat on the right.
32. Open **Library → Library...** and confirm the floating Library still uses tabs.
33. In **Split — Toolbar Up / Search Down**, verify the toolbar spans the whole window, the left/right Library sidebar spans the full workspace height, and Find appears only below the editor column.
34. In **Split — Toolbar Down / Search Top**, verify Find appears only above the editor column, the left/right Library sidebar spans the full workspace height, and the toolbar spans the whole window at the bottom.
35. Return to **Start a Document** with a saved Left or Right Library preference. Confirm the Library is hidden, the Find bar remains visible-but-disabled in the selected layout, and opening/creating a document restores the saved sidebar automatically.
36. Confirm the status bar has no **Structure OK**, structure warning, type-content hint, or other automatic checker field; Properties likewise has no document-check row.

## 0.0.1-exp1-r5 focused GUI regression

37. Confirm the toolbar contains exactly the new code shortcuts **Comment** and **Duplicate** after the menu controls, with no Document Type shortcut restored. On **Start a Document**, both are disabled because their backing Edit actions are disabled; they enable with an editable document and follow View Only state.
38. For JavaScript, TypeScript, JSX and TSX, open the Library and confirm the previous built-ins still exist. Spot-check new entries such as `console.log`, `Promise.all()`, `Object.entries()`, `Partial`, `satisfies`, `type guard`, `useState`, controlled input, typed mouse event and typed `useState`.
39. Select **View → Library → Left Sidebar**. Press `Ctrl+L` repeatedly and confirm the left sidebar hides/shows without changing the checked Left Sidebar preference. Repeat with Right Sidebar. Confirm Start a Document still suppresses the embedded sidebar.
40. Select **Floating Only**. Press `Ctrl+L` and confirm the floating Library opens; press it again and confirm the floating Library closes.
41. Confirm **Delete File** has no keyboard shortcut. Verify **Properties** `Alt+Enter`, **Open in External Editor** `Ctrl+Alt+O`, **Rename** `F2`, **Duplicate File** `Ctrl+Shift+D`, and **Open Containing Folder** `Ctrl+Shift+O`; confirm the Keyboard Shortcuts dialog shows the same mappings.

