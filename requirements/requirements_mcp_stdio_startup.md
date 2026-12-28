# Requirements: MCP server starts after a fresh install and keeps stdout clean

**Component:** MCP server, CLI, persistency
**Type:** Bugfix ([issue 7](https://github.com/rreben/tools4zettelkasten/issues/7))
**Created:** 2026-12-28

## What and why

After a fresh `pip install '.[mcp]'` no MCP client can connect to
`tools4zettelkasten mcp`:

- The extra has no upper bound and installs MCP SDK 2, which renamed `FastMCP`.
  The import fails, and the command reports that MCP is not installed and exits
  with code 0.
- The stdio transport reserves stdout for JSON-RPC, but the CLI prints its
  banner there. Every file rename also prints a `renamed:` line to stdout,
  and `reorganize` prints a line per dangling link, which affects
  `python -m tools4zettelkasten.mcp_server` as well.

## Acceptance criteria

1. The `mcp` extra installs a compatible version 1 SDK (`>=1.28,<2`).
2. The first stdout line of `tools4zettelkasten mcp` is the JSON-RPC response to
   `initialize`; `tools/list` returns the registered tools.
3. Tool calls that rename files or find dangling links write only JSON-RPC messages to stdout.
4. If the SDK is missing or incompatible, the command explains this on stderr
   and exits with a non-zero code.
5. All other commands keep the banner. Rename and link messages remain visible in the
   terminal, on stderr.
6. A missing directory does not stop the `mcp` command; a warning is logged, as
   with `python -m tools4zettelkasten.mcp_server`.

## Out of scope

Migration to MCP SDK 2. It runs synchronous tools in worker threads, so tools
that rename files need a lock first.

## Affected files

- `setup.py`: version range of the `mcp` extra
- `tools4zettelkasten/cli.py`: no banner for `mcp`, error handling
- `tools4zettelkasten/persistency.py`: rename message to stderr
- `tools4zettelkasten/reorganize.py`: dangling link message to stderr
- `README.rst`: MCP server section
- `tests/test_mcp_stdio.py` (new)
- `tests/test_persistency.py`: do not depend on the file system's listing order

## Test plan

- Start the server as a subprocess through both entry points, send
  `initialize`, `tools/list` and a `stage_file` call, and parse every stdout
  line as JSON.
- Simulate an incompatible SDK: non-zero exit code, message on stderr, empty
  stdout.
- `settings` still prints the banner.
- Full suite (`pytest tests/ -v`) stays green.
