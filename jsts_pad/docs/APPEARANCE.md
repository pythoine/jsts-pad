# Application appearance

JSTS Pad owns its application chrome appearance and resources. The same package-owned appearance engine is used by Portable/source, frozen builds and AppImage; packaging does not provide a separate JSTS stylesheet or theme-selection wrapper.

Supported application appearance modes are **System**, **Dark** and **Light**. System clears the application stylesheet and restores the original Qt style/palette for the current host. Dark and Light use the approved QSS resources bundled under `jsts_pad/assets/styles/`.

These choices affect **application chrome only**. The independent **View → Dark Editor** setting controls the editor canvas and syntax palette, including embedded snippet/template editors. Changing application appearance does not change Dark Editor, and changing Dark Editor does not change application chrome.

For a one-launch override without changing the saved preference:

```text
--appearance=system|dark|light
```

The historical `--appimage-theme=system|dark|light` option remains accepted as a compatibility alias, but JSTS Pad does not require an AppImage wrapper or `JSTS_PAD_APPIMAGE_THEME` environment variable.

The source tree contains no bundled packaging machinery. Native visual parity for externally produced artifacts on Fedora, Linux Mint, Windows and Flatpak remains a separate platform acceptance activity where those targets are supported.
