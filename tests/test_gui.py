"""The window's parts, off screen."""

from __future__ import annotations

import os

import pytest

pytest.importorskip('PySide6')
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PySide6.QtWidgets import QApplication, QLabel  # noqa: E402

from indevlin.appkit import App, helpdocs  # noqa: E402
from indevlin.appkit.gui import style, threads  # noqa: E402

APP = App('Example', '20261221', about='Things, made.', env='EXAMPLE', disclaimer='No warranty.')


@pytest.fixture(scope='module')
def qapp():
    style.use(dark={'ACCENT': '#ff0000'}, default='dark', extra='QLabel#x { color: red; }', glyphs=lambda n: '<svg/>' if n == 'own' else '')
    return style.start(['test'], APP)


def test_palettes_fill_in_what_they_leave_out(qapp):
    assert style.SCHEME in ('light', 'dark')
    style.apply('dark')
    assert style.ACCENT == '#ff0000' and style.INK == style.DARK['INK']
    assert 'QLabel#x' in style.STYLESHEET and '#ff0000' in style.STYLESHEET
    style.apply('light')
    assert style.ACCENT == style.LIGHT['ACCENT']
    assert all(k in vars(style) for k in style.KEYS)


def test_icons_come_from_the_application_then_from_here(qapp):
    assert not style.icon('chevron').isNull()
    assert not style.icon('own').isNull()
    assert style.icon('no-such-icon').isNull()


def test_the_chosen_colours(qapp, monkeypatch):
    monkeypatch.setenv('EXAMPLE_THEME', 'light')
    assert style.chosen(APP) == 'light'
    assert style.resolve('dark') == 'dark'
    assert style.resolve('system') in ('light', 'dark')


def test_widgets(qapp):
    from indevlin.appkit.gui import widgets as w

    hit = []
    b = w.button('Go', 'check', 'primary', on_click=lambda: hit.append(1))
    b.click()
    assert hit == [1] and b.property('role') == 'primary'
    lay = w.hbox(w.label('a'), None, 8, w.Field('Name', QLabel()))
    assert lay.count() == 4
    w.empty(lay)
    assert lay.count() == 0
    chips = w.ChipEditor(['a', 'b'])
    chips.set_values(['b', 'c'])
    assert chips.values() == ['b', 'c']


def test_a_job_runs_off_the_window(qapp):
    got = []
    w = QLabel()
    threads.start(w, lambda job: 6 * 7, on_done=got.append)
    assert threads.wait()
    QApplication.processEvents()
    assert got == [42]


def window_class(tmp_path):
    from indevlin.appkit.gui.shell import Panel, Shell

    (tmp_path / 'index.md').write_text('# Example\n\n- [Getting started](start.md)\n')
    (tmp_path / 'start.md').write_text('# Getting started\n\n## Folders\n\nWhere the files go.\n')

    class Example(Shell):
        APP = APP

        def books(self):
            return [helpdocs.Book(tmp_path, 'Example')]

        def groups(self, host):
            return [('Things', [Panel('one', 'One', lambda h, w: QLabel(f'one of {h}'), 'eye'), Panel('two', 'Two', lambda h, w: QLabel('two'))])]

        def view_entries(self):
            return [('Reload', '', lambda: None)]

    return Example


def test_a_shell_shows_its_panels_and_help(qapp, tmp_path):
    w = window_class(tmp_path)()
    assert w.stack.currentWidget() is w.start_page
    w.open_host('box')
    assert list(w.panels) == ['one', 'two'] and w.made['one'].text() == 'one of box'
    w.go('two')
    assert w.pages.currentWidget() is w.made['two']
    menus = [a.text() for a in w.menuBar().actions()]
    assert menus == ['&File', '&View', '&Help']
    help_items = [a.text() for a in w.menuBar().actions()[2].menu().actions() if a.text()]
    assert help_items == ['Contents', 'Search…', 'Getting started', 'About Example']
    w.help('start')
    assert 'Where the files go' in w.help_window.view.toPlainText()
    w.help_window.search.setText('folders')
    assert w.help_window.tree.topLevelItem(0).childCount() == 1
    w.help_window.close()
    w.refresh()
    assert 'two' in w.made
    w.close()


def test_rendered_help_has_heading_ids(qapp):
    from indevlin.appkit.gui.help import render

    out = render('# Getting started\n\n| a | b |\n|---|---|\n| 1 | 2 |\n')
    assert 'id="getting-started"' in out and '<table>' in out


def stand_in(folder, name, body):
    """A program that runs body in Python: a .cmd on Windows, a shell script elsewhere."""
    import stat
    import sys

    folder.mkdir(parents=True, exist_ok=True)
    script = folder / f'{name}.py'
    script.write_text(body)
    if sys.platform == 'win32':
        tool = folder / f'{name}.cmd'
        tool.write_text(f'@"{sys.executable}" "{script}" %*\n')
    else:
        tool = folder / name
        tool.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n')
        tool.chmod(tool.stat().st_mode | stat.S_IEXEC)
    return tool


def test_another_program_is_found_and_remembered(tmp_path):
    from indevlin.appkit import programs

    tool = stand_in(tmp_path / 'bin', 'thing', "import sys\nprint('one')\nprint('two', *sys.argv[1:])\n")
    assert programs.find('no-such-thing-here', tmp_path) == ''
    programs.remember(tmp_path, 'thing', str(tool))
    assert programs.find('thing', tmp_path) == str(tool)
    lines = []
    assert programs.run(str(tool), ['x'], lines.append) == 0
    assert lines == ['one', 'two x']
    programs.remember(tmp_path, 'thing', '')
    assert programs.remembered(tmp_path, 'thing') == ''


def test_a_list_editor_makes_a_unique_file(tmp_path):
    from indevlin.appkit.gui.records import unique

    (tmp_path / 'a.md').write_text('')
    assert unique(tmp_path, 'b').name == 'b.md' and unique(tmp_path, 'a').name == 'a-2.md'
