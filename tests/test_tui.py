"""The terminal interface's parts, driven by textual's pilot."""

from __future__ import annotations

import asyncio

import pytest

pytest.importorskip('textual')

from textual.app import App  # noqa: E402

from indevlin.appkit import helpdocs  # noqa: E402
from indevlin.appkit.tui import CSS, Ask, HelpScreen, Pick  # noqa: E402


class Example(App):
    CSS = CSS


def test_questions_and_help(tmp_path):
    (tmp_path / 'index.md').write_text('# Example\n\n- [Getting started](start.md)\n')
    (tmp_path / 'start.md').write_text('# Getting started\n\nWhere the files go.\n')
    got = []

    async def go():
        app = Example()
        async with app.run_test() as pilot:
            app.push_screen(Ask('Name?'), got.append)
            await pilot.press('a', 'b', 'enter')
            app.push_screen(Pick('Which?', [('x', 'Ex'), ('y', 'Why')]), got.append)
            await pilot.press('down', 'enter')
            await app.push_screen(HelpScreen(helpdocs.Book(tmp_path, 'Example')))
            await pilot.pause()
            assert [t for t, _ in app.screen.rows] == ['Example', 'Getting started']

    asyncio.run(go())
    assert got[0] == 'ab' and got[1] in ('x', 'y')
