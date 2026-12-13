# JSTS Pad
# Copyright (C) 2026 Bruno Machado
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dependency-free text growth limits shared by JSTS Pad editing surfaces."""

from __future__ import annotations

MAX_DOCUMENT_CHARACTERS = 25 * 1024 * 1024
MAX_PASTE_CHARACTERS = 5_000_000


def resulting_document_length(
    current_length: int,
    replaced_length: int,
    inserted_length: int,
) -> int:
    """Return the non-negative document length after one bounded text edit."""
    current = max(0, int(current_length))
    replaced = min(current, max(0, int(replaced_length)))
    inserted = max(0, int(inserted_length))
    return current - replaced + inserted


def edit_fits_document_limit(
    current_length: int,
    replaced_length: int,
    inserted_length: int,
    limit: int = MAX_DOCUMENT_CHARACTERS,
) -> bool:
    """Return whether an edit remains within the configured document ceiling."""
    return resulting_document_length(
        current_length,
        replaced_length,
        inserted_length,
    ) <= max(0, int(limit))
