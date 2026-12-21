# Using it

## In an application's repository

It is a submodule:

```sh
git submodule add -b main https://github.com/indevlin/indevlin-appkit.git vendor/indevlin-appkit
```

`grel` moves it to its newest release when the application is released, and `gsubs` keeps a
checkout in line with what the application records. The application's `pyproject.toml` finds it:

```toml
[tool.setuptools.packages.find]
where = ["src", "vendor/indevlin-appkit/src"]

[tool.setuptools.package-data]
"indevlin.appkit.gui" = ["icons/*.svg"]
```

`run.py` and the tests put `vendor/indevlin-appkit/src` on the path too, and workflows check
out with `submodules: true`. A built binary needs `indevlin.appkit.gui.icons` as data and the
`indevlin.appkit.gui` modules as hidden imports, since the window is imported late.

## In the code

```python
from indevlin.appkit import App, debuglog, helpdocs

APP = App('Example', version, env='EXAMPLE', app_id='com.indevlin.example', about='Things, made.')
```

Before the window: give the palettes, then start. The colours are module attributes, so modules
that import them by name have to be imported after `start`.

```python
from indevlin.appkit.gui import style

style.use(light={...}, dark={...}, default='light', glyphs=my_svg)
qapp = style.start(sys.argv[:1], APP)

from .window import MainWindow  # reads style.INK and the rest as it loads
```

A palette names the keys in `style.KEYS`; one it leaves out comes from the built-in palette.
`glyphs(name)` returns an icon's SVG text, or `''` for the icons here.

`Window` gives menus (`menu`, `view_menu`, `help_menu`), Help from `books()`, About from the
`App`, and `job(title, fn)`, which runs `fn(say, ask)` with its lines in a window. `Shell` adds
a welcome page and, once `open_host(host)` is called, a sidebar of the panels `groups(host)` gives.

## Changing it

Every application gets a change at its next release, so a change that would need an
application changed too says so in the changelog, under the release it ships in.
