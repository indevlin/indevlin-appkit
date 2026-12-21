"""A main window with the parts every application has: menus, Help, colours, About, and jobs with their lines shown."""

from __future__ import annotations

import html
from collections.abc import Callable

from PySide6.QtGui import QAction, QActionGroup, QKeySequence
from PySide6.QtWidgets import QMainWindow, QMenu, QMessageBox

from .. import App
from ..helpdocs import Book
from . import style, threads
from .widgets import LogDialog, ask_text, confirm


class Window(QMainWindow):
    #: Set by the application.
    APP = App('')
    #: Under the name in About.
    SITE = ('indevlin.com', 'https://www.indevlin.com')

    def __init__(self):
        super().__init__()
        self.setWindowTitle(self.APP.heading)
        self.help_window = None

    # ── for the application to supply ────────────────────────────────────────────────────

    def books(self) -> list[Book]:
        """The documentation; the first is the application's own."""
        return []

    # ── menus ────────────────────────────────────────────────────────────────────────────

    def menu(self, title: str, entries) -> QMenu:
        """A menu on the bar: (text, shortcut, function) for each item, None for a line."""
        menu = QMenu(title, self)
        self.menuBar().addMenu(menu)
        self.fill(menu, entries)
        return menu

    def fill(self, menu: QMenu, entries) -> None:
        for entry in entries:
            if entry is None:
                menu.addSeparator()
                continue
            text, key, fn = entry[:3]
            action = QAction(text, self)
            if key:
                action.setShortcut(QKeySequence(key))
            action.triggered.connect(lambda _=False, f=fn: f())
            menu.addAction(action)

    def view_menu(self, entries=()) -> QMenu:
        """View: these items, then Colours."""
        menu = self.menu('&View', entries)
        sub = menu.addMenu('Colours')
        group = QActionGroup(self)
        now = style.chosen(self.APP)
        for value, text in (('system', 'Same as the desktop'), ('light', 'Light'), ('dark', 'Dark')):
            action = QAction(text, self, checkable=True)
            action.setChecked(value == now)
            action.triggered.connect(lambda _=False, v=value: self.set_colours(v))
            group.addAction(action)
            sub.addAction(action)
        return menu

    def help_menu(self, entries=()) -> QMenu:
        """Help: contents, search, a page each, these items, then About."""
        items = [('Contents', QKeySequence.HelpContents, self.help), ('Search…', 'Ctrl+Shift+H', lambda: self.help(search=True)), None]
        for n, book in enumerate(self.books()):
            if n == 0:
                items += [(p.title, '', lambda p=p: self.help(p.name)) for p in book.pages()[1:]]
            else:
                items.append((f'{book.title}: contents', '', lambda n=n: self.help('index', n)))
        if entries:
            items += [None, *entries]
        return self.menu('&Help', [*items, None, (f'About {self.APP.heading}', '', self.about)])

    def set_colours(self, choice: str) -> None:
        style.remember(self.APP, choice)
        if style.resolve(choice) != style.SCHEME:
            QMessageBox.information(self, self.APP.heading, f'{self.APP.heading} uses these colours from the next time it opens.')

    def about(self) -> None:
        app, (site, url) = self.APP, self.SITE
        text = f'<b>{html.escape(app.heading)} {html.escape(app.version)}</b>'
        if app.about:
            text += f'<p>{html.escape(app.about).replace(chr(10), "<br>")}</p>'
        text += f'<p>Indevlin, LLC · <a href="{url}">{site}</a></p><p>{html.escape(app.license)}</p>'
        if app.disclaimer:
            text += f'<p style="font-size:small">{html.escape(app.disclaimer)}</p>'
        QMessageBox.about(self, f'About {app.heading}', text)

    def help(self, page: str = '', book: int = 0, search: bool = False) -> None:
        from .help import HelpWindow

        if self.help_window is None:
            self.help_window = HelpWindow(self.books(), self, f'{self.APP.heading} help')
        if page:
            self.help_window.open(page, book)
        self.help_window.show()
        self.help_window.raise_()
        if search:
            self.help_window.search.setFocus()

    # ── work ─────────────────────────────────────────────────────────────────────────────

    def job(self, title: str, fn: Callable, done: Callable | None = None) -> None:
        """Runs ``fn(say, ask)`` off the window's thread, with its lines shown in a window."""
        log = LogDialog(self, title)

        def finished(result) -> None:
            failed = isinstance(result, BaseException)
            if failed:
                log.add(f'{result}')
            log.finish('It did not work' if failed else 'Done')
            if done and not failed:
                done(result)

        def ask(question: str, secret: bool):
            if secret:
                return ask_text(log, title, question, secret=True)
            return 'yes' if confirm(log, title, question, 'Yes') else 'no'

        def work(job):
            return fn(job.line.emit, job.ask_with(ask))

        threads.start(self, work, log.add, finished)
        log.exec()


__all__ = ['Window']
