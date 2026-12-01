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

## Terminology

Use these terms consistently when reviewing or extending the English copy:

| Chinese | English |
| --- | --- |
| 外观 / 滤镜 | look |
| 槽位 | slot |
| 首次授信 | First Trust |
| 刷前配置 | pre-flash settings |
| 卡刷 | card update / update from the SD card |
| 断电重开 | power-cycle |
| 更新器版本资料 | updater version metadata |
| 机身公钥 | camera body public key |
| 机内 API | in-camera API |
| 一键恢复 | Recovery |
| 竖屏显示 | Vertical Display |
| 快门音效 | shutter sound |
| 索尼云创 | Sony Imaging Cloud |

## Testing the English UI

Install the Windows release from the [Releases](https://github.com/bfrye26/a7c2-tools/releases)
page, or run from source with Python 3.11:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r desktop-requirements.txt
.venv\Scripts\python desktop.py
```

Useful checks before a translation release:

1. The startup risk notice is English, and the full-text link opens
   `docs/en/notices.md`.
2. The sidebar **Language** selector saves the choice; restarting in
   **简体中文** restores the original interface and switching back works.
3. Walk all eight sidebar pages at the default size and at the minimum
   960×730 window. Driver and looks buttons wrap; sound cards stack; no text is
   clipped.
4. Open the Zadig, LUT-format, shutter-sound, compiler, plug-in and icon-editor
   dialogs.
5. Start each write scope and check the confirmation's title, target, firmware
   label, charge warning and connection wording before cancelling.
6. Check the driver-failure hint and an unknown-write error. Wording must tell
   the user to stop and export diagnostics, not to retry blindly.
7. Run `python -m pytest dev/desktop/test_i18n.py -q`.

No camera is needed for the copy review. Camera writes remain at the user's
risk under the upstream warnings; do not test them on equipment you cannot
afford to lose.

## Windows installer

A per-user Windows installer is published on the fork's
[Releases](https://github.com/bfrye26/a7c2-tools/releases) page. It installs to
`%LOCALAPPDATA%\Programs\A7C2Tools-English`, creates Start Menu entries and an
optional desktop shortcut, and does not require administrator rights to install.
Camera driver installation inside the app can still request administrator rights.

The installer is not code-signed, so Windows SmartScreen may warn. Uninstalling
removes the program but keeps the app's user settings under
`%LOCALAPPDATA%\A7C2Tools`.

## Open Gate research

The A7C II Open Gate field-test kit is a **temporary RAM patch**, not a
permanent firmware feature. A separate offline research note on persistence,
licensing and the safety gates is in
[`research/open-gate-persistence.md`](research/open-gate-persistence.md).
No loader or permanent firmware patch is implemented or installed.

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
