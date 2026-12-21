"""A window of panels: a welcome page until something is open, then a sidebar of grouped panels beside the one shown.

What is open is the host. A panel has ``id``, ``title``, ``glyph``, ``summary`` and ``factory(host, window)``; the widget it
makes may have ``refresh()``, ``leave() -> bool`` (False keeps it on show) and ``do(action)``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from collections.abc import Callable

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import QButtonGroup, QHBoxLayout, QMenu, QPushButton, QStackedWidget, QVBoxLayout, QWidget

from . import style
from .style import icon
from .widgets import label, scroll
from .window import Window


@dataclass
class Panel:
    id: str
    title: str
    factory: Callable[..., QWidget]
    glyph: str = ''
    summary: str = ''
    group: str = ''
    extra: dict = field(default_factory=dict)


class Shell(Window):
    SIDEBAR_WIDTH = 224

    def __init__(self):
        super().__init__()
        self.resize(1260, 840)
        self.setMinimumSize(980, 640)
        self.host = None
        self.panels: dict[str, object] = {}
        self.made: dict[str, QWidget] = {}
        self.buttons: dict[str, QPushButton] = {}
        self.pages: QStackedWidget | None = None
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.start_page = self.welcome()
        self.stack.addWidget(self.start_page)
        self.build_menus()

    # ── for the application to supply ────────────────────────────────────────────────────

    def welcome(self) -> QWidget:
        """Shown when nothing is open."""
        return QWidget()

    def groups(self, host) -> list[tuple[str, list]]:
        """(heading, panels). An empty heading shows none."""
        return []

    def file_menu(self) -> list:
        """(text, shortcut, function), or None for a line. Quit comes after."""
        return []

    def host_menus(self) -> list[tuple[str, list]]:
        """Menus shown while something is open: (title, entries)."""
        return []

    def more_menus(self) -> list[tuple[str, list]]:
        return []

    def view_entries(self) -> list:
        return []

    def help_entries(self) -> list:
        return []

    def title(self, host) -> str:
        return str(host)

    def switch_menu(self, menu: QMenu) -> None:
        """Fills the menu under the name at the top of the sidebar."""

    def sidebar_foot(self, host) -> list[QWidget]:
        """Under the panels, at the bottom of the sidebar."""
        return []

    def closing(self) -> None:
        """The window is closing."""

    # ── menus ────────────────────────────────────────────────────────────────────────────

    def build_menus(self) -> None:
        self.menuBar().clear()
        self.menu('&File', [*self.file_menu(), None, ('Quit', QKeySequence.Quit, self.close)])
        if self.host is not None:
            for title, entries in self.host_menus():
                self.menu(title, entries)
        for title, entries in self.more_menus():
            self.menu(title, entries)
        self.view_menu(self.view_entries())
        self.help_menu(self.help_entries())

    # ── opening ──────────────────────────────────────────────────────────────────────────

    def open_host(self, host, panel: str = '') -> None:
        self.host = host
        self.setWindowTitle(f'{self.title(host)} — {self.APP.heading}')
        while self.stack.count() > 1:
            old = self.stack.widget(1)
            self.stack.removeWidget(old)
            old.deleteLater()
        self.panels, self.made, self.buttons = {}, {}, {}
        frame = QWidget()
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(self.sidebar(host))
        self.pages = QStackedWidget()
        self.pages.setObjectName('page')
        lay.addWidget(self.pages, 1)
        self.stack.addWidget(frame)
        self.stack.setCurrentWidget(frame)
        self.build_menus()
        if self.panels:
            self.go(panel if panel in self.panels else next(iter(self.panels)))

    def sidebar(self, host) -> QWidget:
        side = QWidget()
        side.setObjectName('sidebar')
        side.setFixedWidth(self.SIDEBAR_WIDTH)
        lay = QVBoxLayout(side)
        lay.setContentsMargins(12, 14, 12, 12)
        lay.setSpacing(1)
        name = QPushButton(f'{self.title(host)}')
        name.setProperty('role', 'nav')
        name.setStyleSheet('font-weight: 600; font-size: 12pt;')
        menu = QMenu(name)
        self.switch_menu(menu)
        if menu.actions():
            name.setMenu(menu)
        lay.addWidget(name)
        nav = QWidget()
        nl = QVBoxLayout(nav)
        nl.setContentsMargins(0, 0, 0, 0)
        nl.setSpacing(1)
        group = QButtonGroup(side)
        group.setExclusive(True)
        for heading, panels in self.groups(host):
            if not panels:
                continue
            if heading:
                nl.addWidget(label(heading, 'group'))
            for p in panels:
                self.panels[p.id] = p
                b = QPushButton(p.title)
                b.setProperty('role', 'nav')
                b.setCheckable(True)
                b.setIcon(icon(p.glyph, style.INK, 18))
                b.setIconSize(QSize(18, 18))
                b.setCursor(Qt.PointingHandCursor)
                b.setToolTip(p.summary)
                b.clicked.connect(lambda _=False, i=p.id: self.go(i))
                group.addButton(b)
                nl.addWidget(b)
                self.buttons[p.id] = b
        nl.addStretch(1)
        lay.addWidget(scroll(nav), 1)
        for n, w in enumerate(self.sidebar_foot(host)):
            if n:
                lay.addSpacing(5)
            lay.addWidget(w)
        return side

    # ── moving between panels ────────────────────────────────────────────────────────────

    def go(self, panel: str, action: str = '') -> None:
        if panel not in self.panels:
            return
        now = self.pages.currentWidget()
        if now is not None and now is not self.made.get(panel) and hasattr(now, 'leave') and not now.leave():
            for key, w in self.made.items():
                if w is now:
                    self.buttons[key].setChecked(True)
            return
        if panel not in self.made:
            try:
                widget = self.panels[panel].factory(self.host, self)
            except (OSError, ValueError, KeyError) as exc:
                widget = label(f'This cannot be shown: {exc}', 'subtitle', wrap=True)
                widget.setMargin(32)
            self.made[panel] = widget
            self.pages.addWidget(widget)
        elif hasattr(self.made[panel], 'refresh'):
            self.made[panel].refresh()
        self.pages.setCurrentWidget(self.made[panel])
        self.buttons[panel].setChecked(True)
        if action and hasattr(self.made[panel], 'do'):
            self.made[panel].do(action)

    def refresh(self, panel: str = '') -> None:
        """Drops panels, so that they are made again. The one on show is made again at once."""
        now = next((k for k, w in self.made.items() if w is self.pages.currentWidget()), '')
        for key in [panel] if panel else list(self.made):
            w = self.made.pop(key, None)
            if w is not None:
                self.pages.removeWidget(w)
                w.deleteLater()
        if now and now not in self.made:
            self.go(now)

    def reopen(self, panel: str = '') -> None:
        """Opens the host again, when its panels may have changed."""
        self.open_host(self.host, panel)

    def ready_to_leave(self) -> bool:
        w = self.pages.currentWidget() if self.host is not None and self.pages is not None else None
        return not hasattr(w, 'leave') or w.leave()

    def closeEvent(self, event) -> None:  # noqa: N802
        if not self.ready_to_leave():
            event.ignore()
            return
        self.closing()
        event.accept()


__all__ = ['Panel', 'Shell']
