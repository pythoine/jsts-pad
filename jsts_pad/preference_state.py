# JSTS Pad
# Copyright (C) 2026 Bruno Machado
# SPDX-License-Identifier: GPL-3.0-or-later
"""In-process authoritative preference state shared by all JSTS Pad windows."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping


class SharedPreferenceState:
    """Merge immediate preference changes without stale-window replacement.

    Each window keeps a baseline snapshot.  A commit compares the window's
    current payload with that baseline and applies only keys actually changed
    by that window to the authoritative state.  Unrelated values already
    committed by another window therefore survive.
    """

    def __init__(self, initial: Mapping[str, Any]) -> None:
        self._state: dict[str, Any] = deepcopy(dict(initial))

    def snapshot(self) -> dict[str, Any]:
        return deepcopy(self._state)

    def commit(
        self,
        current: Mapping[str, Any],
        baseline: Mapping[str, Any],
    ) -> tuple[dict[str, Any], frozenset[str]]:
        current_dict = dict(current)
        baseline_dict = dict(baseline)
        changed = frozenset(
            key
            for key, value in current_dict.items()
            if key not in baseline_dict or baseline_dict[key] != value
        )
        for key in changed:
            self._state[key] = deepcopy(current_dict[key])
        return self.snapshot(), changed


class PersistenceFailureGuard:
    """Suppress repeated persistence warnings until a later write succeeds."""

    def __init__(self) -> None:
        self._failed_paths: set[str] = set()

    @staticmethod
    def _key(path: object) -> str:
        return str(path)

    def record_failure(self, path: object) -> bool:
        key = self._key(path)
        if key in self._failed_paths:
            return False
        self._failed_paths.add(key)
        return True

    def record_success(self, path: object) -> None:
        self._failed_paths.discard(self._key(path))

    def is_failed(self, path: object) -> bool:
        return self._key(path) in self._failed_paths
