# JSTS Pad 0.3.0 — Library Sidebar Corrective audit

## Scope

Exact parent: user-supplied JSTS-Pad-0.2.9-readme2.zip (SHA-256 d0feafe88e84060d8eb56eecdaab987f3b6131ec81f326bb65db48cd5fc18bee). Sidebar behaviour follows Sheepy Pad 0.5.4 while retaining JSTS's existing Start-screen and shared-preference contracts.

The parent source manifest passed; its static release check reported a stale locked README hash after the user's manual edits. The public README is now locked to that supplied content plus only the authorised version and Library corrections.

## Validation boundary

The retained source gates and new sidebar regressions verify the source contract. Native desktop and Windows artifact acceptance remain separate platform checks.

## Automated results

- 179/179 tests passed using real PyQt6 widgets on the Linux offscreen Qt platform (169 retained tests and 10 new sidebar regressions).
- Dependency-free gate: 169 passed, 10 Qt-only tests skipped; static release checker passed.
- New tests cover F9 and Shift+F9 keyboard events, floating dialog focus, both menu modes, both sidebar sides, close-button persistence, startup via a file or default document, restart via a new preference store, invalid/legacy preference defaults, Start-screen suppression, explicit placement, and shared-window persistence.
- Only application logic in app.py and the release version in __init__.py change; other changed files are the authorised README, component version, QA and release documentation/manifest. The licence, artwork, theme styles, all other runtime modules and Linux/Windows launchers are unchanged.
