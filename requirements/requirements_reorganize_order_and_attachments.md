# Requirements: Numeric order and attachments in reorganize

## What and why

`reorganize` had two defects that could damage a Zettelkasten:

1. **Wrong order.** The padding used for sorting was derived from the count of
   sibling notes, not from their numbers. Siblings `1, 2, 9, 10` were
   therefore renumbered in the order `1, 10, 2, 9`.
2. **Renamed attachments.** Every file was treated as a note. An attachment
   such as `bild.png` was renamed to `bild._<ID>.md`. Attachments also took up
   numbers in the hierarchy.

## Acceptance criteria

- Siblings are ordered by the value of their leading number, then by suffix
  (`8, 8a, 9, 10`), on every level, with or without leading zeros.
- The width of the new numbers still follows from the count of siblings.
- Files without the extension `.md` never get an ID or an ordering, are never
  renamed by `reorganize`, and do not influence the numbering of notes.
- As a consequence of sharing the same hierarchy, the web UI list, the note
  navigation and the structure links of the graph contain Markdown files only.

## Affected files

- `tools4zettelkasten/reorganize.py`: `corrections_elements`,
  `attach_missing_ids`, `attach_missing_orderings`, `generate_tokenized_list`
- `README.rst`

The CLI and the MCP tools use these functions and need no change.

## Test plan

- `tests/test_reorganize.py`: order of keys, order across two levels, and
  attachments in all three functions
- `tests/test_mcp_server.py`: preview and execution on a temporary directory
  with notes and attachments, comparing names and contents
