# Stale link check after reorganization

`reorganize` repairs links but did not confirm the result. Issue #6 asks for
a second full scan so that leftover links do not go unnoticed.

## Acceptance criteria

- After the link corrections, `reorganize` and `execute_reorganize` scan all
  notes on disk again.
- A link is stale when its filename does not exist but its ID belongs to
  exactly one note. Missing and ambiguous IDs stay in `unresolved_links`.
- The CLI prints each stale link and the total. The MCP tool returns them in
  `stale_links` with the source file, old target and current filename.
- The check only reports. It never edits a note.
- A footnote that consists of a single link is repaired like other links.
- `markdown-it-py` stays below version 5, because link discovery wraps rules
  of the parser that a major release may change.

## Affected files

`reorganize.py`, `markdown_links.py`, `cli.py`, `mcp_server.py`, `setup.py`,
`requirements.txt` and `README.rst`.

## Test plan

Cover the label, path and footnote variants from #6, a clean run, a declined
correction in the CLI, a failed write in the MCP tool, and a full cycle over
many notes. Run the full pytest suite.
