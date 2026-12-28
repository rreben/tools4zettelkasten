# Requirements: Duplicate orderings in reorganize

## What and why

If two notes shared one ordering, e.g. `02_B_<ID>.md` and `02_C_<ID>.md`,
`reorganize` left both unchanged and gave the notes below that ordering broken
names such as `2_02_C_<ID>.md_02_B_<ID>.md_1_D_<ID>.md`. Several notes without
any ordering were skipped in the same way, which left a gap in the numbering.

## Acceptance criteria

- Notes that share an ordering become consecutive siblings, sorted by filename.
  This holds on every level and also for notes without an ordering.
- Notes below a shared ordering stay below the first of these notes. The
  original parent cannot be derived from the filenames.
- The numbers on each level are consecutive, and their width follows from the
  number of siblings including duplicates.
- Without duplicates the result does not change.
- No rename overwrites a file that is still waiting to be renamed, even if
  copies of a note share title and ID.
- Links follow the renamed notes. Attachments in subdirectories are untouched.

## Affected files

- `tools4zettelkasten/reorganize.py`: `generate_tree`,
  `create_rename_commands`
- `README.rst`

The list in the web UI uses the same tree and now shows these notes as well.

## Test plan

- `tests/test_reorganize.py`: duplicates on two levels, width of the numbers,
  notes without ordering, and the order of the rename commands
- `tests/test_mcp_server.py`: execution on a temporary directory with links
  and an attachment in a subdirectory
