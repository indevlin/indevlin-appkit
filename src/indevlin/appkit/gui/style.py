"""The window's look: a palette for light and one for dark, one stylesheet, glyph icons.

An application gives its palettes to ``use`` when its window package is imported, and ``start`` picks
light or dark before the window is built. Every colour is a module attribute (``style.INK``), so read it
through the module, or import it after ``start``.
"""

from __future__ import annotations

import os
import tempfile
from functools import cache
from pathlib import Path
from collections.abc import Callable

from PySide6.QtCore import QByteArray, QSize, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from .. import App

ICONS = Path(__file__).resolve().parent / 'icons'

#: Every colour the stylesheet uses. A palette may add names of its own.
KEYS = (
    'INK',
    'MUTED',
    'ACCENT',
    'ACCENT_SOFT',
    'ACCENT_HOVER',
    'ON_ACCENT',
    'PAGE',
    'SIDEBAR',
    'SURFACE',
    'FIELD',
    'CARD',
    'LINE',
    'HOVER',
    'NAV_HOVER',
    'BAR',
    'BAR_HOVER',
    'HEADER',
    'HEADER_INK',
    'SELECT',
    'SELECT_INK',
    'DANGER',
    'GOOD',
    'WARN_BG',
    'NOTICE_LINE',
    'DRAFT_BG',
    'DRAFT_INK',
    'DISABLED',
    'PLACEHOLDER',
    'SCROLL',
    'SCROLL_HOVER',
    'TIP_INK',
    'FRAME',
    'WELL',
)
LIGHT = dict(
    INK='#1f2a24',
    MUTED='#5f6b64',
    ACCENT='#2f6f4f',
    ACCENT_SOFT='#e3efe8',
    ACCENT_HOVER='#285f44',
    ON_ACCENT='#ffffff',
    PAGE='#f4f5f3',
    SIDEBAR='#e9ece8',
    SURFACE='#ffffff',
    FIELD='#ffffff',
    CARD='#ffffff',
    LINE='#d8ddd8',
    HOVER='#f0f3f0',
    NAV_HOVER='#dfe4de',
    BAR='#f4f5f3',
    BAR_HOVER='#e3efe8',
    HEADER='#f4f5f3',
    HEADER_INK='#1f2a24',
    SELECT='#e3efe8',
    SELECT_INK='#1f2a24',
    DANGER='#a32626',
    GOOD='#1e6b3a',
    WARN_BG='#fff6e0',
    NOTICE_LINE='#ecd9a6',
    DRAFT_BG='#f0e7d0',
    DRAFT_INK='#7a5b12',
    DISABLED='#a0a8a3',
    PLACEHOLDER='#8a948e',
    SCROLL='#c4cbc5',
    SCROLL_HOVER='#a9b2ab',
    TIP_INK='#ffffff',
    FRAME='#9aa39d',
    WELL='#fafbfa',
)
DARK = dict(
    INK='#e9eeec',
    MUTED='#a9b8b4',
    ACCENT='#f5a43a',
    ACCENT_SOFT='#54431f',
    ACCENT_HOVER='#ffb65a',
    ON_ACCENT='#17201f',
    PAGE='#1d2423',
    SIDEBAR='#161c1b',
    SURFACE='#232c2b',
    FIELD='#232c2b',
    CARD='#232c2b',
    LINE='#3a4947',
    HOVER='#283331',
    NAV_HOVER='#2f3b39',
    BAR='#1d2423',
    BAR_HOVER='#54431f',
    HEADER='#1d2423',
    HEADER_INK='#e9eeec',
    SELECT='#54431f',
    SELECT_INK='#e9eeec',
    DANGER='#ff8f80',
    GOOD='#8fd6a2',
    WARN_BG='#3a3020',
    NOTICE_LINE='#6b5a2e',
    DRAFT_BG='#4a3d1c',
    DRAFT_INK='#f5c97a',
    DISABLED='#6b7a76',
    PLACEHOLDER='#7d8d89',
    SCROLL='#4b5c59',
    SCROLL_HOVER='#62756f',
    TIP_INK='#1d2423',
    FRAME='#5d6d69',
    WELL='#1a2120',
)


class Look:
    """What ``use`` was given."""

    def __init__(self) -> None:
        self.default = 'light'
        self.extra: Callable[[], str] = lambda: ''
        self.glyphs: Callable[[str], str] | None = None
        self.icon_size = 20


LOOK = Look()
THEMES = {'light': LIGHT, 'dark': DARK}
SCHEME = 'light'
globals().update(LIGHT)


def use(
    light: dict | None = None,
    dark: dict | None = None,
    default: str = 'light',
    extra: Callable[[], str] | str = '',
    glyphs: Callable[[str], str] | None = None,
    icon_size: int = 20,
) -> None:
    """The application's palettes, which start with light or dark, more stylesheet, and where its icons come from.

    A palette names every key in KEYS; a missing one comes from the built-in palette. ``glyphs(name)`` gives an
    icon's SVG text, or '' to look in the icons here. Applies ``default`` at once.
    """
    THEMES.clear()
    THEMES.update(light={**LIGHT, **(light or {})}, dark={**DARK, **(dark or {})})
    LOOK.default = default if default in THEMES else 'light'
    LOOK.extra = extra if callable(extra) else (lambda: extra)
    LOOK.glyphs = glyphs
    LOOK.icon_size = icon_size
    apply(LOOK.default)


def _drawn(name: str, colour: str) -> str:
    """An icon as a file in ``colour``, for the stylesheet's url()."""
    folder = Path(tempfile.gettempdir()) / f'indevlin-appkit-{os.getuid() if hasattr(os, "getuid") else "user"}'
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f'{name}-{colour.lstrip("#")}.svg'
    if not path.is_file():
        path.write_text((ICONS / f'{name}.svg').read_text(encoding='utf-8').replace('currentColor', colour), encoding='utf-8')
    return path.as_posix()


def sheet() -> str:
    g = globals()
    c = {k: g[k] for k in KEYS}
    chevron, tick = _drawn('chevron', c['MUTED']), _drawn('tick', c['ON_ACCENT'])
    return f"""
* {{ font-size: 10.5pt; }}
QMainWindow, QDialog, QMessageBox, QWidget#page {{ background: {c['PAGE']}; color: {c['INK']}; }}
QWidget#sidebar {{ background: {c['SIDEBAR']}; border-right: 1px solid {c['LINE']}; }}
QWidget#side {{ background: {c['SIDEBAR']}; }}
QLabel {{ color: {c['INK']}; }}
QLabel[role="title"] {{ font-size: 17pt; font-weight: 600; }}
QLabel[role="subtitle"] {{ color: {c['MUTED']}; font-size: 10.5pt; }}
QLabel[role="section"] {{ font-weight: 600; font-size: 11.5pt; qproperty-indent: 0; padding-top: 8px; }}
QLabel[role="hint"] {{ color: {c['MUTED']}; font-size: 9.5pt; }}
QLabel[role="bad"] {{ color: {c['DANGER']}; }}
QLabel[role="business"] {{ font-weight: 600; font-size: 12pt; }}
QLabel[role="group"] {{ color: {c['MUTED']}; font-size: 8.5pt; font-weight: 600; padding: 12px 12px 3px 12px; }}
QLabel[role="badge"] {{ background: {c['ACCENT_SOFT']}; color: {c['ACCENT']}; border-radius: 8px; padding: 1px 8px; font-size: 9pt; }}
QLabel[role="draft"] {{ background: {c['DRAFT_BG']}; color: {c['DRAFT_INK']}; border-radius: 8px; padding: 1px 8px; font-size: 9pt; }}
QFrame[role="card"] {{ background: {c['CARD']}; border: 1px solid {c['LINE']}; border-radius: 10px; }}
QFrame[role="tile"] {{ background: {c['SURFACE']}; border: 1px solid {c['LINE']}; border-radius: 8px; }}
QFrame[role="notice"] {{ background: {c['WARN_BG']}; border: 1px solid {c['NOTICE_LINE']}; border-radius: 8px; }}
QPushButton {{ background: {c['SURFACE']}; border: 1px solid {c['LINE']}; border-radius: 7px; padding: 6px 14px; color: {c['INK']}; }}
QPushButton:hover {{ border-color: {c['ACCENT']}; }}
QPushButton:disabled {{ color: {c['DISABLED']}; }}
QPushButton[role="primary"] {{ background: {c['ACCENT']}; color: {c['ON_ACCENT']}; border-color: {c['ACCENT']}; font-weight: 600; }}
QPushButton[role="primary"]:hover {{ background: {c['ACCENT_HOVER']}; }}
QPushButton[role="primary"]:disabled {{ background: {c['SURFACE']}; color: {c['DISABLED']}; border-color: {c['LINE']}; }}
QPushButton[role="danger"] {{ color: {c['DANGER']}; }}
QPushButton[role="nav"] {{ text-align: left; border: none; background: transparent; padding: 8px 12px; border-radius: 7px; }}
QPushButton[role="nav"]:hover {{ background: {c['NAV_HOVER']}; }}
QPushButton[role="nav"]:checked {{ background: {c['SURFACE']}; color: {c['ACCENT']}; font-weight: 600; }}
QPushButton[role="tab"] {{ border: none; background: transparent; color: {c['MUTED']}; padding: 5px 12px; border-radius: 6px; }}
QPushButton[role="tab"]:checked {{ background: {c['ACCENT_SOFT']}; color: {c['ACCENT']}; font-weight: 600; }}
QPushButton[role="link"]:disabled {{ color: {c['MUTED']}; }}
QPushButton[role="link"] {{ border: none; background: transparent; color: {c['ACCENT']}; padding: 2px; text-align: left; }}
QPushButton[role="tool"] {{ padding: 4px 6px; border-radius: 6px; }}
QLineEdit, QPlainTextEdit, QTextEdit, QTextBrowser, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QDateTimeEdit {{
    background: {c['FIELD']}; color: {c['INK']}; border: 1px solid {c['LINE']}; border-radius: 6px; padding: 5px 7px;
    selection-background-color: {c['SELECT']}; selection-color: {c['SELECT_INK']}; }}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QComboBox:focus {{ border-color: {c['ACCENT']}; }}
QComboBox::drop-down, QDateTimeEdit::drop-down {{ border: none; width: 24px; }}
QComboBox::down-arrow, QDateTimeEdit::down-arrow {{ image: url("{chevron}"); width: 12px; height: 12px; }}
QComboBox QAbstractItemView {{ background: {c['SURFACE']}; color: {c['INK']}; selection-background-color: {c['SELECT']};
    selection-color: {c['SELECT_INK']}; border: 1px solid {c['LINE']}; }}
QListWidget, QTreeWidget, QTableWidget {{ background: {c['FIELD']}; color: {c['INK']}; border: 1px solid {c['LINE']}; border-radius: 8px;
    padding: 4px; outline: none; gridline-color: {c['LINE']}; }}
QListWidget::item {{ padding: 8px 8px; border-radius: 6px; color: {c['INK']}; }}
QTreeWidget::item {{ padding: 5px 4px; border-radius: 6px; color: {c['INK']}; }}
QTableWidget {{ padding: 0; }}
QTableWidget::item {{ padding: 3px 8px; }}
QListWidget::item:selected, QTreeWidget::item:selected, QTableWidget::item:selected {{ background: {c['ACCENT_SOFT']}; color: {c['INK']}; }}
QListWidget::item:hover, QTreeWidget::item:hover {{ background: {c['HOVER']}; }}
QTreeWidget {{ show-decoration-selected: 0; }}
QTreeView::branch:selected, QTreeView::branch:hover {{ background: {c['FIELD']}; }}
QWidget#side QTreeWidget {{ border: none; }}
QTreeWidget[role="files"] {{ selection-background-color: transparent; }}
QTreeWidget[role="files"]::branch:selected, QTreeWidget[role="files"]::branch:hover {{ background: transparent; }}
QTreeWidget[role="files"]::item, QTreeWidget[role="files"]::item:selected, QTreeWidget[role="files"]::item:hover {{ background: transparent; }}
QTreeWidget#files::item, QTreeWidget#files::item:hover, QTreeWidget#files::item:selected {{ background: transparent; padding: 0; border: none; }}
QTreeWidget#files::branch, QTreeWidget#files::branch:hover, QTreeWidget#files::branch:selected {{ background: transparent; }}
QHeaderView {{ background: {c['HEADER']}; }}
QHeaderView::section {{ background: {c['HEADER']}; color: {c['HEADER_INK']}; border: none; border-bottom: 1px solid {c['LINE']};
    padding: 6px 8px; font-weight: 600; text-align: left; }}
QCheckBox {{ spacing: 8px; color: {c['INK']}; }}
QCheckBox::indicator {{ width: 15px; height: 15px; border: 1px solid {c['MUTED']}; border-radius: 3px; background: {c['FIELD']}; }}
QCheckBox::indicator:checked {{ background: {c['ACCENT']}; border-color: {c['ACCENT']}; image: url("{tick}"); }}
QAbstractSpinBox {{ qproperty-buttonSymbols: NoButtons; }}
QTabWidget::pane {{ border: none; }}
QTabBar {{ background: transparent; }}
QTabBar::tab {{ background: transparent; color: {c['MUTED']}; padding: 8px 14px; border-bottom: 2px solid transparent; }}
QTabBar::tab:hover {{ color: {c['INK']}; }}
QTabBar::tab:selected {{ color: {c['INK']}; border-bottom-color: {c['ACCENT']}; font-weight: 600; }}
QMenuBar {{ background: {c['BAR']}; color: {c['INK']}; border-bottom: 1px solid {c['LINE']}; padding: 2px 4px; }}
QMenuBar::item {{ padding: 5px 10px; border-radius: 5px; background: transparent; color: {c['INK']}; }}
QMenuBar::item:selected {{ background: {c['BAR_HOVER']}; }}
QMenu {{ background: {c['SURFACE']}; color: {c['INK']}; border: 1px solid {c['LINE']}; padding: 4px; }}
QMenu::item {{ padding: 6px 28px 6px 10px; border-radius: 5px; color: {c['INK']}; }}
QMenu::item:selected {{ background: {c['ACCENT_SOFT']}; }}
QMenu::item:disabled {{ color: {c['DISABLED']}; }}
QMenu::separator {{ height: 1px; background: {c['LINE']}; margin: 4px 6px; }}
QScrollArea {{ border: none; background: transparent; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QSplitter::handle {{ background: transparent; }}
QSplitter#panes::handle {{ background: {c['LINE']}; }}
QToolTip {{ background: {c['INK']}; color: {c['TIP_INK']}; border: none; padding: 4px 8px; }}
QStatusBar {{ color: {c['MUTED']}; }}
QSlider::groove:horizontal {{ background: {c['LINE']}; height: 4px; border-radius: 2px; }}
QSlider::handle:horizontal {{ background: {c['ACCENT']}; width: 14px; margin: -6px 0; border-radius: 7px; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle {{ background: {c['SCROLL']}; border-radius: 4px; min-height: 30px; min-width: 30px; }}
QScrollBar::handle:hover {{ background: {c['SCROLL_HOVER']}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
""" + LOOK.extra()


STYLESHEET = ''


@cache
def _icon(name: str, color: str, size: int) -> QIcon:
    data = LOOK.glyphs(name) if LOOK.glyphs else ''
    if not data:
        path = ICONS / f'{name}.svg'
        data = path.read_text(encoding='utf-8') if path.is_file() else ''
    return svg_icon(data, color, size)


def icon(name: str, color: str = '', size: int = 0) -> QIcon:
    """A glyph in ``color`` (INK when empty) at ``size`` pixels (the application's size when 0)."""
    return _icon(name, color or globals()['INK'], size or LOOK.icon_size)


def svg_icon(data: str, color: str = '', size: int = 0) -> QIcon:
    if not data:
        return QIcon()
    size = size or LOOK.icon_size
    renderer = QSvgRenderer(QByteArray(data.replace('currentColor', color or globals()['INK']).encode()))
    ic = QIcon()
    for scale in (1, 2):
        pm = QPixmap(QSize(size * scale, size * scale))
        pm.fill(Qt.transparent)
        painter = QPainter(pm)
        renderer.render(painter)
        painter.end()
        pm.setDevicePixelRatio(scale)
        ic.addPixmap(pm)
    return ic


def apply(scheme: str) -> None:
    """Make ``scheme`` (light or dark) the colours every module reads from here."""
    global SCHEME, STYLESHEET
    SCHEME = scheme if scheme in THEMES else LOOK.default
    globals().update(THEMES[SCHEME])
    STYLESHEET = sheet()
    _icon.cache_clear()


def chosen(app: App) -> str:
    """system, light or dark: $<ENV>_THEME, then the choice saved from the View menu."""
    from PySide6.QtCore import QSettings

    given = os.environ.get(f'{app.prefix}_THEME', '').strip().lower()
    if given in ('system', 'light', 'dark'):
        return given
    value = str(QSettings(app.org, app.name).value('theme', 'system')).lower()
    return value if value in ('system', 'light', 'dark') else 'system'


def remember(app: App, choice: str) -> None:
    from PySide6.QtCore import QSettings

    QSettings(app.org, app.name).setValue('theme', choice)


def resolve(choice: str, app=None) -> str:
    """``system`` becomes what the desktop uses, or the application's default when it says nothing."""
    if choice in THEMES:
        return choice
    try:
        from PySide6.QtWidgets import QApplication

        scheme = (app or QApplication.instance()).styleHints().colorScheme()
        return {Qt.ColorScheme.Dark: 'dark', Qt.ColorScheme.Light: 'light'}.get(scheme, LOOK.default)
    except Exception:
        return LOOK.default


def start(argv: list[str], app: App):
    """The application object, with this look. Call it before importing the window, which reads the colours as it loads."""
    from PySide6.QtWidgets import QApplication

    first = QApplication.instance() is None
    qapp = QApplication.instance() or QApplication(argv)
    if first:
        apply(resolve(chosen(app), qapp))
    elif not STYLESHEET:
        apply(SCHEME)
    qapp.setApplicationName(app.name)
    qapp.setApplicationDisplayName(app.heading)
    if app.app_id:
        qapp.setDesktopFileName(app.app_id)
    qapp.setStyle('Fusion')
    from .. import debuglog

    debuglog.watch_window(qapp)
    qapp.setPalette(palette())
    qapp.setStyleSheet(STYLESHEET)
    return qapp


def palette():
    """The palette that goes with the stylesheet."""
    from PySide6.QtGui import QColor, QPalette

    g = globals()
    p = QPalette()
    for role, key in (
        (QPalette.Window, 'PAGE'),
        (QPalette.WindowText, 'INK'),
        (QPalette.Base, 'FIELD'),
        (QPalette.AlternateBase, 'PAGE'),
        (QPalette.Text, 'INK'),
        (QPalette.Button, 'SURFACE'),
        (QPalette.ButtonText, 'INK'),
        (QPalette.Highlight, 'ACCENT'),
        (QPalette.HighlightedText, 'ON_ACCENT'),
        (QPalette.ToolTipBase, 'INK'),
        (QPalette.ToolTipText, 'TIP_INK'),
        (QPalette.PlaceholderText, 'PLACEHOLDER'),
        (QPalette.Link, 'ACCENT'),
    ):
        p.setColor(role, QColor(g[key]))
    return p


apply('light')
