"""Automated tests must never access a physical camera."""
import os
import pytest
from pathlib import Path
import sys

# The original suite asserts the Simplified Chinese interface. Keep that
# default for tests; English UI coverage lives in dev/desktop/test_i18n.py.
os.environ.setdefault('A7C2_LANG', 'zh')

sys.path.insert(0,str(Path(__file__).resolve().parent/'src/shutter_sound'))


@pytest.fixture(autouse=True)
def no_physical_usb(monkeypatch):
    import usb.core
    def forbidden(*args,**kwargs):
        raise AssertionError('Physical USB enumeration is forbidden in offline tests; supply a fake camera')
    monkeypatch.setattr(usb.core,'find',forbidden)
