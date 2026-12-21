# indevlin-appkit CHANGELOG

Last updated: 20261221

---

## Unreleased

### Changed: the Sponsor button
- It comes from the indevlin organisation's defaults; this repository's `.github/FUNDING.yml` is gone.

### Removed: macOS
- `programs` no longer looks for or accepts a macOS application bundle.

### Changed
- The documentation describes appkit by itself.
- Tests run on Linux and Windows, no longer on macOS.

## Released in 20261221

### Changed: workflows
- Tests run on every push to dev, and no longer again on main, which only ever gets what dev has.
- `.github/workflows/wiki.yml` copies the README, the changelog and `docs/` to the wiki.

### Added
- `App`, `debuglog` and `helpdocs`.
- `gui.style`: one stylesheet, filled in from its light and dark palettes; `use()` takes the palettes, more stylesheet and where icons come from, `start()` picks light, dark or the desktop's choice. The drop-down arrow and the tick are drawn in the palette's colours.
- `gui.widgets`, `gui.threads`, `gui.tree` and the Help window.
- `gui.window.Window`: menus, View > Colours, Help with a page each, About and jobs with their lines shown. `gui.shell.Shell` adds a welcome page and a sidebar of grouped panels.
- 190 interface icons, drawn in the palette's ink.
- `programs`: finding another program (as chosen, on PATH, or where the build scripts install it), remembering where it is in `programs.json`, and running it with its lines passed on; `gui.programs.ask` asks where it is when it can't be found.
- `gui.records.ListEditor`: a tree of files or records beside a form.
- `tui`: the terminal interface's `Ask`, `Pick`, `Confirm` and `HelpScreen`.
