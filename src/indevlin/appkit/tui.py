"""The terminal interface's shared parts: questions, a list to pick from, and the documentation.

An application's CSS includes ``CSS`` for these to look right.
"""

from __future__ import annotations


from rich.markup import escape
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen, Screen
from textual.widgets import Footer, Header, Input, Label, MarkdownViewer, OptionList, Static

CSS = """
#dialog { width: 76; height: auto; max-height: 80%; padding: 1 2; border: thick $accent; background: $surface; }
Confirm, Ask, Pick { align: center middle; }
Pick OptionList { max-height: 24; }
HelpScreen #contents { width: 38; border-right: solid $accent 40%; }
HelpScreen MarkdownViewer { width: 1fr; }
#dialog-body { margin: 1 0; height: auto; max-height: 20; overflow-y: auto; }
.hint { color: $text-muted; }
"""


class Confirm(ModalScreen[bool]):
    BINDINGS = [Binding('y', 'yes', 'Yes'), Binding('n,escape', 'no', 'No')]

    def __init__(self, title: str, body: str = ''):
        super().__init__()
        self.heading, self.body = title, body

    def compose(self) -> ComposeResult:
        with Vertical(id='dialog'):
            yield Label(f'[b]{escape(self.heading)}[/b]')
            yield Static(escape(self.body), id='dialog-body')
            yield Label('[b]y[/b] yes   [b]n[/b] no', classes='hint')

    def action_yes(self) -> None:
        self.dismiss(True)

    def action_no(self) -> None:
        self.dismiss(False)


class Ask(ModalScreen[str | None]):
    BINDINGS = [Binding('escape', 'cancel', 'Cancel')]

    def __init__(self, title: str, value: str = '', placeholder: str = '', secret: bool = False):
        super().__init__()
        self.heading, self.value, self.placeholder, self.secret = title, value, placeholder, secret

    def compose(self) -> ComposeResult:
        with Vertical(id='dialog'):
            yield Label(f'[b]{escape(self.heading)}[/b]')
            yield Input(value=self.value, placeholder=self.placeholder, password=self.secret)
            yield Label('[b]enter[/b] ok   [b]esc[/b] cancel', classes='hint')

    def on_input_submitted(self, e: Input.Submitted) -> None:
        self.dismiss(e.value.strip())

    def action_cancel(self) -> None:
        self.dismiss(None)


class Pick(ModalScreen[str | None]):
    BINDINGS = [Binding('escape', 'cancel', 'Cancel')]

    def __init__(self, title: str, choices: list[tuple[str, str]]):
        super().__init__()
        self.heading, self.choices = title, choices

    def compose(self) -> ComposeResult:
        with Vertical(id='dialog'):
            yield Label(f'[b]{escape(self.heading)}[/b]')
            yield OptionList(*(label for _, label in self.choices))

    def on_option_list_option_selected(self, e: OptionList.OptionSelected) -> None:
        self.dismiss(self.choices[e.option_index][0])

    def action_cancel(self) -> None:
        self.dismiss(None)


class HelpScreen(Screen):
    """The documentation: a list of pages, with a search, and the page."""

    BINDINGS = [Binding('escape,q', 'close', 'Close'), Binding('slash', 'search', 'Search')]

    def __init__(self, books):
        super().__init__()
        self.books = books if isinstance(books, (list, tuple)) else [books]
        self.rows: list = []

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with Vertical(id='contents'):
                yield Input(placeholder='search', id='words')
                yield OptionList(id='pages-list')
            yield MarkdownViewer('', show_table_of_contents=False)
        yield Footer()

    async def on_mount(self) -> None:
        self.fill('')
        self.query_one('#pages-list').focus()
        if self.rows:
            await self.show(self.rows[0][1])

    def fill(self, words: str) -> None:
        self.rows = []
        for book in self.books:
            found = [(p, '') for p in book.pages()] if not words.strip() else [(p, h) for p, h, _ in book.search(words)[:20]]
            for page, heading in found:
                name = book.title if page.name == 'index' else page.title
                self.rows.append((f'{name}: {heading}' if heading and heading != page.title else name, page))
        listed = self.query_one('#pages-list', OptionList)
        listed.clear_options()
        listed.add_options([escape(title) for title, _ in self.rows])

    async def show(self, page) -> None:
        viewer = self.query_one(MarkdownViewer)
        await viewer.document.update(page.text)
        viewer.scroll_home(animate=False)

    def on_input_changed(self, e: Input.Changed) -> None:
        self.fill(e.value)

    async def on_option_list_option_selected(self, e: OptionList.OptionSelected) -> None:
        await self.show(self.rows[e.option_index][1])

    async def on_markdown_link_clicked(self, e) -> None:
        e.stop()
        e.prevent_default()
        for book in self.books:
            page = book.page(e.href.split('#')[0]) if e.href.split('#')[0] else None
            if page:
                await self.show(page)
                return
        if e.href.startswith('http'):
            self.app.open_url(e.href)

    def action_search(self) -> None:
        self.query_one('#words').focus()

    def action_close(self) -> None:
        self.dismiss()


__all__ = ['CSS', 'Ask', 'Confirm', 'HelpScreen', 'Pick']
