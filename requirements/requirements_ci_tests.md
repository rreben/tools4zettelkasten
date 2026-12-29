# Requirements: Automated tests for pull requests

**Component:** GitHub Actions, test suite
**Type:** Infrastructure
**Created:** 2026-12-28

## What and why

The test suite only ran by hand, in environments that already had the
dependencies. Broken fresh installations went unnoticed: a package missing from
`setup.py`, an MCP SDK that no longer fits, or templates missing from the built
package. Pull requests also come from outside contributors, so they need a check
that does not depend on the author's machine.

## Acceptance criteria

1. The workflow runs for every pull request and every push to `master`.
2. Each run installs the package from scratch with `pip install` and runs the
   suite twice: in the source checkout, and against the installed copy outside
   of it. Tests that inspect files of the checkout only run in the first step.
3. Python 3.9 (without MCP, whose SDK needs 3.10), 3.10, 3.12 and 3.14 are
   covered.
4. The MCP server is started and answers through stdio (`tests/test_mcp_stdio.py`).
5. The Python 3.12 run installs Graphviz and the MCP and RAG extras, so no test
   is skipped there. A dependency that cannot be imported fails the run instead
   of skipping tests.
6. Pull requests from forks get a read-only token and no secrets. Third-party
   actions are pinned to a commit.

## Out of scope

- Fixing the installation itself. The workflow reports these errors and does not
  hide them.
- Building the Docker image, linting, releases.

## Affected files

- `.github/workflows/tests.yml` (new)
- `tests/test_mcp_server.py`: read the source of the imported package, and do not
  rely on an implicit event loop, which Python 3.14 removed
- `README.rst`: how to run the tests

## Test plan

- The workflow is its own test: it runs on the pull request that adds it.
- Against a package with a missing dependency or missing templates the run fails.
- Full suite (`pytest tests/ -v`) in the source checkout shows no new failures.
