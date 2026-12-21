from indevlin.appkit import helpdocs


def book(tmp_path):
    (tmp_path / 'index.md').write_text('# Example\n\n- [Getting started](start.md)\n- [Commands](usage.md)\n')
    (tmp_path / 'start.md').write_text('# Getting started\n\nInstall it.\n\n## Folders\n\nWhere the files go.\n')
    (tmp_path / 'usage.md').write_text('# Commands\n\n## check\n\nChecks the folders.\n')
    return helpdocs.Book(tmp_path, 'Example')


def test_pages_come_in_the_index_order(tmp_path):
    b = book(tmp_path)
    assert [p.name for p in b.pages()] == ['index', 'start', 'usage']
    assert b.page('usage').title == 'Commands'


def test_search_finds_sections_best_first(tmp_path):
    hits = book(tmp_path).search('folders')
    assert [(p.name, h) for p, h, _ in hits] == [('start', 'Folders'), ('usage', 'check')]


def test_the_help_command(tmp_path, capsys):
    b = book(tmp_path)
    assert helpdocs.command(b, [], 'example') == 0
    assert 'usage' in capsys.readouterr().out
    assert helpdocs.command(b, ['usage'], 'example') == 0
    assert 'Checks the folders' in capsys.readouterr().out
    assert helpdocs.command(b, ['nothing-like-it'], 'example') == 1
