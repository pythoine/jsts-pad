# JSTS Pad
# Copyright (C) 2026 Bruno Machado
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dependency-free application appearance preference helpers."""

from __future__ import annotations

from collections.abc import Mapping

VALID_APPEARANCE_THEMES = ("system", "dark", "light")


def migrate_appearance_theme(loaded: Mapping[str, object], *, running_as_appimage: bool) -> str:
    """Resolve the canonical appearance preference from current/legacy keys.

    The old ``appimage_theme=dark`` value was written as an inert default by
    source/Portable sessions, so it is only treated as meaningful when the
    migration itself is occurring in AppImage mode.  ``light`` was never the
    old default and therefore represents an explicit choice.
    """
    current = str(loaded.get("appearance_theme", "")).strip().lower()
    if current in VALID_APPEARANCE_THEMES:
        return current

    legacy = str(loaded.get("appimage_theme", "")).strip().lower()
    if legacy == "light":
        return "light"
    if legacy == "dark" and running_as_appimage:
        return "dark"

    legacy_boolean = loaded.get("appimage_dark_mode")
    if running_as_appimage and isinstance(legacy_boolean, bool):
        return "dark" if legacy_boolean else "light"
    return "system"
