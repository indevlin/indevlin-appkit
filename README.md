# indevlin-appkit

The parts every Indevlin application shares: the window and its look, the Help window and
`help` command, and the debug log. Pressroom, Cutaway, Proprietor and Indevlin Game Studio
are built on it.

| Module | What it is | Needs |
|---|---|---|
| `indevlin.appkit` | `App`: an application's name, version and settings prefix | Python |
| `indevlin.appkit.debuglog` | `--debug`: a log of everything, credentials taken out | Python |
| `indevlin.appkit.helpdocs` | `docs/` as a book: pages in order, search, the `help` command | Python; Rich or glow to show pages |
| `indevlin.appkit.programs` | another program: finding it, remembering where it is, running it | Python |
| `indevlin.appkit.tui` | the terminal interface's questions, picker and Help screen | textual |
| `indevlin.appkit.gui.style` | light and dark palettes, the stylesheet, icons, `start` | PySide6 |
| `indevlin.appkit.gui.widgets` | buttons, fields, dialogs, chips, the job log | PySide6 |
| `indevlin.appkit.gui.window` | `Window`: menus, View > Colours, Help, About, jobs | PySide6, markdown-it-py |
| `indevlin.appkit.gui.shell` | `Shell`: a welcome page, then a sidebar of grouped panels | PySide6 |
| `indevlin.appkit.gui.tree` | the file tree beside a page | PySide6 |
| `indevlin.appkit.gui.records` | `ListEditor`: a tree of files or records beside a form, saved explicitly | PySide6 |
| `indevlin.appkit.gui.threads` | work off the window's thread | PySide6 |
| `indevlin.appkit.gui.programs` | asking where another program is, when it can't be found | PySide6 |

## Using it

An application carries it as a submodule in `vendor/indevlin-appkit`, and `grel` moves it to
the newest release. [docs/using.md](docs/using.md) has the details.

## Building and testing

```sh
git clone https://github.com/indevlin/indevlin-appkit.git
cd indevlin-appkit
python3 -m pip install -e '.[gui,terminal,dev]'
python3 -m pytest
```

## The wiki

`.github/workflows/wiki.yml` copies this README, the changelog and `docs/` to the
[wiki](https://github.com/indevlin/indevlin-appkit/wiki) when they change on `main`. Edit them here, not
there. GitHub makes a wiki's repository when its first page is saved, so that has to be done by
hand once: **Wiki > Create the first page**.

## License

[MIT](LICENSE), the icons in `src/indevlin/appkit/gui/icons` included.
