#!/usr/bin/env python3
from __future__ import annotations
import ast, re, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; PKG=ROOT/'jsts_pad'

class SourceContractTests(unittest.TestCase):
    def test_all_python_parses(self):
        for p in [ROOT/'main.py', *PKG.rglob('*.py')]:
            if '__pycache__' in p.parts: continue
            with self.subTest(path=p.name): ast.parse(p.read_text(encoding='utf-8'), filename=str(p))
    def test_editor_profiles_and_actions_present(self):
        src=(PKG/'code_editor.py').read_text()
        for token in ('javascript','typescript','jsx','tsx','delete_current_line','duplicate_current_line_or_selection','toggle_comment','_matching_bracket_selections'):
            self.assertIn(token,src)
    def test_app_has_start_document_and_default_workflow(self):
        src=(PKG/'app.py').read_text()
        for token in ('Start a Document','Default New Document…','New Type…','Use this type and template as my default','Document Type'):
            self.assertIn(token,src)
    def test_start_panel_uses_shared_workspace_stack(self):
        src=(PKG/'app.py').read_text()
        self.assertIn('QStackedWidget', src)
        self.assertIn('self.workspace_stack = QStackedWidget(self)', src)
        self.assertIn('self.workspace_stack.addWidget(self.start_panel)', src)
        self.assertIn('self.workspace_stack.addWidget(self.workspace_splitter)', src)
        layout=src[src.index('    def _apply_layout_mode'):src.index('    def set_library_sidebar_position')]
        self.assertIn('self.workspace_stack', layout)
        self.assertNotIn('self.main_layout.addWidget(self.workspace_splitter', layout)
        start=src[src.index('    def _show_start_panel'):src.index('    def _show_document_workspace')]
        self.assertIn('self.workspace_stack.setCurrentWidget(self.start_panel)', start)
        self.assertNotIn('self.search_container.hide()', start)
        self.assertNotIn('self.bottom_search.hide()', start)
        self.assertIn('self._set_find_bars_enabled(False)', start)
        document=src[src.index('    def _show_document_workspace'):src.index('    def _handle_startup_without_file')]
        self.assertIn('self._set_find_bars_enabled(True)', document)
        helper=src[src.index('    def _set_find_bars_enabled'):src.index('    def _show_start_panel')]
        self.assertIn('find_bar.setEnabled(bool(enabled))', helper)
    def test_edit_menu_is_disabled_without_document(self):
        src=(PKG/'app.py').read_text()
        state=src[src.index('    def _update_edit_action_state'):src.index('    # ------------------------------------------------------------------\n    # View behavior')]
        self.assertIn('has_document = self.document_active', state)
        self.assertIn('for action in self.edit_menu.actions()', state)
        self.assertIn('action.setEnabled(has_document)', state)
        self.assertIn('if not has_document:', state)
        self.assertIn('editing_enabled = not self.view_only', state)
        start=src[src.index('    def _show_start_panel'):src.index('    def _show_document_workspace')]
        document=src[src.index('    def _show_document_workspace'):src.index('    def _handle_startup_without_file')]
        self.assertIn('self._update_edit_action_state()', start)
        self.assertIn('self._update_edit_action_state()', document)

    def test_dark_editor_is_persistent_and_independent(self):
        src=(PKG/'app.py').read_text()
        for token in ('self.dark_editor = True', 'boolean_value("dark_editor", self.dark_editor)', '"dark_editor": self.dark_editor', '"Dark Editor"', 'def toggle_dark_editor'):
            self.assertIn(token, src)
        apply_theme=src[src.index('    def apply_appearance_theme'):src.index('    def set_appearance_theme')]
        self.assertNotIn('set_color_scheme', apply_theme)
        apply_prefs=src[src.index('    def _apply_preferences'):src.index('    def toggle_view_only')]
        self.assertIn('self.editor.set_color_scheme("dark" if self.dark_editor else "light")', apply_prefs)
    def test_drag_drop_menu_labels(self):
        src=(PKG/'app.py').read_text()
        for token in ('"File Drag and Drop"', '"Opens on Active Window"', '"Opens on New Window"'):
            self.assertIn(token, src)
        self.assertNotIn('"Behaviour"', src)
        self.assertNotIn('"File Drag Drop"', src)
        self.assertNotIn('"Drag and drop opens on active window"', src)
        self.assertNotIn('"Drag and drop opens on new window"', src)
    def test_toolbar_order_contract(self):
        src=(PKG/'app.py').read_text()
        block=src[src.index('for label, menu in ('):src.index('self.primary_controls =',src.index('for label, menu in ('))]
        positions=[block.index(f'("{x}"') for x in ('File','Edit','View','Library','Help')]
        self.assertEqual(positions,sorted(positions))
        self.assertNotIn('document_type_button',src)
        self.assertIn('self.document_type_file_menu = self.file_menu.addMenu("Document Type")',src)
    def test_r5_toolbar_code_shortcuts(self):
        src=(PKG/'app.py').read_text()
        self.assertIn('self.comment_toolbar_button.setText("Comment")',src)
        self.assertIn('self.comment_toolbar_button.clicked.connect(self.comment_action.trigger)',src)
        self.assertIn('self.duplicate_toolbar_button.setText("Duplicate")',src)
        self.assertIn('self.duplicate_toolbar_button.clicked.connect(self.duplicate_action.trigger)',src)
        self.assertIn('self.comment_toolbar_button.setEnabled(self.comment_action.isEnabled())',src)
        self.assertIn('self.duplicate_toolbar_button.setEnabled(self.duplicate_action.isEnabled())',src)

    def test_r5_file_and_library_shortcuts(self):
        src=(PKG/'app.py').read_text()
        for token in (
            'QKeySequence("Ctrl+Shift+E")',
            'QKeySequence("F2")',
            'QKeySequence("Ctrl+Shift+D")',
            'QKeySequence("Ctrl+Shift+O")',
            'QKeySequence("F9")',
            'QKeySequence("Shift+F9")',
        ):
            self.assertIn(token,src)
        self.assertNotIn('QKeySequence("Ctrl+Delete")',src)
        self.assertNotIn('QKeySequence("Alt+Enter")',src)
        self.assertNotIn('QKeySequence("Ctrl+Alt+O")',src)
        for obsolete in ('QKeySequence("Ctrl+Alt+E")','QKeySequence("Ctrl+Alt+R")','QKeySequence("Ctrl+Alt+D")','QKeySequence("Ctrl+Alt+F")','QKeySequence("Ctrl+Alt+L")'):
            self.assertNotIn(obsolete,src)
        toggle=src[src.index('    def toggle_library_visibility'):src.index('    def show_library')]
        self.assertIn('self.library_sidebar_position in ("left", "right")',toggle)
        self.assertIn('self._library_sidebar_shortcut_hidden',toggle)
        self.assertIn('self.library_dialog.isVisible()',toggle)
        sidebar=src[src.index('    def _apply_library_sidebar_position'):src.index('    def set_drop_open_mode')]
        self.assertIn('or self._library_sidebar_shortcut_hidden',sidebar)
    def test_014_shared_preference_state_contract(self):
        src=(PKG/'app.py').read_text()
        state=(PKG/'preference_state.py').read_text()
        self.assertIn('PREFERENCE_STORES: dict[Path, SharedPreferenceState]',src)
        self.assertIn('store.commit(',src)
        self.assertIn('window._receive_shared_preferences(merged)',src)
        self.assertIn('data = self._read_preference_file()',src)
        self.assertIn('data.update(merged)',src)
        self.assertIn('class SharedPreferenceState',state)
        self.assertIn('baseline_dict[key] != value',state)


    def test_r015_custom_snippet_marker_and_category_contract(self):
        app=(PKG/'app.py').read_text()
        catalog=(PKG/'library_catalog.py').read_text()
        self.assertIn('has_cursor_marker: bool = False', catalog)
        self.assertIn('CURSOR_MARKER + spec.closing if spec.has_cursor_marker else ""', catalog)
        self.assertIn('def compose_library_insertion', catalog)
        self.assertIn('if not valid_custom_snippet_category(category):', app)
        self.assertIn('compose_library_insertion(spec, selected)', app)
        dialog=app[app.index('class SnippetEditorDialog'):app.index('class LibraryPanel')]
        self.assertIn('spec.has_cursor_marker', dialog)

    def test_r016_custom_snippet_manager_uses_stable_keys(self):
        app=(PKG/'app.py').read_text()
        catalog=(PKG/'library_catalog.py').read_text()
        manager=app[app.index('class CustomSnippetManagerDialog'):app.index('class LibraryPanel')]
        self.assertIn('item.setData(Qt.ItemDataRole.UserRole, spec.key)', manager)
        self.assertIn('def selected_key', manager)
        self.assertIn('self.window.edit_custom_snippet(key)', manager)
        self.assertIn('self.window.remove_custom_snippet(key)', manager)
        self.assertIn('self.window.add_custom_snippet()', manager)
        manage=app[app.index('    def manage_custom_snippets'):app.index('    def toggle_library_visibility')]
        self.assertIn('CustomSnippetManagerDialog(self)', manage)
        self.assertNotIn('labels.index(', manage)
        self.assertIn('RESERVED_CUSTOM_SNIPPET_CATEGORIES', catalog)
        self.assertIn('category.strip().casefold() not in RESERVED_CUSTOM_SNIPPET_CATEGORIES', catalog)
        self.assertIn('return "Custom"', catalog)

    def test_r022_gutter_stops_above_horizontal_scrollbar(self):
        src=(PKG/'code_editor.py').read_text()
        self.assertIn('self.setCenterOnScroll(False)',src)
        self.assertNotIn('self.setCenterOnScroll(True)',src)
        self.assertIn('self.centerCursor()',src)
        self.assertIn('self._resize_gutter_above_horizontal_scrollbar()',src)
        self.assertIn('def _resize_gutter_above_horizontal_scrollbar(self) -> None:',src)
        self.assertIn('horizontal = self.horizontalScrollBar()',src)
        self.assertIn('gutter_height = contents.height()',src)
        self.assertIn('if horizontal.isVisible():',src)
        self.assertIn('gutter_height = max(0, gutter_height - horizontal.height())',src)
        self.assertIn('gutter_height,',src)

    def test_r017_highlighter_uses_state_aware_scanner(self):
        editor=(PKG/'code_editor.py').read_text()
        scanner=(PKG/'syntax_scan.py').read_text()
        self.assertIn('scan_ecmascript_line(text, previous)', editor)
        self.assertIn('if span.kind == KIND_CODE:', editor)
        self.assertNotIn('def _highlight_strings', editor)
        self.assertIn('STATE_BLOCK_COMMENT', scanner)
        self.assertIn('STATE_TEMPLATE', scanner)
        self.assertIn("if char in {\"'\", '\"'}:", scanner)
        self.assertIn('if following == "*"', scanner)
        self.assertIn('if following == "/"', scanner)


    def test_r018_startup_failure_uses_canonical_start_state(self):
        src=(PKG/'app.py').read_text()
        init=src[src.index('class JSTSPadWindow'):src.index('    # ------------------------------------------------------------------\n    # Preferences')]
        self.assertIn('if not self.load_file(initial_file, check_changes=False):',init)
        self.assertIn('self._show_start_panel()',init)
        start=src[src.index('    def _show_start_panel'):src.index('    def _show_document_workspace')]
        self.assertIn('self._set_find_bars_enabled(False)',start)
        self.assertIn('self._update_edit_action_state()',start)
        self.assertIn('self._apply_library_sidebar_position()',start)

    def test_r018_preference_failures_are_reported_and_latched(self):
        src=(PKG/'app.py').read_text()
        state=(PKG/'preference_state.py').read_text()
        save=src[src.index('    def _save_preferences'):src.index('    # ------------------------------------------------------------------\n    # UI')]
        self.assertIn('except OSError as error:',save)
        self.assertIn('PREFERENCE_FAILURES.record_failure(self.config_file)',save)
        self.assertIn('PREFERENCE_FAILURES.record_success(self.config_file)',save)
        self.assertIn('retry_failed_write = PREFERENCE_FAILURES.is_failed(self.config_file)',save)
        self.assertIn('if not changed and not retry_failed_write:',save)
        self.assertIn('self._show_preference_persistence_error(persistence_error)',save)
        self.assertIn('window._receive_shared_preferences(merged)',save)
        self.assertIn('class PersistenceFailureGuard',state)

    def test_r018_external_editor_order_and_self_guard(self):
        src=(PKG/'runtime_launcher.py').read_text()
        block=src[src.index('    def open_in_external_editor'):src.index('    def _desktop_open_command')]
        known=block.index('for executable in self._known_external_editors():')
        desktop=block.index('desktop = self._verified_desktop_editor_command(target)')
        self.assertLess(known,desktop)
        self.assertIn('def _command_points_to_jsts',block)
        self.assertIn('def _query_default_desktop_id',block)
        self.assertIn('xdg-mime',src)

    def test_r027_cross_platform_host_integration_contract(self):
        src=(PKG/'runtime_launcher.py').read_text()
        self.assertIn('getattr(os, "startfile", None)',src)
        self.assertIn('def _split_windows_command_line',src)
        self.assertIn('PureWindowsPath',src)
        self.assertIn('"notepad.exe"',src)
        self.assertIn('if not self._is_windows():',src)
        self.assertIn('desktop = self._verified_desktop_editor_command(target)',src)
        self.assertIn('"xdg-open"',src); self.assertIn('"gio"',src); self.assertIn('"xdg-mime"',src)
        self.assertNotIn('shell=True',src); self.assertNotIn('os.system(',src)


    def test_r020_template_manager_uses_unsaved_drafts_until_save(self):
        app=(PKG/'app.py').read_text()
        templates=(PKG/'templates.py').read_text()
        manager=app[app.index('class TemplateManagerDialog'):app.index('class SnippetEditorDialog')]
        add_block=manager[manager.index('    def _add_custom'):manager.index('    def _duplicate_selected')]
        duplicate_block=manager[manager.index('    def _duplicate_selected'):manager.index('    def _save_selected')]
        save_block=manager[manager.index('    def _save_selected'):manager.index('    def _delete_selected')]
        draft_block=manager[manager.index('    def _begin_new_draft'):manager.index('    def _check_new_template_capacity')]
        self.assertIn('self._new_draft = True', draft_block)
        self.assertIn('self._draft_language = language', draft_block)
        self.assertNotIn('_save_preferences', draft_block)
        self.assertNotIn('add_custom_template(', add_block)
        self.assertNotIn('add_custom_template(', duplicate_block)
        self.assertIn('self.window.add_custom_template(', save_block)
        self.assertIn('self.window.update_custom_template(', save_block)
        self.assertIn('validate_custom_template_fields(', app)
        self.assertIn('def validate_custom_template_fields(', templates)


    def test_r021_embedded_editors_use_code_editor_without_file_semantics(self):
        app=(PKG/'app.py').read_text()
        editor=(PKG/'code_editor.py').read_text()
        template=app[app.index('class TemplateManagerDialog'):app.index('class SnippetEditorDialog')]
        snippet=app[app.index('class SnippetEditorDialog'):app.index('class CustomSnippetManagerDialog')]
        for block in (template, snippet):
            self.assertIn('CodeEditor(self, embedded=True)', block)
            self.assertNotIn('QPlainTextEdit(', block)
            self.assertIn('set_line_numbers_visible(True)', block)
            self.assertIn('set_word_wrap_enabled(False)', block)
            self.assertIn('set_editor_font(', block)
            self.assertIn('set_color_scheme(', block)
            self.assertIn('set_source_language(', block)
        self.assertIn('self.content_edit.set_tab_width_spaces(self.window.tab_width_spaces)', template)
        self.assertIn('self.content_edit.set_tab_width_spaces(window.tab_width_spaces)', snippet)
        self.assertIn('def __init__(self, parent: QWidget | None = None, *, embedded: bool = False)', editor)
        self.assertIn('self._embedded_mode = bool(embedded)', editor)
        drop=editor[editor.index('    def dragEnterEvent'):editor.index('    def _apply_pending_full_paste')]
        self.assertIn('if self._embedded_mode:', drop)
        self.assertIn('event.ignore()', drop)
        self.assertIn('self.editor = CodeEditor(self)', app)
        self.assertNotIn('self.editor = CodeEditor(self, embedded=True)', app)

    def test_r019_documentation_targets_canonical_root_readme(self):
        src=(PKG/'app.py').read_text()
        docs=src[src.index('    def _documentation_path'):src.index('    def open_github_repository')]
        self.assertIn('return self.runtime_paths.documentation_path',docs)
        self.assertNotIn('package_root / "docs" / "README.md"',docs)
        runtime=(PKG/'runtime_paths.py').read_text()
        self.assertIn('self.launcher_root / "README.md"',runtime)
        self.assertIn('/ "usr"',runtime)
        self.assertIn('/ "share"',runtime)
        self.assertIn('/ "doc"',runtime)
        self.assertIn('/ "jsts-pad"',runtime)

    def test_r019_shortcut_inventory_matches_implemented_bindings(self):
        src=(PKG/'app.py').read_text()
        dialog=src[src.index('    def show_shortcuts_dialog'):src.index('    def show_about_dialog')]
        self.assertIn('("Clear Find", "Esc")',dialog)
        self.assertIn('("Insert / Overwrite Mode", "Insert")',dialog)
        self.assertIn('("Open in External Editor", "Ctrl+Shift+E")',dialog)
        self.assertIn('("Open Containing Folder", "Ctrl+Shift+O")',dialog)
        self.assertIn('("Duplicate File", "Ctrl+Shift+D")',dialog)
        self.assertIn('("Rename", "F2")',dialog)
        self.assertNotIn('("Properties",',dialog)
        self.assertNotIn('("Delete File",',dialog)

    def test_checker_is_fully_removed(self):
        src=(PKG/'app.py').read_text()
        for token in ('source_checks','check_source','content_language_hint','document_check_label','document_check_summary','Structure OK'):
            self.assertNotIn(token,src)
        self.assertFalse((PKG/'source_checks.py').exists())
        self.assertFalse((PKG/'qa/tests/test_source_checks.py').exists())
        properties=src[src.index('    def show_properties'):src.index('    def _documentation_path')]
        self.assertNotIn('Document check:',properties)

    def test_sidebar_library_is_compact_and_closable(self):
        src=(PKG/'app.py').read_text()
        self.assertIn('self.library_sidebar = LibraryPanel(self, sidebar_mode=True)',src)
        self.assertIn('self.catalogue_combo = QComboBox(self)',src)
        self.assertIn('self.close_sidebar_button.setText("×")',src)
        self.assertIn('self.window.close_library_sidebar',src)
        close=src[src.index('    def close_library_sidebar'):src.index('    def _apply_library_sidebar_position')]
        self.assertIn('self._library_sidebar_shortcut_hidden = True',close)
        self.assertIn('self._apply_library_sidebar_position()',close)
        self.assertNotIn('set_library_sidebar_position',close)
        self.assertIn('_save_preferences()',close)
        sidebar_init=src[src.index('class LibraryPanel'):src.index('class LibraryDialog')]
        self.assertIn('if not self.sidebar_mode:',sidebar_init)
        self.assertIn('self.add_custom_button = None',sidebar_init)
        self.assertIn('self.export_button = None',sidebar_init)
        dialog=src[src.index('class LibraryDialog'):src.index('class JSTSPadWindow')]
        self.assertIn('self.panel = LibraryPanel(window, self)',dialog)
        self.assertNotIn('sidebar_mode=True',dialog)

    def test_library_defaults_to_favourites_when_available(self):
        src=(PKG/'app.py').read_text()
        panel=src[src.index('class LibraryPanel'):src.index('class LibraryDialog')]
        self.assertIn('def _has_current_language_favourites',panel)
        self.assertIn('return "Favourites" if self._has_current_language_favourites() else "All"',panel)
        self.assertIn('language_changed = language != self._catalogue_language',panel)
        self.assertIn('if not self._category_signature or language_changed',panel)
        self.assertIn('self._set_current_category("All")',panel)

    def test_r025_identity_fields_are_semantically_separate(self):
        import json
        component=json.loads((ROOT/'suite-pythoine-component.json').read_text())
        self.assertEqual(component['id'],'jsts-pad')
        self.assertEqual(component['desktop_id'],'jsts-pad')
        self.assertEqual(component['appstream_id'],'io.github.brunonlinespace.jsts-pad')
        self.assertEqual(component['repository'],'https://github.com/pythoine/jsts-pad')
        self.assertIn('application.setDesktopFileName("jsts-pad")',(PKG/'app.py').read_text())
        self.assertFalse((PKG/'packaging').exists())

    def test_split_find_is_inside_editor_column_and_sidebar_hidden_on_start(self):
        src=(PKG/'app.py').read_text()
        self.assertIn('self.editor_column = QWidget(self)',src)
        self.assertIn('self.workspace_splitter.addWidget(self.editor_column)',src)
        layout=src[src.index('    def _apply_layout_mode'):src.index('    def set_library_sidebar_position')]
        self.assertIn('self.editor_column_layout.addWidget(self.bottom_search)',layout)
        self.assertIn('if split and self.document_active:',layout)
        sidebar=src[src.index('    def _apply_library_sidebar_position'):src.index('    def set_drop_open_mode')]
        self.assertIn('not self.document_active',sidebar)
        self.assertIn('or position == "disabled"',sidebar)
        self.assertIn('editor_column = self.editor_column',sidebar)
        start=src[src.index('    def _show_start_panel'):src.index('    def _show_document_workspace')]
        document=src[src.index('    def _show_document_workspace'):src.index('    def _handle_startup_without_file')]
        self.assertIn('self._apply_library_sidebar_position()',start)
        self.assertIn('self._apply_library_sidebar_position()',document)

    def test_r023_document_growth_paths_are_bounded(self):
        editor=(PKG/'code_editor.py').read_text()
        app=(PKG/'app.py').read_text()
        safety=(PKG/'text_safety.py').read_text()
        self.assertIn('MAX_DOCUMENT_CHARACTERS = 25 * 1024 * 1024', safety)
        self.assertIn('def edit_fits_document_limit(', safety)
        for token in (
            'self._reject_document_growth("Typing")',
            'self._reject_document_growth("Input")',
            'self._reject_document_growth("New line")',
            'self._reject_document_growth("Indentation")',
            'self._reject_document_growth("Commenting")',
        ):
            self.assertIn(token, editor)
        self.assertIn('if not self.can_insert_text(text, cursor):', editor)
        self.assertIn('if not self.editor.can_insert_text(insertion, cursor):', app)

    def test_r023_current_qa_supersedes_historical_conflicts(self):
        qa=(PKG/'docs/QA.md').read_text()
        current='## Current 0.3.0 acceptance — authoritative'
        historical='## Historical release-specific QA records — not current acceptance'
        self.assertIn(current, qa)
        self.assertIn(historical, qa)
        self.assertLess(qa.index(current), qa.index(historical))
        current_block=qa[qa.index(current):qa.index(historical)]
        self.assertIn('only hides the sidebar', current_block)
        self.assertIn('Ctrl+Shift+E', current_block)
        self.assertIn('Properties** / **Delete File** have no shortcut', current_block)

    def test_no_preview_or_source_execution_actions(self):
        src=(PKG/'app.py').read_text()
        self.assertNotIn('Preview in default browser',src)
        for pattern in (r'"Run JavaScript"',r'"Run TypeScript"',r'"Launch"\s*,\s*self\.',r'node_command',r'npm_command'):
            self.assertIsNone(re.search(pattern,src,re.I))
    def test_edit_menu_reviewed_labels(self):
        src=(PKG/'app.py').read_text()
        self.assertIn('"Toggle Comment"',src); self.assertIn('"Duplicate Line / Selection"',src); self.assertIn('"Delete Line"',src); self.assertIn('QKeySequence("Ctrl+Shift+K")',src)
    def test_json_profile_absent(self):
        profiles=(PKG/'document_profiles.py').read_text().lower(); self.assertNotIn('"json"',profiles)
    def test_jsts_identity_not_old_product_identity(self):
        checked=[PKG/'app.py',PKG/'document_profiles.py',ROOT/'suite-pythoine-component.json']
        for p in checked:
            text=p.read_text().lower(); self.assertNotIn('timblee pad',text); self.assertNotIn('sheepy pad',text)

if __name__ == "__main__": unittest.main()
