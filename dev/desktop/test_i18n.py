"""English UI catalog checks; no camera or packaged assets are required."""
import ast
import json
import re
from pathlib import Path

import pytest

from desktopapp import i18n

ROOT = Path(__file__).resolve().parents[2] / 'src/desktopapp'
CJK = re.compile(r'[\u4e00-\u9fff]')
PLACEHOLDER = re.compile(r'%(?:[-+ 0#]*[0-9]*(?:\.[0-9]+)?[sdf])|\{[a-zA-Z_][a-zA-Z0-9_]*\}')


def tr_keys():
    keys = set()
    for path in ROOT.rglob('*.py'):
        if 'vendor' in path.parts or path.name == 'i18n.py':
            continue
        tree = ast.parse(path.read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == 'tr' and node.args
                    and isinstance(node.args[0], ast.Constant)
                    and isinstance(node.args[0].value, str)):
                keys.add(node.args[0].value)
    return keys


def test_catalog_covers_every_wrapped_string():
    missing = sorted(key for key in tr_keys() if key not in i18n.catalog())
    assert not missing, 'Untranslated UI strings:\n' + '\n'.join(repr(key) for key in missing[:20])


def test_english_values_keep_placeholders():
    broken = []
    for source, target in i18n.catalog().items():
        if sorted(PLACEHOLDER.findall(source)) != sorted(PLACEHOLDER.findall(target)):
            broken.append((source, target))
    assert not broken, broken[:5]


def test_english_catalog_is_english():
    leftovers = [value for value in i18n.catalog().values() if CJK.search(value)]
    assert not leftovers, leftovers[:5]


def test_language_switch_and_fallback(monkeypatch):
    i18n.reset_language()
    monkeypatch.setenv('A7C2_LANG', 'en')
    assert i18n.tr('安装向导') == 'Installation guide'
    assert i18n.tr('not a translated string') == 'not a translated string'
    assert i18n.tr_state('关闭') == 'Off'
    i18n.set_language('zh')
    assert i18n.tr('安装向导') == '安装向导'
    assert i18n.tr_state('关闭') == '关闭'
    i18n.reset_language()


def test_window_starts_in_english(monkeypatch, tmp_path):
    pytest.importorskip('PySide6')
    monkeypatch.setenv('A7C2_DESKTOP_DATA', str(tmp_path))
    monkeypatch.setenv('A7C2_LANG', 'en')
    i18n.reset_language()
    from PySide6 import QtWidgets as W
    from desktopapp.window import Window
    app = W.QApplication.instance() or W.QApplication([])
    window = Window()
    try:
        assert window.nav.item(0).text() == 'Installation guide'
        assert window.status.text().startswith('Ready.')
        assert window.findChild(W.QComboBox, 'language').currentData() == 'en'
    finally:
        window.timer.stop()
        window.close()
        app.processEvents()
        i18n.reset_language()
