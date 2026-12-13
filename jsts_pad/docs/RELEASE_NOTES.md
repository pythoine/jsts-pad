# JSTS Pad 0.2.9 — Source Root Layout Corrective

Built directly from canonical JSTS Pad 0.2.8.

## Changes

- Moves the Windows Portable launcher from the erroneous second root folder `windows/` to `jsts_pad/windows/run-jsts-pad.cmd`.
- Restores the one-folder-at-root source contract: the only source-root directory is `jsts_pad/`.
- Updates the Windows launcher root resolution so it still delegates to canonical root `main.py`, preferring `py -3` and falling back to `python`.
- Updates current QA, source-root checks and complete-tree source-manifest coverage for the corrected layout.
- Preserves every other 0.2.8 repository, LICENSE, README, packaging-removal, application, appearance, identity, dependency and runtime behavior unchanged.

No native Windows artifact acceptance is claimed by this source corrective.
