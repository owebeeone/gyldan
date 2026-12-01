# Gyldan

Gyldan is a file-backed, versioned object database with a typed Python API.
It keeps a history of committed changes, so you can read objects as they were
at an earlier commit.

Define the types of objects your application stores as **concepts**, then create
and edit records as Python objects. Use a transaction to commit related edits
together.

Create a database overlay to inherit data from a parent and commit edits
independently. When the edits are ready, merge all changes or selected
properties back into the parent.

## Quick start

With Gyldan installed, run these two examples in order in the same Python
session or script, from a fresh working directory. [Installation guide](docs/installation.md)

Define a concept, then add two records in one transaction. Each transaction
commits when its `with` block exits successfully.

```python
from gyldan import ObjectHandle, concept, instance_id, query
from gyldan_shared import Catalog


@concept
class Book:
    title: str
    pages: int


catalog = Catalog("./library-data")
with catalog.create("library") as database:
    objects = ObjectHandle(database.get_handle("main"))
    with objects.transaction():
        objects.define(Book)
    with objects.transaction():
        dune = objects.create("Book", title="Dune", pages=412)
        objects.create("Book", title="The Hobbit", pages=310)
    dune_id = instance_id(dune)
```

Reopen the database, commit an update, then query the current data and read the
same object at its earlier version.

```python
with catalog.open(name="library") as database:
    objects = ObjectHandle(database.get_handle("main"))
    before = objects.get_version()
    with objects.transaction():
        objects.get(dune_id).pages = 500

    books = query(objects.get_class("Book"))
    long_books = books.where(books.pages >= 300).order_by(books.pages.desc())
    print([(book.title, book.pages) for book in long_books])
    # [('Dune', 500), ('The Hobbit', 310)]
    print(objects.at(before).get(dune_id).pages)  # 412
```

## What you can do

- **Model your data.** Declare typed properties, references, lists and maps, with
  defaults and validation where needed. [Concepts and objects](docs/concepts-and-objects.md)
- **Commit and inspect changes.** Group related edits, roll back, and read
  records at earlier committed versions. [Transactions and history](docs/transactions-and-history.md)
- **Read and write concurrently.** Multiple readers can see committed data
  while a writer prepares changes. Each layer allows one active writer, so
  different overlays can write independently. Use separate handles for
  concurrent Python work. [Storage and recovery](docs/storage-and-recovery.md#segments-hold-the-working-state)
- **Query objects.** Filter and sort results in the main database, an overlay,
  or a historical version. Add conditions on references or collection entries. [Queries](docs/queries.md)
- **Watch live queries.** Subscribe to a graph selection for an initial
  snapshot and updates when its results change. Resume from a saved checkpoint.
  [Runnable live query example](docs/graph-queries-and-watches.md#watch-save-a-checkpoint-and-resume)
- **Choose how overlays inherit data.** An overlay can keep a fixed parent
  version or pick up new parent commits between transactions. The Python API
  creates overlays as child handles. [Handles and overlays](docs/handles-and-overlays.md)
- **Evolve concepts.** Add properties and defaults or check and apply a schema
  migration when stored values need to change. [Schema migrations](docs/schema-migrations.md)

## User documentation

The full guide includes runnable examples and command-line workflows.
[Documentation site](https://owebeeone.github.io/gyldan/) · [User guide in this repository](docs/index.md)

## COWAR

Installing the `gyldan` wheel also installs the native `cowar` command
(`cowar.exe` on Windows). COWAR creates, verifies, and restores self-contained
directory archives, including Gyldan catalogs. It uses copy-on-write cloning
where the filesystem and files support it and copies bytes for other operations.

Run `cowar --help` in the Python environment where you installed Gyldan. See
the [command-line guide](docs/command-line.md#archive-a-directory-with-cowar)
for examples and filesystem details.

## Build the user documentation

To build the documentation locally, run these commands from the release
repository root with a Python virtual environment active.

```sh
python -m pip install -r requirements-docs.txt
python -m mkdocs build --strict
```

To preview the site, run the following command and open the local address it
prints. Press Ctrl+C to stop the server.

```sh
python -m mkdocs serve
```

## Python release builds

This repository contains the source pins, wheel build tools, and documentation
for the Gyldan distribution.

Prepare release tags with Gearu. See [Release Process](RELEASE.md) for the
Gyldan commands. The **Build and publish Gyldan** workflow uses the component
commits in `sources.lock.json` and builds one CPython 3.12 stable ABI wheel
per platform.

The five builds cover Windows AMD64, macOS 26 Intel and Apple Silicon, Linux
AMD64, and Linux ARM64 for 64-bit Raspberry Pi OS. Each job installs and tests
its wheel on standard CPython 3.12 through 3.15. The full suite runs on 3.12
and 3.15, with smoke tests on 3.13 and 3.14.
The AMD64 Linux wheels target manylinux 2.28. The ARM64 wheels target
manylinux 2.34 and are built and tested on GitHub's ARM Linux runner.

A release tag matches the version Gearu records in `release.toml`. Pushing
the tag starts the wheel checks and PyPI publication. The workflow then creates
the GitHub release with the wheels and checksums. A manual run produces build
artifacts and defaults to the version in `release.toml`.

The workflow reads the private components using the `GYLDAN_SOURCE_KEYS`
Actions secret and uses `GYLDAN_COWAR_SOURCE_KEY` for COWAR. Each key is a
read-only GitHub deploy key for one pinned repo.
PyPI publishing uses the `publish.yml` Trusted Publisher and the `pypi` Actions
environment.
