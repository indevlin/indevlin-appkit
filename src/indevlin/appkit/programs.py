"""Other programs this one hands work to: finding each, remembering where it is, and running it.

Where a program was found or chosen is kept in ``programs.json`` in the application's own settings folder.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

FILE = 'programs.json'


def _usable(path: str) -> bool:
    p = Path(path)
    return p.is_file() and os.access(p, os.X_OK) or p.suffix == '.app' and p.is_dir()


def installed(name: str) -> list[Path]:
    """Where the build scripts install ``name`` on this system."""
    home = Path.home()
    title = name.capitalize()
    if sys.platform == 'win32':
        local = Path(os.environ.get('LOCALAPPDATA', home / 'AppData' / 'Local'))
        return [local / 'Programs' / title / f'{name}.exe', local / 'Programs' / title / f'{title}.exe']
    if sys.platform == 'darwin':
        return [d / f'{title}.app' / 'Contents' / 'MacOS' / title for d in (home / 'Applications', Path('/Applications'))]
    return [home / '.local' / 'bin' / name]


def remembered(settings_dir: Path, name: str) -> str:
    try:
        return str(json.loads((Path(settings_dir) / FILE).read_text(encoding='utf-8')).get(name, ''))
    except (OSError, ValueError, AttributeError):
        return ''


def remember(settings_dir: Path, name: str, path: str) -> None:
    """Keeps where ``name`` is; an empty path forgets it."""
    file = Path(settings_dir) / FILE
    try:
        known = json.loads(file.read_text(encoding='utf-8'))
        known = known if isinstance(known, dict) else {}
    except (OSError, ValueError):
        known = {}
    if path:
        known[name] = str(path)
    else:
        known.pop(name, None)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(known, indent=1) + '\n', encoding='utf-8')


def find(name: str, settings_dir: Path | None = None, chosen: str = '') -> str:
    """``chosen``, else where it was remembered, else on PATH, else where it installs; '' when it isn't anywhere."""
    for c in (chosen, remembered(settings_dir, name) if settings_dir else '', shutil.which(name) or '', *map(str, installed(name))):
        if c and _usable(c):
            return c
    return ''


def run(program: str, args: list[str], say: Callable[[str], None] | None = None, cwd: Path | None = None) -> int:
    """Runs it to the end. With ``say``, each line it prints goes there; without, to this program's own output."""
    argv = [program, *map(str, args)]
    env = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
    for key in ('LD_LIBRARY_PATH', 'QT_PLUGIN_PATH'):  # a frozen caller's own libraries are not the other program's
        if getattr(sys, 'frozen', False):
            env.pop(key, None)
    if say is None:
        return subprocess.run(argv, cwd=cwd, env=env).returncode
    p = subprocess.Popen(argv, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
    assert p.stdout is not None
    for line in p.stdout:
        say(line.rstrip('\n'))
    return p.wait()


def start(program: str, args: list[str], cwd: Path | None = None, own: bool = True) -> subprocess.Popen:
    """Starts it and leaves it running. ``own`` gives it a session of its own, so it outlives this program."""
    env = dict(os.environ)
    if getattr(sys, 'frozen', False):
        env.pop('LD_LIBRARY_PATH', None)
    quiet = {} if own else {'stdout': subprocess.DEVNULL, 'stderr': subprocess.DEVNULL}
    return subprocess.Popen([program, *map(str, args)], cwd=cwd, env=env, start_new_session=own, stdin=subprocess.DEVNULL, **quiet)


__all__ = ['find', 'installed', 'remember', 'remembered', 'run', 'start']
