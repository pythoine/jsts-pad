# JSTS Pad
# Copyright (C) 2026 Bruno Machado
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dependency-free lexical scanning helpers for ECMAScript-family highlighting.

This scanner is intentionally small: it protects string/comment/template ranges so
Qt token colouring only runs on confirmed code regions. It is not a parser and
does not execute or validate source code.
"""

from __future__ import annotations

from dataclasses import dataclass

STATE_NORMAL = 0
STATE_BLOCK_COMMENT = 1
STATE_TEMPLATE = 2

KIND_CODE = "code"
KIND_STRING = "string"
KIND_COMMENT = "comment"
KIND_TEMPLATE = "template"


@dataclass(frozen=True, slots=True)
class LexicalSpan:
    start: int
    end: int
    kind: str


def _is_escaped(text: str, index: int) -> bool:
    backslashes = 0
    probe = index - 1
    while probe >= 0 and text[probe] == "\\":
        backslashes += 1
        probe -= 1
    return backslashes % 2 == 1


def _find_unescaped(text: str, character: str, start: int) -> int:
    index = text.find(character, start)
    while index >= 0:
        if not _is_escaped(text, index):
            return index
        index = text.find(character, index + 1)
    return -1


def _scan_quoted(text: str, start: int, quote: str) -> int:
    """Return the exclusive end of a same-line single/double-quoted string."""
    index = start + 1
    while index < len(text):
        char = text[index]
        if char == "\\":
            index += 2
            continue
        if char == quote:
            return index + 1
        index += 1
    return len(text)


def scan_ecmascript_line(
    text: str,
    previous_state: int = STATE_NORMAL,
) -> tuple[tuple[LexicalSpan, ...], int]:
    """Classify one text block into code/protected ranges and return next state."""
    spans: list[LexicalSpan] = []
    length = len(text)
    cursor = 0

    if previous_state == STATE_BLOCK_COMMENT:
        end = text.find("*/")
        if end < 0:
            return ((LexicalSpan(0, length, KIND_COMMENT),) if length else ()), STATE_BLOCK_COMMENT
        spans.append(LexicalSpan(0, end + 2, KIND_COMMENT))
        cursor = end + 2
    elif previous_state == STATE_TEMPLATE:
        end = _find_unescaped(text, "`", 0)
        if end < 0:
            return ((LexicalSpan(0, length, KIND_TEMPLATE),) if length else ()), STATE_TEMPLATE
        spans.append(LexicalSpan(0, end + 1, KIND_TEMPLATE))
        cursor = end + 1

    code_start = cursor
    while cursor < length:
        char = text[cursor]

        if char in {"'", '"'}:
            if code_start < cursor:
                spans.append(LexicalSpan(code_start, cursor, KIND_CODE))
            end = _scan_quoted(text, cursor, char)
            spans.append(LexicalSpan(cursor, end, KIND_STRING))
            cursor = end
            code_start = cursor
            continue

        if char == "`":
            if code_start < cursor:
                spans.append(LexicalSpan(code_start, cursor, KIND_CODE))
            end = _find_unescaped(text, "`", cursor + 1)
            if end < 0:
                spans.append(LexicalSpan(cursor, length, KIND_TEMPLATE))
                return tuple(spans), STATE_TEMPLATE
            spans.append(LexicalSpan(cursor, end + 1, KIND_TEMPLATE))
            cursor = end + 1
            code_start = cursor
            continue

        if char == "/" and cursor + 1 < length:
            following = text[cursor + 1]
            if following == "/":
                if code_start < cursor:
                    spans.append(LexicalSpan(code_start, cursor, KIND_CODE))
                spans.append(LexicalSpan(cursor, length, KIND_COMMENT))
                return tuple(spans), STATE_NORMAL
            if following == "*":
                if code_start < cursor:
                    spans.append(LexicalSpan(code_start, cursor, KIND_CODE))
                end = text.find("*/", cursor + 2)
                if end < 0:
                    spans.append(LexicalSpan(cursor, length, KIND_COMMENT))
                    return tuple(spans), STATE_BLOCK_COMMENT
                spans.append(LexicalSpan(cursor, end + 2, KIND_COMMENT))
                cursor = end + 2
                code_start = cursor
                continue

        cursor += 1

    if code_start < length:
        spans.append(LexicalSpan(code_start, length, KIND_CODE))

    return tuple(spans), STATE_NORMAL
