"""Interface language and English translations.

The Simplified Chinese strings in the source are the translation keys.  The
English catalog is a plain JSON object so new keys fall back to the original
text instead of breaking the interface.  ``A7C2_LANG`` overrides the saved
setting and accepts ``en`` or ``zh``.
"""
import json
import os
from functools import lru_cache
from pathlib import Path

LANGUAGES = ('en', 'zh')
DEFAULT_LANGUAGE = 'en'
SETTING = 'language'
_language = None


def _saved_language():
    try:
        from .paths import load_settings
        value = load_settings().get(SETTING)
    except (OSError, ValueError, TypeError):
        return None
    return value if value in LANGUAGES else None


def language():
    global _language
    if _language is None:
        value = os.environ.get('A7C2_LANG', '').strip().lower()
        _language = value if value in LANGUAGES else (_saved_language() or DEFAULT_LANGUAGE)
    return _language


def reset_language():
    """Forget the cached choice; used by tests and after a setting change."""
    global _language
    _language = None


def set_language(value, persist=False, apply=True):
    global _language
    if value not in LANGUAGES:
        raise ValueError('Unsupported language: ' + repr(value))
    if apply:
        _language = value
    if persist:
        from .paths import data_root, load_settings, write_json
        settings = load_settings()
        settings[SETTING] = value
        write_json(data_root() / 'desktop.json', settings)


@lru_cache(maxsize=1)
def catalog():
    path = Path(__file__).with_name('i18n_en.json')
    try:
        value = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


_STATE_EN = {'开启': 'On', '关闭': 'Off'}


def tr_state(text):
    """Translate an on/off switch label; ``关闭`` also means Close in dialogs."""
    if language() == 'zh':
        return text
    return _STATE_EN.get(text, tr(text))


def tr(text):
    if not isinstance(text, str) or language() == 'zh':
        return text
    return catalog().get(text, text)
