#!/usr/bin/env python3
from __future__ import annotations
import unittest
from jsts_pad.document_profiles import DOCUMENT_TYPE_ORDER
from jsts_pad.templates import (
    BUILTIN_TEMPLATES, CURSOR_MARKER, MAX_CUSTOM_TEMPLATES,
    default_template_id, normalise_custom_templates, serialise_custom_templates,
    validate_custom_template_fields, MAX_TEMPLATE_NAME, MAX_TEMPLATE_CHARACTERS,
)
from jsts_pad.library_catalog import (
    COMMON_JS, JSX_EXTRA, TSX_EXTRA, TS_EXTRA,
    MAX_CUSTOM_SNIPPETS, MAX_SNIPPET_CATEGORY, LibrarySpec, builtins_for_language,
    compose_library_insertion, normalise_custom_snippets, serialise_custom_snippets,
    valid_custom_snippet_category,
)

class TemplateLibraryTests(unittest.TestCase):
    def test_each_language_has_blank_factory_default(self):
        by_id={s.template_id:s for s in BUILTIN_TEMPLATES}
        for language in DOCUMENT_TYPE_ORDER:
            spec=by_id[default_template_id(language)]
            self.assertEqual(spec.language, language)
            self.assertTrue(spec.builtin)
            self.assertEqual(spec.content, "")
    def test_richer_factory_templates_exist(self):
        ids={s.template_id for s in BUILTIN_TEMPLATES}
        for wanted in {"javascript:module","javascript:browser","typescript:module","jsx:component","tsx:component"}:
            self.assertIn(wanted, ids)
    def test_factory_cursor_marker_is_at_most_once(self):
        self.assertTrue(all(s.content.count(CURSOR_MARKER) <= 1 for s in BUILTIN_TEMPLATES))
    def test_custom_template_normalisation(self):
        raw=[{"id":"user:1","language":"tsx","name":" My TSX ","content":"<div>[[cursor]]</div>"}, {"id":"bad","language":"tsx","name":"x","content":"x"}]
        result=normalise_custom_templates(raw)
        self.assertEqual(len(result),1); self.assertEqual(result[0].name,"My TSX")
        self.assertEqual(serialise_custom_templates(result)[0]["language"],"tsx")
    def test_custom_template_limit(self):
        raw=[{"id":f"user:{i}","language":"javascript","name":str(i),"content":""} for i in range(MAX_CUSTOM_TEMPLATES+20)]
        self.assertEqual(len(normalise_custom_templates(raw)), MAX_CUSTOM_TEMPLATES)

    def test_r020_template_draft_validation_is_precommit_and_deterministic(self):
        language, name, content = validate_custom_template_fields(
            "typescript", "  Draft Name  ", "const x = [[cursor]];"
        )
        self.assertEqual((language, name, content), ("typescript", "Draft Name", "const x = [[cursor]];"))
        with self.assertRaises(ValueError):
            validate_custom_template_fields("unknown", "Name", "")
        with self.assertRaises(ValueError):
            validate_custom_template_fields("javascript", "   ", "")
        with self.assertRaises(ValueError):
            validate_custom_template_fields("javascript", "x" * (MAX_TEMPLATE_NAME + 1), "")
        with self.assertRaises(ValueError):
            validate_custom_template_fields("javascript", "Name", "x" * (MAX_TEMPLATE_CHARACTERS + 1))
        with self.assertRaises(ValueError):
            validate_custom_template_fields("javascript", "Name", "[[cursor]][[cursor]]")

    def test_r020_template_validation_does_not_mutate_existing_records(self):
        raw=[{"id":"user:keep","language":"javascript","name":"Keep","content":"original"}]
        before=normalise_custom_templates(raw)
        snapshot=serialise_custom_templates(before)
        with self.assertRaises(ValueError):
            validate_custom_template_fields("javascript", "", "replacement")
        self.assertEqual(serialise_custom_templates(before), snapshot)
    def test_library_exists_for_all_languages(self):
        for language in DOCUMENT_TYPE_ORDER:
            with self.subTest(language=language): self.assertGreater(len(builtins_for_language(language)), 8)
    def test_r5_library_is_rich_and_keeps_original_builtins(self):
        minimums={"javascript":90,"typescript":140,"jsx":130,"tsx":200}
        for language, minimum in minimums.items():
            specs=builtins_for_language(language)
            self.assertGreaterEqual(len(specs), minimum)
            self.assertEqual(len({s.key for s in specs}), len(specs))
        js_keys={s.key for s in builtins_for_language("javascript")}
        self.assertTrue({s.key for s in COMMON_JS}.issubset(js_keys))
        ts_labels={s.label for s in builtins_for_language("typescript")}
        self.assertTrue({s.label for s in TS_EXTRA}.issubset(ts_labels))
        jsx_labels={s.label for s in builtins_for_language("jsx")}
        self.assertTrue({s.label for s in JSX_EXTRA}.issubset(jsx_labels))
        tsx_labels={s.label for s in builtins_for_language("tsx")}
        self.assertTrue({s.label for s in TSX_EXTRA}.issubset(tsx_labels))
        for expected in ("console.log", "Promise.all()", "Object.entries()", "localStorage set"):
            self.assertIn(expected, {s.label for s in builtins_for_language("javascript")})
        for expected in ("type guard", "Partial", "satisfies", "type-only import"):
            self.assertIn(expected, ts_labels)
        for expected in ("useState", "controlled input", "arrow component"):
            self.assertIn(expected, jsx_labels)
        for expected in ("typed useState", "typed mouse event", "forwardRef component"):
            self.assertIn(expected, tsx_labels)
    def test_typescript_has_type_material(self):
        labels={s.label for s in builtins_for_language("typescript")}
        self.assertIn("interface", labels); self.assertIn("type alias", labels)
    def test_jsx_has_markup_material(self):
        labels={s.label for s in builtins_for_language("jsx")}
        self.assertIn("element", labels); self.assertIn("fragment", labels)
    def test_tsx_combines_types_and_markup(self):
        labels={s.label for s in builtins_for_language("tsx")}
        self.assertIn("typed Props interface", labels); self.assertIn("element", labels); self.assertIn("type alias", labels)
    def test_custom_snippet_roundtrip(self):
        raw=[{"id":"user:s","language":"typescript","name":"Typed value","category":"Types","content":"const x: string = [[cursor]];","description":"demo"}]
        result=normalise_custom_snippets(raw)
        self.assertEqual(len(result),1); self.assertFalse(result[0].builtin)
        serial=serialise_custom_snippets(result)[0]
        self.assertEqual(serial["content"], "const x: string = [[cursor]];")
    def test_r015_custom_snippet_cursor_marker_roundtrips_at_every_boundary(self):
        cases=(
            "abc[[cursor]]def",
            "[[cursor]]abc",
            "abc[[cursor]]",
            "[[cursor]]",
            "ordinary snippet",
        )
        for index, content in enumerate(cases):
            with self.subTest(content=content):
                raw=[{
                    "id":f"user:{index}",
                    "language":"javascript",
                    "name":f"Snippet {index}",
                    "category":"Custom",
                    "content":content,
                    "description":"demo",
                }]
                result=normalise_custom_snippets(raw)
                self.assertEqual(len(result),1)
                self.assertEqual(result[0].has_cursor_marker, "[[cursor]]" in content)
                self.assertEqual(serialise_custom_snippets(result)[0]["content"], content)

    def test_r015_selection_wrapping_respects_explicit_cursor_marker(self):
        middle=normalise_custom_snippets([{
            "id":"user:middle", "language":"javascript", "name":"Middle",
            "category":"Custom", "content":"before[[cursor]]after", "description":"demo",
        }])[0]
        self.assertEqual(compose_library_insertion(middle, "SELECTED"), ("beforeSELECTEDafter", 0))
        self.assertEqual(compose_library_insertion(middle, ""), ("beforeafter", len("after")))

        end=normalise_custom_snippets([{
            "id":"user:end", "language":"javascript", "name":"End",
            "category":"Custom", "content":"before[[cursor]]", "description":"demo",
        }])[0]
        self.assertEqual(compose_library_insertion(end, "SELECTED"), ("beforeSELECTED", 0))
        self.assertEqual(compose_library_insertion(end, ""), ("before", 0))

        marker_only=normalise_custom_snippets([{
            "id":"user:only", "language":"javascript", "name":"Only",
            "category":"Custom", "content":"[[cursor]]", "description":"demo",
        }])[0]
        self.assertEqual(compose_library_insertion(marker_only, "SELECTED"), ("SELECTED", 0))
        self.assertEqual(compose_library_insertion(marker_only, ""), ("", 0))

        unmarked=normalise_custom_snippets([{
            "id":"user:none", "language":"javascript", "name":"None",
            "category":"Custom", "content":"replacement", "description":"demo",
        }])[0]
        self.assertEqual(compose_library_insertion(unmarked, "SELECTED"), ("replacement", 0))

    def test_r015_category_loader_boundary_matches_editor_contract(self):
        accepted=[{
            "id":"user:ok", "language":"javascript", "name":"OK",
            "category":"x" * MAX_SNIPPET_CATEGORY, "content":"x", "description":"demo",
        }]
        rejected=[{
            "id":"user:too-long", "language":"javascript", "name":"Too long",
            "category":"x" * (MAX_SNIPPET_CATEGORY + 1), "content":"x", "description":"demo",
        }]
        self.assertTrue(valid_custom_snippet_category("x" * MAX_SNIPPET_CATEGORY))
        self.assertFalse(valid_custom_snippet_category("x" * (MAX_SNIPPET_CATEGORY + 1)))
        self.assertEqual(len(normalise_custom_snippets(accepted)), 1)
        self.assertEqual(normalise_custom_snippets(rejected), [])

    def test_r016_reserved_custom_categories_are_rejected_and_legacy_collisions_migrate(self):
        for value in ("All", "all", " ALL ", "Favourites", "favourites", "FAVOURITES"):
            with self.subTest(value=value):
                self.assertFalse(valid_custom_snippet_category(value))
        raw=[
            {"id":"user:all","language":"javascript","name":"Legacy All","category":"All","content":"x","description":"demo"},
            {"id":"user:fav","language":"javascript","name":"Legacy Fav","category":"favourites","content":"y","description":"demo"},
        ]
        result=normalise_custom_snippets(raw)
        self.assertEqual([spec.category for spec in result], ["Custom", "Custom"])
        self.assertEqual([item["category"] for item in serialise_custom_snippets(result)], ["Custom", "Custom"])

    def test_r016_duplicate_labels_preserve_unique_keys(self):
        raw=[
            {"id":"user:first","language":"javascript","name":"Duplicate","category":"Custom","content":"one","description":"first"},
            {"id":"user:second","language":"javascript","name":"Duplicate","category":"Custom","content":"two","description":"second"},
        ]
        result=normalise_custom_snippets(raw)
        self.assertEqual([spec.label for spec in result], ["Duplicate", "Duplicate"])
        self.assertEqual([spec.key for spec in result], ["user:first", "user:second"])
        serial=serialise_custom_snippets(result)
        self.assertEqual([item["id"] for item in serial], ["user:first", "user:second"])

    def test_custom_snippet_limit(self):
        raw=[{"id":f"user:{i}","language":"javascript","name":str(i),"category":"Custom","content":"x","description":""} for i in range(MAX_CUSTOM_SNIPPETS+5)]
        self.assertEqual(len(normalise_custom_snippets(raw)), MAX_CUSTOM_SNIPPETS)
    def test_json_is_not_a_language(self):
        self.assertEqual(builtins_for_language("json"), ())

if __name__ == "__main__": unittest.main()
