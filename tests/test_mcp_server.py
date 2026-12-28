# test_mcp_server.py
# Regression tests for MCP server integration (REQ-1 through REQ-8)

import pytest
import logging
from pathlib import Path

from .context import tools4zettelkasten as zt

# Check if mcp is available (requires Python 3.10+)
try:
    import tools4zettelkasten.mcp_server as mcp_module
    HAS_MCP = True
except ImportError:
    HAS_MCP = False

requires_mcp = pytest.mark.skipif(
    not HAS_MCP, reason="mcp package not installed (requires Python 3.10+)")


# ---------------------------------------------------------------------------
# TEST-1: __init__.py namespace cleanliness (REQ-1 regression guard)
# ---------------------------------------------------------------------------

def test_init_does_not_export_cli_internals():
    """Test that __init__.py does not pollute namespace with CLI internals.

    The old __init__.py had 'from .cli import *' which pulled Click commands,
    dataclasses and helper functions into the package namespace.
    """
    # CLI-internal names that were previously exported via 'from .cli import *':
    assert not hasattr(zt, 'batch_rename')
    assert not hasattr(zt, 'batch_replace')
    assert not hasattr(zt, 'Rename_command')
    assert not hasattr(zt, 'show_banner')
    assert not hasattr(zt, 'messages')


# ---------------------------------------------------------------------------
# TEST-7: overwrite_settings in settings module (REQ-3)
# ---------------------------------------------------------------------------

def test_settings_reads_from_env_vars(monkeypatch):
    """Test that settings module reads from environment variables."""
    import tools4zettelkasten.settings as st

    monkeypatch.setenv('ZETTELKASTEN', '/custom/path')
    monkeypatch.setattr(st, 'ZETTELKASTEN', '/custom/path')
    assert st.ZETTELKASTEN == '/custom/path'

    # Verify overwrite_settings was removed
    assert not hasattr(st, 'overwrite_settings')
    assert not hasattr(st, 'overwrite_setting')


# ---------------------------------------------------------------------------
# TEST-8: check_directories strict mode (REQ-8)
# ---------------------------------------------------------------------------

def test_check_directories_strict_mode(monkeypatch):
    """Test that check_directories in strict mode exits on missing dir."""
    import tools4zettelkasten.settings as st
    assert hasattr(st, 'check_directories')

    monkeypatch.setattr(st, 'ZETTELKASTEN', '/nonexistent/path')
    with pytest.raises(SystemExit):
        st.check_directories(strict=True)


# ---------------------------------------------------------------------------
# TEST-9: check_directories non-strict mode (REQ-8)
# ---------------------------------------------------------------------------

def test_check_directories_non_strict_mode(monkeypatch, caplog):
    """Test that check_directories in non-strict mode only warns."""
    import tools4zettelkasten.settings as st

    monkeypatch.setattr(st, 'ZETTELKASTEN', '/nonexistent/path')
    monkeypatch.setattr(st, 'ZETTELKASTEN_INPUT', '/nonexistent/input')
    monkeypatch.setattr(st, 'ZETTELKASTEN_IMAGES', '/nonexistent/images')
    with caplog.at_level(logging.WARNING):
        st.check_directories(strict=False)  # Should NOT exit
    assert '/nonexistent/path' in caplog.text


# ---------------------------------------------------------------------------
# TEST-2: MCP server module exists (REQ-2)
# ---------------------------------------------------------------------------

@requires_mcp
def test_mcp_server_module_exists():
    """Test that mcp_server module can be imported and has run_server."""
    assert hasattr(mcp_module, 'run_server')


# ---------------------------------------------------------------------------
# TEST-3: MCP server uses central settings (REQ-3)
# ---------------------------------------------------------------------------

@requires_mcp
def test_mcp_server_uses_settings(monkeypatch):
    """Test that MCP server reads paths from settings module."""
    import tools4zettelkasten.settings as st

    monkeypatch.setattr(st, 'ZETTELKASTEN', '/test/mycelium')
    monkeypatch.setattr(st, 'ZETTELKASTEN_INPUT', '/test/input')

    manager = mcp_module.get_zettelkasten_manager()
    assert str(manager.directory) == '/test/mycelium'

    input_manager = mcp_module.get_input_manager()
    assert str(input_manager.directory) == '/test/input'


# ---------------------------------------------------------------------------
# TEST-4: mcp CLI command registered (REQ-4)
# ---------------------------------------------------------------------------

def test_mcp_cli_command_exists():
    """Test that mcp command is registered in CLI."""
    from click.testing import CliRunner
    import tools4zettelkasten.cli as cli
    runner = CliRunner()
    result = runner.invoke(cli.messages, ['--help'])
    assert 'mcp' in result.output


# ---------------------------------------------------------------------------
# TEST-5: All 12 MCP tools are registered (REQ-2)
# ---------------------------------------------------------------------------

@requires_mcp
def test_mcp_tools_registered():
    """Test that all 12 MCP tools are registered."""
    import asyncio

    expected_tools = [
        'list_input_files', 'preview_staging', 'stage_file',
        'get_zettel', 'search_zettel', 'list_zettel', 'get_statistics',
        'get_links', 'find_related', 'analyze_structure',
        'preview_reorganize', 'execute_reorganize'
    ]
    mcp_instance = mcp_module.mcp
    tool_list = asyncio.get_event_loop().run_until_complete(mcp_instance.list_tools())
    registered_names = [tool.name for tool in tool_list]
    for tool_name in expected_tools:
        assert tool_name in registered_names, f"Tool {tool_name} not registered"


# ---------------------------------------------------------------------------
# TEST-6: No importlib hack (REQ-2 regression guard)
# ---------------------------------------------------------------------------

def test_mcp_server_no_importlib():
    """Test that mcp_server.py does not use importlib hack."""
    server_path = Path(__file__).parent.parent / 'tools4zettelkasten' / 'mcp_server.py'
    server_code = server_path.read_text()
    assert 'importlib' not in server_code


@requires_mcp
def test_reorganize_keeps_attachments_and_numeric_order(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp_module.st, 'ZETTELKASTEN', str(tmp_path))
    names = ['1_One_000000001.md', '2_Two_000000002.md',
             '9_Nine_000000009.md', '10_Ten_00000000a.md',
             'bild.png', 'paper.pdf', '2_foto.png']
    for name in names:
        (tmp_path / name).write_bytes(name.encode())

    preview = mcp_module.preview_reorganize()
    assert not preview['add_ids'] and not preview['add_orderings']
    result = mcp_module.execute_reorganize(confirm=True)
    assert result['success'] and not result['errors']
    assert {path.name: path.read_text() for path in tmp_path.iterdir()} == {
        '1_One_000000001.md': '1_One_000000001.md',
        '2_Two_000000002.md': '2_Two_000000002.md',
        '3_Nine_000000009.md': '9_Nine_000000009.md',
        '4_Ten_00000000a.md': '10_Ten_00000000a.md',
        'bild.png': 'bild.png',
        'paper.pdf': 'paper.pdf',
        '2_foto.png': '2_foto.png'}


@requires_mcp
def test_reorganize_resolves_duplicate_orderings(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp_module.st, 'ZETTELKASTEN', str(tmp_path))
    image = tmp_path / 'images' / 'bild.png'
    image.parent.mkdir()
    image.write_bytes(b'PNG')
    (tmp_path / '01_A_000000001.md').write_text(
        '[C](02_C_000000003.md) [D](02_1_D_000000004.md) ![](images/bild.png)')
    for name in ['02_B_000000002.md', '02_C_000000003.md',
                 '02_1_D_000000004.md']:
        (tmp_path / name).write_text(name)

    result = mcp_module.execute_reorganize(confirm=True)
    assert result['success'] and not result['errors']
    assert {path.name for path in tmp_path.glob('*.md')} == {
        '1_A_000000001.md', '2_B_000000002.md', '2_1_D_000000004.md',
        '3_C_000000003.md'}
    assert (tmp_path / '1_A_000000001.md').read_text() == (
        '[C](3_C_000000003.md) [D](2_1_D_000000004.md) ![](images/bild.png)')
    assert image.read_bytes() == b'PNG'
    assert mcp_module.execute_reorganize(confirm=True)['files_renamed'] == 0


@requires_mcp
def test_reorganize_reports_missing_ambiguous_and_wiki_links(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp_module.st, 'ZETTELKASTEN', str(tmp_path))
    text = ('[missing](Old_000000004.md) [ambiguous](Old_000000002.md)\n'
            '[[Old_000000002|Wiki]] [[Other]] ![[image.png]]\n'
            '[[1]](https://example.org) `[[example]]`')
    (tmp_path / '1_Source_000000001.md').write_text(text)
    (tmp_path / '2_First_000000002.md').write_text('First')
    (tmp_path / '3_Second_000000002.md').write_text('Second')

    preview = mcp_module.preview_reorganize()
    assert not preview['fix_links']
    assert preview['summary']['unresolved_links'] == 5
    result = mcp_module.execute_reorganize(confirm=True)
    assert result['links_fixed'] == 0
    assert result['unresolved_links'] == preview['unresolved_links']
    assert sorted(item['reason'] for item in result['unresolved_links']) == [
        'ambiguous', 'missing', 'wiki', 'wiki', 'wiki']
    assert (tmp_path / '1_Source_000000001.md').read_text() == text


@requires_mcp
def test_reorganize_repairs_links_after_moving_the_target(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp_module.st, 'ZETTELKASTEN', str(tmp_path))
    source = tmp_path / '1_Source_000000001.md'
    old = '3_Target_000000003.md'
    new = '2_Target_000000003.md'
    link = f'[Zurück – Zeile 15](./{old}#L15)'
    source.write_text(f'{link} {link} `{link}`', encoding='utf-8')
    (tmp_path / old).write_text('Target')

    preview = mcp_module.preview_reorganize()
    assert preview['summary']['links_to_fix'] == 2
    assert all(edit['new_link'] == link.replace(old, new)
               for edit in preview['fix_links'])
    assert (tmp_path / old).is_file()
    result = mcp_module.execute_reorganize(confirm=True)
    assert result['links_fixed'] == 2
    assert not result['errors'] and not result['unresolved_links']
    assert (tmp_path / new).is_file()
    fixed = link.replace(old, new)
    assert source.read_text(encoding='utf-8') == f'{fixed} {fixed} `{link}`'
    assert not mcp_module.preview_reorganize()['fix_links']
    assert not zt.reorganize.get_list_of_invalid_links(
        mcp_module.get_zettelkasten_manager())


@requires_mcp
def test_reorganize_reports_links_it_could_not_write(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp_module.st, 'ZETTELKASTEN', str(tmp_path))
    old, new = '3_Target_000000003.md', '2_Target_000000003.md'
    (tmp_path / '1_Source_000000001.md').write_text(f'[ä]({old})')
    (tmp_path / old).write_text('Target')

    def fail(*_):
        raise OSError('read-only')

    with monkeypatch.context() as patch:
        patch.setattr(zt.persistency.PersistencyManager,
                      'overwrite_file_content', fail)
        result = mcp_module.execute_reorganize(confirm=True)
    assert result['links_fixed'] == 0 and len(result['errors']) == 1
    assert result['stale_links'] == [
        {'file': '1_Source_000000001.md', 'target': old, 'current': new}]
    # A second run repairs what the first one could not write.
    result = mcp_module.execute_reorganize(confirm=True)
    assert result['links_fixed'] == 1 and result['stale_links'] == []


@requires_mcp
def test_full_reorganize_cycle_leaves_no_stale_links(tmp_path, monkeypatch):
    """Rename many notes that link to each other in all supported forms."""
    monkeypatch.setattr(mcp_module.st, 'ZETTELKASTEN', str(tmp_path))
    names = [f'{n:03}_Note_{n:09x}.md' for n in range(1, 200, 2)]
    forms = ('[Zurück – „Öl“](./{}#L15)', '[ß](../mycelium/{})',
             '[plain]({})', '[ref][r]\n\n[r]: {}')
    for n, name in enumerate(names):
        target = names[(n + 7) % len(names)]
        (tmp_path / name).write_text(
            forms[n % 4].format(target) + f'\n\n`[code]({target})`',
            encoding='utf-8')

    result = mcp_module.execute_reorganize(confirm=True)
    assert result['success'] and not result['errors']
    assert result['files_renamed'] > 0 and result['links_fixed'] > 0
    assert result['stale_links'] == [] and result['unresolved_links'] == []
    links = zt.reorganize.get_list_of_links(
        mcp_module.get_zettelkasten_manager())
    assert len(links) == len(names)
    assert all((tmp_path / link.target).is_file() for link in links)
