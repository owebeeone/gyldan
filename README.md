# Gyldan

The public release repository for GyldanDB.

The release workflow builds and tests the `gyldan` Python wheels from pinned
component revisions. This repository contains the release inputs, packaging
code, and user documentation. The component repositories own the implementation.

## User documentation

The [Gyldan documentation site](https://owebeeone.github.io/gyldan/) covers
installation, concepts, objects, transactions and history. It includes a runnable
example and command-line workflows. You can also read the
[user guide in this repository](docs/index.md).

## COWAR

Starting with Alpha 9 (`0.0.0a9`), installing the `gyldan` wheel also installs
the native `cowar` command (`cowar.exe` on Windows). COWAR creates, verifies,
and restores self-contained archives of directories, including GyldanDB
catalogs. It uses copy-on-write cloning where the filesystem and files support
it and copies bytes for other operations.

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
