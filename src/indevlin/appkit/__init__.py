"""The parts of a desktop application around its own work: the window, its look, help, and the debug log.

``debuglog`` and ``helpdocs`` need nothing beyond Python; ``gui`` needs PySide6.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class App:
    """Who the application is, for the window, its settings and its environment variables."""

    name: str  # Example
    version: str = ''
    title: str = ''  # the window's title when it isn't the name
    org: str = 'Indevlin'
    env: str = ''  # prefix of $<ENV>_THEME and $<ENV>_DEBUG; the name in capitals when empty
    app_id: str = ''  # the desktop entry's name, com.example.app
    about: str = ''  # a line or two under the name in About
    disclaimer: str = ''
    license: str = 'MIT License.'

    @property
    def heading(self) -> str:
        return self.title or self.name

    @property
    def prefix(self) -> str:
        return self.env or self.name.upper()


__all__ = ['App']
