#!/usr/bin/env python3
from __future__ import annotations

import unittest

from jsts_pad.syntax_scan import (
    KIND_CODE,
    KIND_COMMENT,
    KIND_STRING,
    KIND_TEMPLATE,
    STATE_BLOCK_COMMENT,
    STATE_NORMAL,
    STATE_TEMPLATE,
    scan_ecmascript_line,
)


def kinds(text: str, previous: int = STATE_NORMAL) -> tuple[list[str | None], int]:
    spans, state = scan_ecmascript_line(text, previous)
    result: list[str | None] = [None] * len(text)
    for span in spans:
        for index in range(span.start, span.end):
            result[index] = span.kind
    return result, state


class SyntaxScanTests(unittest.TestCase):
    def assert_region(self, text: str, fragment: str, expected: str, previous: int = STATE_NORMAL) -> int:
        classified, state = kinds(text, previous)
        start = text.index(fragment)
        self.assertTrue(all(value == expected for value in classified[start:start + len(fragment)]), (text, fragment, classified))
        return state

    def test_double_quoted_url_does_not_start_line_comment(self):
        self.assertEqual(self.assert_region('const url = "https://example.com";', 'https://example.com', KIND_STRING), STATE_NORMAL)

    def test_single_quoted_url_does_not_start_line_comment(self):
        self.assert_region("const url = 'https://example.com';", 'https://example.com', KIND_STRING)

    def test_block_comment_markers_inside_string_are_string(self):
        self.assert_region('const marker = "/* text */";', '/* text */', KIND_STRING)

    def test_line_comment_markers_inside_string_are_string(self):
        self.assert_region("const marker = '// text';", '// text', KIND_STRING)

    def test_real_line_comment_is_comment(self):
        text = 'const value = 1; // comment'
        self.assert_region(text, '// comment', KIND_COMMENT)
        classified, state = kinds(text)
        self.assertEqual(state, STATE_NORMAL)
        self.assertEqual(classified[text.index('const')], KIND_CODE)

    def test_real_inline_block_comment_is_comment_and_code_resumes(self):
        text = 'const a = 1; /* comment */ const b = 2;'
        self.assert_region(text, '/* comment */', KIND_COMMENT)
        classified, state = kinds(text)
        self.assertEqual(state, STATE_NORMAL)
        self.assertEqual(classified[text.rindex('const')], KIND_CODE)

    def test_multiline_block_comment_state_carries_and_closes(self):
        first, state = kinds('const a = 1; /* first')
        self.assertEqual(state, STATE_BLOCK_COMMENT)
        self.assertEqual(first[-1], KIND_COMMENT)
        second, state = kinds('second */ const b = 2;', state)
        self.assertEqual(state, STATE_NORMAL)
        self.assertTrue(all(value == KIND_COMMENT for value in second[:len('second */')]))
        self.assertEqual(second[len('second */ ')], KIND_CODE)

    def test_escaped_double_quote_does_not_end_string(self):
        text = r'const value = "He said \"hello\" // still text";'
        self.assert_region(text, '// still text', KIND_STRING)

    def test_escaped_single_quote_does_not_end_string(self):
        text = r"const value = 'It\'s // still text';"
        self.assert_region(text, '// still text', KIND_STRING)

    def test_template_line_comment_marker_is_template(self):
        self.assert_region('const text = `hello // world`;', '// world', KIND_TEMPLATE)

    def test_template_block_comment_marker_is_template(self):
        self.assert_region('const text = `/* not comment */`;', '/* not comment */', KIND_TEMPLATE)

    def test_escaped_backtick_does_not_end_template(self):
        text = r'const text = `hello \` // still template`;'
        self.assert_region(text, '// still template', KIND_TEMPLATE)

    def test_multiline_template_state_carries_and_closes(self):
        first, state = kinds('const text = `first')
        self.assertEqual(state, STATE_TEMPLATE)
        self.assertEqual(first[-1], KIND_TEMPLATE)
        second, state = kinds('second // literal` const after = 1;', state)
        self.assertEqual(state, STATE_NORMAL)
        close = second.index(KIND_CODE)
        self.assertTrue(all(value == KIND_TEMPLATE for value in second[:close]))
        self.assertEqual(second[close], KIND_CODE)

    def test_template_interpolation_is_conservatively_kept_in_template(self):
        self.assert_region('const message = `Hello ${name}`;', '${name}', KIND_TEMPLATE)

    def test_jsx_attribute_url_remains_string(self):
        self.assert_region('<a href="https://example.com">Link</a>', 'https://example.com', KIND_STRING)

    def test_tsx_attribute_comment_markers_remain_string(self):
        self.assert_region('<Component value="/* text */" />', '/* text */', KIND_STRING)

    def test_regex_literal_is_left_as_code_for_existing_token_rules(self):
        text = r'const pattern = /https?:\/\/example\.com/;'
        self.assert_region(text, r'/https?:\/\/example\.com/', KIND_CODE)

    def test_comment_looking_text_after_closed_string_is_real_comment(self):
        text = 'const x = "done"; // real comment'
        self.assert_region(text, '"done"', KIND_STRING)
        self.assert_region(text, '// real comment', KIND_COMMENT)


if __name__ == '__main__':
    unittest.main()
