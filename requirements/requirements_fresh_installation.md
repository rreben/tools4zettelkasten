# Requirements: A fresh installation works

**Component:** Packaging, Docker image, settings, web UI
**Type:** Bugfix
**Created:** 2026-12-28

## What and why

In an empty environment the tools do not work as documented:

- `pip install .` does not install `pymdown-extensions`, so every note view
  answers with HTTP 500.
- The installed package lacks the templates and static files, so all pages of
  the web UI answer with HTTP 500.
- The installed package also ships `tests` as a top-level package.
- `requirements.txt` lacks `python-dotenv`, so nothing starts, including the
  Docker image. The pinned `pyfiglet` also needs `pkg_resources`, which is
  missing in environments without `setuptools`.
- The Docker image only prints the help text instead of starting the web UI,
  exposes the wrong port and lacks Graphviz.
- `flask_views.py` imports `ast.Str`, which was removed in Python 3.14.
- An installed package does not find a `.env` file in the working directory.

## Acceptance criteria

1. After `pip install .` in an empty environment, the command line, the start
   page and the note view work.
2. The same holds for `pip install -r requirements.txt` in a clone, with
   Python 3.9 to 3.13. The pinned Flask version does not support Python 3.14.
3. `docker build` succeeds, and the documented `docker run` command serves the
   web UI, including the graph view, on port 5001.
4. The Docker image contains no `.env` file and does not run the Flask debugger.
5. A `.env` file next to the package is used as before. If there is none, the
   working directory and its parents are searched.

## Out of scope

- MCP and RAG dependencies in the Docker image
- Running the test suite automatically for pull requests (separate change)

## Affected files

- `setup.py`, `MANIFEST.in`, `requirements.txt`, `dev_requirements.txt`
- `Dockerfile`, `.dockerignore` (new)
- `.github/workflows/docker.yml` (new)
- `tools4zettelkasten/flask_views.py`, `tools4zettelkasten/settings.py`
- `README.rst`
- `tests/test_packaging.py` (new)

## Test plan

- Automated: imported distributions are declared, `requirements.txt` and
  `setup.py` name the same distributions, the built package contains all data
  files, and `.env` is found in the documented order.
- GitHub workflow: build the Docker image, start it with a sample note, and
  request the start page, the note view and the graph view.
- Manual: install into empty environments and request the pages of the web UI.
- Full suite (`pytest tests/ -v`) stays green.
