"""Asking where another program is, when it can't be found."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QFileDialog, QMessageBox

from .. import programs


def ask(parent, name: str, title: str, settings_dir: Path, why: str = '') -> str | None:
    """The program, found or chosen and then remembered; None when there is none."""
    found = programs.find(name, settings_dir)
    if found:
        return found
    box = QMessageBox(parent)
    box.setWindowTitle(f'Where is {title}?')
    box.setText(f'{title} was not found. {why}'.strip())
    choose = box.addButton('Choose it…', QMessageBox.AcceptRole)
    box.addButton('Cancel', QMessageBox.RejectRole)
    box.exec()
    if box.clickedButton() is not choose:
        return None
    path, _ = QFileDialog.getOpenFileName(parent, f'The {name} program', str(Path.home()))
    if not path:
        return None
    programs.remember(settings_dir, name, path)
    return path
