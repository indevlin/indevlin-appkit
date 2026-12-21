"""Building blocks the windows share."""

from __future__ import annotations

from pathlib import Path
from collections.abc import Callable

from PySide6.QtCore import QFile, QPoint, QRect, QSize, Qt, Signal
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import (
    QCompleter,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLayout,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from . import style
from .style import icon


def label(text: str = '', role: str = '', wrap: bool = False) -> QLabel:
    lab = QLabel(text)
    if role:
        lab.setProperty('role', role)
    lab.setWordWrap(wrap)
    if wrap:
        lab.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.LinksAccessibleByMouse)
        lab.setOpenExternalLinks(True)
    return lab


def button(text: str = '', glyph: str = '', role: str = '', tip: str = '', on_click: Callable | None = None) -> QPushButton:
    """``on_click`` is called with nothing."""
    b = QPushButton(text)
    if glyph:
        b.setIcon(icon(glyph, style.ON_ACCENT if role == 'primary' else (style.ACCENT if role == 'link' else style.INK), 18))
        b.setIconSize(QSize(18, 18))
    if role:
        b.setProperty('role', role)
    if tip:
        b.setToolTip(tip)
    if on_click:
        b.clicked.connect(lambda _=False: on_click())
    b.setCursor(Qt.PointingHandCursor)
    return b


def card() -> QFrame:
    f = QFrame()
    f.setProperty('role', 'card')
    return f


def hbox(*items, spacing: int = 8, stretch_end: bool = False) -> QHBoxLayout:
    """None is a stretch, a number a gap; a Field gets the room."""
    lay = QHBoxLayout()
    lay.setSpacing(spacing)
    lay.setContentsMargins(0, 0, 0, 0)
    for w in items:
        if w is None:
            lay.addStretch(1)
        elif isinstance(w, int):
            lay.addSpacing(w)
        elif isinstance(w, Field):
            lay.addWidget(w, 1, Qt.AlignTop)
        elif isinstance(w, QWidget):
            lay.addWidget(w)
        else:
            lay.addLayout(w)
    if stretch_end:
        lay.addStretch(1)
    return lay


def scroll(widget: QWidget) -> QScrollArea:
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setWidget(widget)
    area.setFrameShape(QFrame.NoFrame)
    return area


def confirm(parent, title: str, text: str, yes: str = 'Delete') -> bool:
    box = QMessageBox(parent)
    box.setWindowTitle(title)
    box.setText(text)
    ok = box.addButton(yes, QMessageBox.DestructiveRole if yes == 'Delete' else QMessageBox.AcceptRole)
    box.addButton('Cancel', QMessageBox.RejectRole)
    box.exec()
    return box.clickedButton() is ok


def warn(parent, title: str, text: str) -> None:
    QMessageBox.warning(parent, title, text)


def discard(path: Path) -> bool:
    """Puts a file or folder in the desktop's wastebasket; False where there is none."""
    done = QFile.moveToTrash(str(path))
    return done[0] if isinstance(done, tuple) else bool(done)


def empty(layout) -> None:
    """Takes everything out of a layout."""
    while layout.count():
        item = layout.takeAt(0)
        if item.widget():
            item.widget().deleteLater()
        elif item.layout():
            empty(item.layout())


def mono(w: QPlainTextEdit) -> QPlainTextEdit:
    """Fixed-width text, unwrapped, with two-space tabs."""
    font = QFontDatabase.systemFont(QFontDatabase.FixedFont)
    font.setPointSizeF(10.5)
    w.setFont(font)
    w.setLineWrapMode(QPlainTextEdit.NoWrap)
    w.setTabStopDistance(w.fontMetrics().horizontalAdvance(' ') * 2)
    return w


class Field(QWidget):
    """A labelled input with an optional hint underneath."""

    def __init__(self, title: str, widget: QWidget, hint: str = ''):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 4)
        lay.setSpacing(3)
        head = QLabel(title)
        head.setStyleSheet('font-weight: 600;')
        lay.addWidget(head)
        lay.addWidget(widget)
        if hint:
            lay.addWidget(label(hint, 'hint', wrap=True))
        self.widget = widget


def field(title: str, widget: QWidget, hint: str = '') -> Field:
    return Field(title, widget, hint)


def ask(parent, title: str, fields: list[tuple[str, QWidget, str]], yes: str = 'OK') -> bool:
    """A small form: (title, input, hint) for each."""
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    dlg.setMinimumWidth(460)
    lay = QVBoxLayout(dlg)
    for name, w, hint in fields:
        lay.addWidget(Field(name, w, hint))
        if isinstance(w, QLineEdit):
            w.returnPressed.connect(dlg.accept)
    lay.addLayout(hbox(None, button('Cancel', on_click=dlg.reject), button(yes, 'check', 'primary', on_click=dlg.accept)))
    return bool(dlg.exec())


def ask_text(parent, title: str, question: str, placeholder: str = '', secret: bool = False, value: str = '') -> str | None:
    """One line of text, or None when cancelled. A secret is kept out of the debug log."""
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    dlg.setMinimumWidth(440)
    entry = QLineEdit(value)
    entry.setPlaceholderText(placeholder)
    if secret:
        entry.setEchoMode(QLineEdit.Password)
    entry.returnPressed.connect(dlg.accept)
    lay = QVBoxLayout(dlg)
    lay.addWidget(label(question, wrap=True))
    lay.addWidget(entry)
    lay.addLayout(hbox(None, button('Cancel', on_click=dlg.reject), button('OK', 'check', 'primary', on_click=dlg.accept)))
    got = entry.text().strip() if dlg.exec() else None
    if secret:
        from .. import debuglog

        debuglog.secret(got)
    return got


class Flow(QLayout):
    """Left to right, wrapping like text."""

    def __init__(self, parent=None, gap: int = 6):
        super().__init__(parent)
        self.items: list = []
        self.gap = gap
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item) -> None:  # noqa: N802
        self.items.append(item)

    def count(self) -> int:
        return len(self.items)

    def itemAt(self, i):  # noqa: N802
        return self.items[i] if 0 <= i < len(self.items) else None

    def takeAt(self, i):  # noqa: N802
        return self.items.pop(i) if 0 <= i < len(self.items) else None

    def hasHeightForWidth(self) -> bool:  # noqa: N802
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        return self.place(QRect(0, 0, width, 0), False)

    def setGeometry(self, rect) -> None:  # noqa: N802
        super().setGeometry(rect)
        self.place(rect, True)

    def sizeHint(self):  # noqa: N802
        return self.minimumSize()

    def minimumSize(self):  # noqa: N802
        size = QSize()
        for item in self.items:
            size = size.expandedTo(item.minimumSize())
        return size

    def place(self, rect, move: bool) -> int:
        x, y, tall = rect.x(), rect.y(), 0
        for item in self.items:
            if item.widget() and item.widget().isHidden():
                continue
            size = item.sizeHint()
            if x + size.width() > rect.right() + 1 and tall:
                x, y, tall = rect.x(), y + tall + self.gap, 0
            if move:
                item.setGeometry(QRect(QPoint(x, y), size))
            x += size.width() + self.gap
            tall = max(tall, size.height())
        return y + tall - rect.y()


class ChipEditor(QWidget):
    """Pick from suggestions or type new values; shown as toggle chips."""

    changed = Signal()

    def __init__(self, suggestions: list[str] = (), placeholder: str = 'Add…'):
        super().__init__()
        self._chips: dict[str, QPushButton] = {}
        self.entry = QLineEdit()
        self.entry.setPlaceholderText(placeholder)
        self.entry.setMaximumWidth(160)
        self.entry.returnPressed.connect(self._add_typed)
        self.flow = Flow(self)
        self.flow.addWidget(self.entry)
        for s in suggestions:
            self._chip(s, False)

    def _chip(self, text: str, on: bool) -> None:
        if text in self._chips:
            self._chips[text].setChecked(on or self._chips[text].isChecked())
            return
        b = QPushButton(text)
        b.setCheckable(True)
        b.setChecked(on)
        b.setCursor(Qt.PointingHandCursor)
        b.setStyleSheet(
            'QPushButton{border-radius:12px;padding:3px 12px;}'
            f'QPushButton:checked{{background:{style.ACCENT};color:{style.ON_ACCENT};border-color:{style.ACCENT};}}'
        )
        b.toggled.connect(lambda _: self.changed.emit())
        self._chips[text] = b
        self.flow.addWidget(b)
        self.flow.items.insert(len(self._chips) - 1, self.flow.items.pop())  # before the entry

    def _add_typed(self) -> None:
        text = self.entry.text().strip()
        if text:
            self._chip(text, True)
            self.entry.clear()
            self.changed.emit()

    def offer(self, suggestions: list[str], known: list[str] = ()) -> None:
        """Starts again with these chips, none picked. ``known`` is what typing completes to."""
        for b in self._chips.values():
            self.flow.removeWidget(b)
            b.deleteLater()
        self._chips = {}
        for s in suggestions:
            self._chip(s, False)
        done = QCompleter(list(known or suggestions), self)
        done.setCaseSensitivity(Qt.CaseInsensitive)
        done.setFilterMode(Qt.MatchContains)
        self.entry.setCompleter(done)

    def set_values(self, values: list[str]) -> None:
        self.blockSignals(True)
        for b in self._chips.values():
            b.setChecked(False)
        for v in values or []:
            self._chip(str(v), True)
        self.blockSignals(False)

    def values(self) -> list[str]:
        return [t for t, b in self._chips.items() if b.isChecked()]


class Header(QWidget):
    """A page's title row: title, subtitle and action buttons on the right."""

    def __init__(self, title: str, subtitle: str = '', *actions: QWidget):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 8)
        col = QVBoxLayout()
        col.setSpacing(2)
        col.addWidget(label(title, 'title'))
        if subtitle:
            self.sub = label(subtitle, 'subtitle', wrap=True)
            col.addWidget(self.sub)
        lay.addLayout(col, 1)
        for a in actions:
            lay.addWidget(a, 0, Qt.AlignBottom)


class LongText(QPlainTextEdit):
    """Several lines of text, with a line edit's text() and setText()."""

    def __init__(self, height: int = 80, placeholder: str = ''):
        super().__init__()
        self.setFixedHeight(height)
        self.setPlaceholderText(placeholder)
        self.setTabChangesFocus(True)

    def text(self) -> str:
        return self.toPlainText()

    def setText(self, text: str) -> None:  # noqa: N802
        self.setPlainText(text)


class LogDialog(QDialog):
    """The lines a job prints, kept open until it has finished."""

    def __init__(self, parent, title: str):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(680, 380)
        self.text = QPlainTextEdit()
        self.text.setReadOnly(True)
        self.head = label('Working…', 'section')
        self.close_btn = button('Close', role='primary', on_click=self.accept)
        self.close_btn.setEnabled(False)
        lay = QVBoxLayout(self)
        lay.addWidget(self.head)
        lay.addWidget(self.text)
        lay.addLayout(hbox(None, self.close_btn))

    def add(self, line: str) -> None:
        self.text.appendPlainText(line)

    def finish(self, text: str = 'Done') -> None:
        self.head.setText(text)
        self.close_btn.setEnabled(True)

    def reject(self) -> None:
        if self.close_btn.isEnabled():
            super().reject()


__all__ = [
    'ChipEditor',
    'Field',
    'Flow',
    'Header',
    'LogDialog',
    'LongText',
    'ask',
    'ask_text',
    'button',
    'card',
    'confirm',
    'discard',
    'empty',
    'field',
    'hbox',
    'label',
    'mono',
    'scroll',
    'warn',
]
