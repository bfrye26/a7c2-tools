# English interface fork

This repository is a fork of [QAQLeonard/a7c2-tools](https://github.com/QAQLeonard/a7c2-tools).
It adds an English interface to the desktop app. The camera communication,
firmware generation, USB and recovery code is the upstream project's work and is
not changed by the translation.

- Upstream version: **3.11** (commit `af4228d`)
- License: **PolyForm Noncommercial License 1.0.0** — see [LICENSE](LICENSE)
- This fork is unofficial and is not affiliated with Sony or the upstream author.
- All upstream restrictions still apply: **no commercial use, no paid flashing,
  no paid installation, no resale or paid bundles**.

## Switching language

Use **Language** at the bottom of the left sidebar. The choice is saved to
`desktop.json` and takes effect after restarting the app. Choosing
**简体中文** restores the original interface.

For testing, `A7C2_LANG=en` or `A7C2_LANG=zh` overrides the saved setting for
one launch.

## What is translated

- Desktop UI labels, hints, dialogs, errors and log messages in
  `src/desktopapp/`.
- The startup risk notice uses the project's existing English
  `docs/en/notices.md`; the Chinese notice remains the original.
- Legacy command-line tools outside the desktop app (`FL23.cmd`, `lut.py`,
  `recovery.py`, and the internal `src/fl23` / `src/looks` messages) are still
  Chinese. Their messages can appear in the run log.

## Maintaining translations

- Chinese source strings are the keys. English values live in
  `src/desktopapp/i18n_en.json`.
- Wrap new UI text as `tr('中文')`. For dynamic messages use
  `tr('中文 {value}').format(value=...)` so the catalog key stays stable.
- `dev/desktop/test_i18n.py` fails when a wrapped string has no translation,
  when `%` / `{}` placeholders differ, or when an English value still contains
  Chinese. Run:

  ```bash
  python -m pytest dev/desktop/test_i18n.py -q
  ```

## Updating from upstream

```bash
git fetch origin
git merge origin/main
```

Rebase or merge conflicts will mostly be in `src/desktopapp/window.py` and the
other UI modules. Re-run the translation test and the offline desktop tests
afterward.

## Disclaimer

The upstream risk warnings apply unchanged: modifying the camera can brick it,
recovery is not guaranteed, and only a camera you lawfully own should be
modified. This fork adds no warranty and no new camera features.
