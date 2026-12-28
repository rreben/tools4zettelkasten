# Markdown link correction during reorganization

After renaming notes, `reorganize` must repair local links by the stable
nine-character Zettel ID. See #6.

## Acceptance criteria

- A link to a renamed note keeps its label, relative directory, optional
  title, query and fragment. Accept Unicode labels, nested brackets,
  percent escapes and destinations without the optional `.md` suffix.
- Only change the destination of a Markdown link. Leave examples in code,
  images and external URLs alone, even if their text also occurs in prose.
- If an ID is missing or resolves to multiple files, report the problem and
  leave the destination intact. Report unsupported Wiki links explicitly.
- The CLI and MCP tools use the same corrections. A second scan of a
  successfully repaired collection finds no more corrections.

## Scope and tests

Share Markdown discovery and correction planning in `reorganize` and apply
the planned edits in `cli` and `mcp_server`. Document the behavior in the
README. Exercise discovery, diagnostics, preview and execution on temporary
notes, including a complete rename and a second scan. Run the full pytest
suite with the MCP extra.
