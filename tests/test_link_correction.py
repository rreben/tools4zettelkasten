"""Regression tests for Markdown links affected by reorganization."""

import pytest

from tools4zettelkasten import reorganize as ro
from tools4zettelkasten.persistency import PersistencyManager


def test_unresolved_ids_never_produce_replacements(tmp_path, capsys):
    (tmp_path / '1_Source_000000001.md').write_text(
        '[missing](Old_deadbeef0.md) [ambiguous](Old_edcba9876.md)')
    (tmp_path / '2_First_edcba9876.md').write_text('First')
    (tmp_path / '3_Second_edcba9876.md').write_text('Second')

    assert ro.generate_list_of_link_correction_commands(
        PersistencyManager(tmp_path)) == []
    captured = capsys.readouterr()
    assert captured.out == ''
    assert 'deadbeef0' in captured.err
    assert 'edcba9876' in captured.err


def test_corrects_only_the_destination_of_a_local_link(tmp_path, monkeypatch):
    from tools4zettelkasten import cli

    name = '1_Source_000000001.md'
    old = 'Old_%54itle_1234abcde.md'
    new = '2_New_1234abcde.md'
    link = f'[Grüße – [Teil 1], „Öl“](../mycelium/{old}?mode=1#L15 "title")'
    text = (f'{link} and [two](./Old_1234abcde#L3)\n'
            f'\n`{link}` !{link} [other](https://example.org/{old})\n'
            f'\n~~~md\n{link}\n~~~\n\n    {link}\n')
    (tmp_path / name).write_text(text, encoding='utf-8')
    (tmp_path / new).write_text('New')
    manager = PersistencyManager(tmp_path)
    commands = ro.generate_list_of_link_correction_commands(manager)
    assert len(commands) == 2
    monkeypatch.setattr(cli, 'prompt', lambda _: {'proceed': True})
    cli.batch_replace(commands, manager)
    expected = text.replace(old, new, 1).replace('./Old_1234abcde', './' + new)
    assert (tmp_path / name).read_text(encoding='utf-8') == expected
    assert not ro.get_list_of_invalid_links(manager)


def test_repairs_one_reference_definition_for_two_links(tmp_path, monkeypatch):
    from tools4zettelkasten import cli

    source = tmp_path / '1_Source_000000001.md'
    old = 'Old_1234abcde.md'
    text = ('[Grüße][note] and [NOTE][] and ![picture][media]\n\n'
            f'[note]: <./{old}#details> "A title"\n'
            f'[media]: {old}\n')
    source.write_text(text, encoding='utf-8')
    (tmp_path / '2_New_1234abcde.md').write_text('Target')
    manager = PersistencyManager(tmp_path)
    commands = ro.generate_list_of_link_correction_commands(manager)
    assert len(commands) == 1
    monkeypatch.setattr(cli, 'prompt', lambda _: {'proceed': True})
    cli.batch_replace(commands, manager)
    assert source.read_text(encoding='utf-8') == text.replace(
        old, '2_New_1234abcde.md', 1)
    assert not ro.get_list_of_invalid_links(manager)


def test_only_a_complete_terminal_note_id_can_select_a_target(tmp_path):
    name = '1_Source_000000001.md'
    (tmp_path / name).write_text(
        '[encoded](./Old%20Title_1234ABCDE.md?q=old#L2) '
        '[bare](1234abcde) [long](Old_a1234abcde.md) '
        '[image](photo_1234abcde.png) [external](//other/Old_1234abcde.md) '
        r'[escaped](https\://example.org/Old_1234abcde.md) '
        '[external](mailto:Old_1234abcde.md) ![note](Old_1234abcde.md)')
    (tmp_path / '2_New_1234abcde.md').write_text('New')
    commands = ro.generate_list_of_link_correction_commands(
        PersistencyManager(tmp_path))
    assert [cmd.replace_with for cmd in commands] == [
        '[encoded](./2_New_1234abcde.md?q=old#L2)',
        '[bare](2_New_1234abcde.md)',
    ]


def test_corrects_links_in_tabbed_lists_and_multiline_quotes(tmp_path):
    source = tmp_path / '1_Source_000000001.md'
    old = 'Old_1234abcde.md'
    new = '2_Current_1234abcde.md'
    text = (f'- Item\n\t[link]({old})\n\n'
            f'> * [two\n>   lines](<{old}?q=1#L2>)\n')
    source.write_text(text)
    (tmp_path / new).write_text('Target')
    manager = PersistencyManager(tmp_path)
    commands = ro.generate_list_of_link_correction_commands(manager)
    for command in reversed(commands):
        command.apply(manager)
    assert source.read_text() == text.replace(old, new)


def test_omitted_extension_resolves_to_the_complete_filename(tmp_path):
    source = tmp_path / '1_Source_000000001.md'
    source.write_text('[note](./2_Current_1234abcde#part)')
    (tmp_path / '2_Current_1234abcde.md').write_text('Target')
    manager = PersistencyManager(tmp_path)
    command, = ro.generate_list_of_link_correction_commands(manager)
    command.apply(manager)
    assert source.read_text() == '[note](./2_Current_1234abcde.md#part)'
    assert not ro.generate_list_of_link_correction_commands(manager)


def test_reports_invalid_id_and_shared_image_reference_without_edits(tmp_path):
    source = tmp_path / '1_Source_000000001.md'
    text = ('[malformed](Unknown_1234abcdez.md) [note][same] ![photo][same]\n'
            '\n[same]: Old_1234abcde.md\n')
    source.write_text(text)
    (tmp_path / '2_Current_1234abcde.md').write_text('Target')
    unresolved = []
    assert not ro.generate_list_of_link_correction_commands(
        PersistencyManager(tmp_path), unresolved)
    assert [item['reason'] for item in unresolved] == [
        'malformed', 'shared_image_reference']
    assert source.read_text() == text


OLD = '2_07_Old_1234abcde.md'
NEW = '2_1_New_1234abcde.md'


@pytest.mark.parametrize('text', [
    '[Notwendigkeit und Vollständigkeit]({})',
    '[ÄÖÜ äöü ß]({})',
    '[Prozess – ID e90a5ab0d]({})',
    '[a-b, c. d: "e" „f“ (g)]({})',
    '[path](../mycelium/{})',
    '[Zurück – Z. 15](./{}#L15)',
    '[![icon](icon.png)]({})',
    '| A | B |\n|---|---|\n| [ä]({}) | b |',
    'text[^1]\n\n[^1]: [Fußnote]({})',
    'text[^1]\n\n[^1]: Siehe [Fußnote]({})',
    '[^1]\n\n[^1]: {}',
])
def test_repairs_link_variants_from_issue_6(tmp_path, text):
    source = tmp_path / '1_Source_000000001.md'
    source.write_text(text.format(OLD), encoding='utf-8')
    (tmp_path / NEW).write_text('Target')
    manager = PersistencyManager(tmp_path)
    assert ro.find_stale_links(manager) == [
        {'file': source.name, 'target': OLD, 'current': NEW}]
    for command in reversed(
            ro.generate_list_of_link_correction_commands(manager)):
        command.apply(manager)
    assert source.read_text(encoding='utf-8') == text.format(NEW)
    assert ro.find_stale_links(manager) == []


def test_missing_and_ambiguous_ids_are_not_stale(tmp_path):
    (tmp_path / '1_Source_000000001.md').write_text(
        '[missing](Old_deadbeef0.md) [ambiguous](Old_edcba9876.md) '
        '[no id](README.md) [current](2_First_edcba9876.md)')
    (tmp_path / '2_First_edcba9876.md').write_text('First')
    (tmp_path / '3_Second_edcba9876.md').write_text('Second')
    assert ro.find_stale_links(PersistencyManager(tmp_path)) == []


@pytest.mark.parametrize('proceed, remaining', [(True, 0), (False, 1)])
def test_cli_reports_remaining_stale_links(
        tmp_path, monkeypatch, proceed, remaining):
    from click.testing import CliRunner
    from tools4zettelkasten import cli

    (tmp_path / '1_Source_000000001.md').write_text(f'[ä]({OLD})')
    (tmp_path / '2_New_1234abcde.md').write_text('Target')
    monkeypatch.setattr(cli.st, 'ZETTELKASTEN', str(tmp_path))
    monkeypatch.setattr(cli, 'prompt', lambda _: {'proceed': proceed})
    result = CliRunner().invoke(cli.reorganize)
    assert result.exception is None
    assert f'{remaining} stale links remaining' in result.output
    assert (f'{OLD} is now 2_New_1234abcde.md' in result.output) != proceed
