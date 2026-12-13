# JSTS Pad 0.2.9 — Source Root Layout audit

## Scope

0.2.9 is a single-purpose corrective built directly from canonical 0.2.8. It fixes the erroneous second root-level `windows/` folder introduced in 0.2.8. No unrelated application or source-distribution change is authorised.

## Corrective result

- The source root contains exactly `README.md`, `LICENSE`, `main.py`, `suite-pythoine-component.json` and the single directory `jsts_pad/`.
- The Windows Portable launcher now lives at `jsts_pad/windows/run-jsts-pad.cmd`.
- The launcher resolves canonical root `main.py` two levels above its own directory and retains the 0.2.8 `py -3` then `python` behavior, quoted path handling, and no installer/build/system-modification behavior.
- The repository migration, root LICENSE, packaging removal and authorised root README corrections from 0.2.8 are otherwise preserved unchanged.
- QA and `SOURCE_MANIFEST.sha256` enforce the one-root-folder layout.

## Public README lock

The corrected 0.2.8 README remains the locked content baseline. 0.2.9 changes only permitted version occurrences plus the explicitly required Windows Portable launcher path from `windows\run-jsts-pad.cmd` to `jsts_pad\windows\run-jsts-pad.cmd`.

## Validation boundary

Source/automated validation proves the corrected tree shape, runner contract, hashes and application regressions. It does not certify a native Windows artifact.
