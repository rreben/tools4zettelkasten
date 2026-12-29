==================
tools4zettelkasten
==================

This project provides tools to setup a digital Zettelkasten System based on
simple interlinked markdown files. It supports managing an alphanumeric
ordering of your Zettel-files (reordering of "Folgezettel") and analyse and
display the structure of your Zettelkasten.

.. start_marker_what_is_a_zettelkasten_do_not_remove

What is a Zettelkasten?
=======================
A Zettelkasten is a structured collection of notes. The Zettelkasten is a tool
to approach complex ideas and concepts. It serves to support and structure
one's thinking about essential topics. Thus the note box can help to formulate
and publish own thoughts.

Zettel is the German word for a small piece of paper, and Kasten means box. So
a Zettelkasten is a box full of small pieces of paper. Therefore a Zettelkasten
is often referred to as a slip box.

The idea of a slip box goes back to Niklas Luhmann (1927-1998) [1]. An
exceptionally productive sociologist measured by his publications. Söhnke
Ahrens explained Luhmann's approach in his book “Das Zettelkasten-Prinzip” [2]
and contributed significantly to popularizing the concept. The book was
translated into English under “How to take smart notes.“ Through this title,
one can find numerous explanations of the methodology on the Internet.

How to set up a digital Zettelkasten?
=====================================

To use the system, you don't need any special software. Any Editor (e.g.
VSCode, Atom, Vim, etc.) capable of editing Markdown can be used.

Every slip (zettel)  is a simple markdown file. These markdown files might
contain images or mathematical formulas.

Using the Zettelkasten is 95% about how to write notes and how to name them.
Just 5% is about organizing these notes with ``tools4zettelkasten``. Please
refer to my "step by step guide" on how to setup a Zettelkasten.
https://www.mycelium-of-knowledge.org/building-your-thought-garden-a-step-by-step-guide-to-setting-up-and-using-a-zettelkasten/

.. end_marker_what_is_a_zettelkasten_do_not_remove

.. start_marker_how_to_use_tools4zettelkasten_do_not_remove

How to use ``tools4zettelkasten``?
==================================

Start ``tools4zettelkasten``
----------------------------
The Zettelkasten tools provide a set of tools to manipulate the markdown files
to significantly improve the handling of a big number of zettel / markdown
files. With Zettelkasten you can effortlessly change the hierachy as well as
the interlinks of your Zettelkasten.

.. code-block:: sh

    python -m tools4zettelkasten

Will open a help page with all available commands. You can get further
information about a command (e.g. for the command ``stage``) by typing:

.. code-block:: sh

    python -m tools4zettelkasten stage --help

The Zettelkasten shows the zettel files as html and provides a simple
webeserver to do so. It uses flask, a markdown to html converter and bootstrap
to do so in a responsive GUI.

Features of ``tools4zettelkasten``
----------------------------------

``tools4zettelkasten`` provides a set of tools to manipulate the markdown files
to significantly improve the handling of a big number of zettel / markdown
files. With Zettelkasten you can effortlessly change the hierachy as well as
the interlinks of your Zettelkasten.

With the ``stage`` command you can rename all Zettel / Markdown files in the
input directory, so that they conform to the naming convention. (have a look at
my
https://www.mycelium-of-knowledge.org/step-by-step-instructions-for-setup-and-use-of-the-zettelkasten/
for more information on how and why (!) you should name the files accodring to
the naming convention). The name will be formed from the title in the markdown
file (e.g. ``title`` in ``# title``).

With the ``reorganize`` command you can change the alphanumeric numbering of
the Zettel / Markdown files in your Zettelkasten directory.

Suppose you have a Zettelkasten with the following files:

.. code-block:: sh

    ...
    01_12_Quality_of_notes_eccb21483.md
    01_12a_How_to_integrate_notes_into_the_note_box_e0d27e3ad.md
    01_12a_1_Integration_of_fleeting_notes_97a19382a.md
    01_12a_2_Integration_of_literature_notes_ec83f31a2.md
    01_12b_Working_with_alphanumeric_Ordering_en036a6bd.md
    01_13_How_to_revisit_notes_a161a7e7c.md
    ...

The after using the ``reorganize`` command, the files will be renamed as
follows:

.. code-block:: sh

    ...
    01_12_Quality_of_notes_eccb21483.md
    01_13_How_to_integrate_notes_into_the_fleeting_box_e0d27e3ad.md
    01_13_1_Integration_of_fleeting_notes_97a19382a.md
    01_13_2_Integration_of_literature_notes_ec83f31a2.md
    01_14_Working_with_alphanumeric_Ordering_en036a6bd.md
    01_15_How_to_revisit_notes_a161a7e7c.md
    ...

This way you will always have a clean alphanumeric numbering of the Zettel /
Markdown files. Numbers are compared by value, so ``9`` comes before ``10``
even without leading zeros. If several notes share the same number, they get
consecutive numbers in alphabetical order, and the first one keeps the notes
below that number. Only Markdown files are treated as notes: other
files in the directory, such as images or PDFs, are neither renamed nor listed
as notes in the web UI.

After renaming, ``reorganize`` uses the nine-character ID to repair local
Markdown links. For example, ``[Zurück](./old_e0d27e3ad.md#L15)`` keeps its
label, relative directory and line reference when the filename changes.
Queries and link titles are preserved too. A destination without ``.md``
gets the full filename. Reference links are repaired at their definition.

External links, images and code examples stay unchanged. The CLI warns
when an ID is missing, malformed or ambiguous, a reference definition
also serves an image, or a note uses Wiki syntax such as ``[[note|label]]``.
Check these links manually. The MCP tools ``preview_reorganize`` and
``execute_reorganize`` return these cases in ``unresolved_links`` with the
source file, target and reason.

Finally, ``reorganize`` scans all notes again and lists every link that
still uses an old filename although its ID belongs to exactly one note.
This can happen when you decline the link corrections or a file cannot be
written. ``execute_reorganize`` returns these links in ``stale_links``;
the list is empty after a complete run.

Collection: export an excerpt as PDF or Markdown
------------------------------------------------

The web UI (``start``) lets you collect notes and export them as one document.
This turns a train of thoughts into something you can read away from the
screen or process further.

How it works:

* In the note list, every row has a ``+ Collection`` button. Notes that have
  descendants additionally offer ``+ Subtree``, which adds the note together
  with all of its descendants in hierarchical order.
* While reading a note you can add it with the ``+ Sammlung`` button in the
  footer, or with the keyboard shortcut ``S``. ``C`` opens the collection.
* The collection page (``/collection``) shows the collected notes. You can
  move each note up or down, remove it, or clear the whole collection.
* The export options are: a title page, a table of contents, a page break per
  note, the filename of each note as a source reference, and demoting all
  headings by one level.
* ``Print / Save as PDF`` opens a print view containing all collected notes.
  Use the browser's print dialog and choose "Save as PDF". Formulas (MathJax),
  syntax highlighting and images are rendered exactly as in the web UI. Links
  between notes that are both part of the collection become links inside the
  document.
* ``Download Markdown`` returns the markdown sources of the collected notes as
  a single file, for further processing with Pandoc, Word or a blog engine.

The collection is stored in your browser (``localStorage``). It survives a
restart of the server, is not shared between browsers, and needs no write
access to the Zettelkasten, so the export also works in read-only mode.

.. end_marker_how_to_use_tools4zettelkasten_do_not_remove

MCP server: use your Zettelkasten from an AI client
===================================================

``tools4zettelkasten`` can run as an MCP (Model Context Protocol) server, so
that clients such as Claude can search, stage and reorganize your notes.

The MCP dependency is optional and requires Python 3.10 or newer. Install it
from the project directory with:

.. code-block:: sh

    pip install '.[mcp]'

This installs version 1 of the MCP SDK (``mcp>=1.28,<2``). Version 2 renamed
the interfaces the server uses and is not supported yet.

Configure your client to start the server with:

.. code-block:: sh

    tools4zettelkasten mcp

The server talks to the client via stdin and stdout. Therefore this command
prints no banner, and all messages for humans go to stderr. If a configured
directory does not exist, the server logs a warning and starts anyway.

RAG: Chat with your Zettelkasten
=================================

``tools4zettelkasten`` includes a RAG (Retrieval-Augmented Generation) feature
that lets you ask questions about your Zettelkasten and get answers grounded in
your own notes. It uses a local vector database (ChromaDB) for semantic search
and the OpenAI API (GPT) for generating answers.

Installation
------------

RAG dependencies are optional. Install them with:

.. code-block:: sh

    pip install 'tools4zettelkasten[rag]'

This installs ``chromadb``, ``sentence-transformers``, and ``openai``. All
existing features work without these dependencies.

Vectorizing your Zettelkasten
-----------------------------

Before you can chat, you need to build a vector database from your notes:

.. code-block:: sh

    python -m tools4zettelkasten vectorize

This performs an incremental sync: new notes are added, changed notes are
re-embedded, and deleted notes are removed. You can run this command after
every editing session to keep the vector database up to date.

.. code-block:: sh

    Syncing vector database...
      Added:     3 zettel
      Updated:   1 zettel
      Deleted:   0 zettel
      Unchanged: 142 zettel
      Metadata:  12 zettel updated (ordering/filename changes)
    Done. 146 zettel in vector database.

After ``reorganize``, sync can update metadata alone when the normalized
note text is unchanged. It normalizes recognized Markdown link targets
to their stable Zettel IDs before comparing content.

Additional options:

- ``--stats``: Show vector database statistics without syncing

Resetting the vector database
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If the vector database gets out of sync, or if you change the embedding model,
you can reset and rebuild it from scratch:

.. code-block:: sh

    python -m tools4zettelkasten vectorize --full

This deletes the entire vector database and re-embeds all notes. It is useful
when:

- You switched to a different embedding model (``EMBEDDING_MODEL``)
- The database appears corrupted or inconsistent
- You want a clean start after major changes to your Zettelkasten

Chat via CLI
------------

Set your OpenAI API key in the ``.env`` file or as an environment variable:

.. code-block:: sh

    export OPENAI_API_KEY=sk-...

Then start an interactive chat session:

.. code-block:: sh

    python -m tools4zettelkasten chat

For each question, the system retrieves the most relevant notes via semantic
search, sends them as context to the LLM, and displays the answer with source
references. The chat supports multi-turn conversations -- follow-up questions
take the previous context into account.

.. code-block:: sh

    Zettelkasten Chat (type 'quit' to exit)

    You: What are the key principles for writing Zettelkasten notes?

    Zettelkasten: Based on your notes, the key principles are:
    1. Permanence: Notes should remain understandable years later.
    2. Atomicity: One idea per note.
    3. Autonomous formulation: Rephrase in your own words.

    Quellen:
      [01_005] Schritt fuer Schritt Anleitung (1b6058a3a)
      [01_008] How to integrate notes (e0d27e3ad)

    You: quit
    Goodbye!

Options:

- ``--top-k N``: Number of notes to retrieve per question (default: 5)

Chat via Flask Web UI
---------------------

The Flask web server also provides a chat interface at ``/chat``. Start the
server with:

.. code-block:: sh

    python -m tools4zettelkasten start

Then open http://localhost:5001/chat in your browser. Source notes are shown as
clickable links that navigate directly to the note view.

RAG Configuration
-----------------

All RAG settings can be configured in the ``.env`` file:

- ``CHROMA_DB_PATH``: Path to the ChromaDB storage directory
  (default: ``~/.tools4zettelkasten/chroma_db``)
- ``EMBEDDING_MODEL``: Sentence-transformers model for local embeddings
  (default: ``paraphrase-multilingual-MiniLM-L12-v2``)
- ``RAG_TOP_K``: Number of notes to retrieve per query (default: ``5``)
- ``LLM_MODEL``: OpenAI model for answer generation (default: ``gpt-4o``)
- ``OPENAI_API_KEY``: Your OpenAI API key (required for chat)

The embedding model runs locally and supports multiple languages (German and
English). It is downloaded automatically on first use.

.. start_marker_how_to_set_up_tools4zettelkasten_do_not_remove

How to setup the tools4zettelkasten?
====================================

Right now ``tools4zettelkasten`` is still in alpha mode. You need to download
or clone the repo. Python 3.9 or newer is required. Install the package with
its dependencies from the project directory, preferably in a virtual
environment:

.. code-block:: sh

    python -m venv venv
    source venv/bin/activate
    pip install .

Use ``pip install -e .`` instead if you want to change the code. You can then
start the scripts via the command line:

.. code-block:: sh

    python -m tools4zettelkasten

See https://rreben.github.io/tools4zettelkasten/ for further information.

The graph visualization (the Flask ``/svggraph`` view) renders through
Graphviz, which requires the system ``dot`` binary in addition to the
``graphviz`` Python package. Install it with your system package manager, e.g.
on macOS:

.. code-block:: sh

    brew install graphviz

On Debian/Ubuntu use ``sudo apt-get install graphviz``. Without it, all other
features work, but the graph view (and its tests) are unavailable.

I am planning to publish ``tools4zettelkasten`` as a package on PyPI. So you
can install it via pip.

First of all you have to tell ``tools4zettelkasten`` where to find the
directory of your zettelkasten.

You could use the following directory structure: We store the Markdown files in
a simple folder with the following directory structure:

.. code-block:: sh

    ├── input/
    │   └── images/
    └── mycelium/
        └── images/

Any other directory structure is possible, but you need to have the images in
the ``images/`` directory, if you want to use the flask server.

Configuration via ``.env`` file
-------------------------------

``tools4zettelkasten`` uses a ``.env`` file in the project root as the single
source of configuration. If there is none, the working directory and its parent
directories are searched for a ``.env`` file. Copy the provided example and
adjust it to your setup:

.. code-block:: sh

    cp .env.example .env

Then edit ``.env`` with your paths:

.. code-block:: sh

    ZETTELKASTEN=/Users/me/Documents/zettelkasten/mycelium/
    ZETTELKASTEN_INPUT=/Users/me/Documents/zettelkasten/input/
    ZETTELKASTEN_IMAGES=/Users/me/Documents/zettelkasten/mycelium/images

    # RAG settings
    CHROMA_DB_PATH=~/.tools4zettelkasten/chroma_db
    EMBEDDING_MODEL=paraphrase-multilingual-MiniLM-L12-v2
    RAG_TOP_K=5
    LLM_MODEL=gpt-4o

    # OpenAI API key (required for chat command)
    # OPENAI_API_KEY=sk-...

The ``.env`` file is listed in ``.gitignore`` and will not be committed to the
repository.

Environment variables override ``.env`` values. This is useful for temporary
overrides or CI environments:

.. code-block:: sh

    ZETTELKASTEN=/tmp tools4zettelkasten settings

Use the ``settings`` command to show the current configuration and verify which
environment variables are set:

.. code-block:: sh

    python -m tools4zettelkasten settings

.. end_marker_how_to_set_up_tools4zettelkasten_do_not_remove

How to use the tools4zettelkasten with Docker?
==============================================

A docker image can be built with the following command:

.. code-block:: sh

    docker build -t tools4zettelkasten .

The image contains the command line, the web UI and Graphviz for the graph
view. The optional MCP and RAG dependencies are not included. A local ``.env``
file is not copied into the image.

The web UI is started with the following command. It expects the directory
structure shown above (``input/``, ``mycelium/`` and ``mycelium/images/``) in
the mounted directory:

.. code-block:: sh

    docker run -it --rm -p 127.0.0.1:5001:5001 -v $(pwd)/../zettelkasten:/app/zettelkasten tools4zettelkasten

The web UI can be accessed via http://localhost:5001. It has no login, so keep
the port bound to ``127.0.0.1`` as shown. Add ``-e READ_ONLY=true`` to disable
editing.

To use the command line, start a shell in the container:

.. code-block:: sh

    docker run -it --rm -v $(pwd)/../zettelkasten:/app/zettelkasten tools4zettelkasten bash

and run the commands there:

.. code-block:: sh

    python -m tools4zettelkasten stage

Running the web UI on a server (read-only)
==========================================

The web UI can also run on a server, e.g. to browse a mirrored Zettelkasten
from a phone or tablet. Two settings in ``.env`` (or the environment) support
this:

- ``READ_ONLY=true``: disables editing. The Edit button stays visible but is
  greyed out, the ``E`` shortcut is inactive, and ``/edit/<file>`` returns
  HTTP 403. Use this whenever the Zettelkasten on the server is only a
  read-only copy (e.g. a one-way sync), where edits would fail or be
  overwritten by the next sync.
- ``FLASK_SECRET_KEY``: a stable secret key for sessions and CSRF tokens. Set
  it when running behind a WSGI server with several workers; locally it can
  stay unset (a random key is generated per process).

Do not use the ``start`` command on a server: it runs the Flask development
server in debug mode. Use a WSGI server instead:

.. code-block:: sh

    pip install gunicorn
    READ_ONLY=true FLASK_SECRET_KEY=... \
        gunicorn --bind 127.0.0.1:5001 --workers 2 \
        tools4zettelkasten.flask_views:app

Keep the port bound to localhost and expose it through an authenticated
channel (e.g. ``tailscale serve`` within a private tailnet).

How to contribute?
==================

See https://rreben.github.io/tools4zettelkasten/ for more information on how to
build and use this project.

GitHub Actions runs the test suite for every pull request and every push to
``master``. It installs the package from scratch on several Python versions and
tests that installed copy, including the start of the MCP server. One of the
runs installs Graphviz and all optional dependencies. To run the suite locally:

.. code-block:: sh

    pip install '.[mcp]' pytest
    python -m pytest tests/ -v

Tests for optional features are skipped if their dependencies are missing. For
the complete suite install ``'.[mcp,rag]'`` and Graphviz.

See https://www.mycelium-of-knowledge.org/ for a discussion of the project.

The documentation can also be found at
https://tools4zettelkasten.readthedocs.io/en/latest/
