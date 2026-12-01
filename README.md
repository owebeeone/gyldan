# Gyldan

The public release repository for GyldanDB.

Each release will build and test pinned revisions of the component repositories
to produce the C++ SDK, the `gyldan` Python wheels, and matching product
documentation.

This repository is the home for release inputs, packaging code, and the
documentation publishing workflow. The component repositories own the
implementation that goes into each release.

## User documentation

The [Gyldan documentation site](https://owebeeone.github.io/gyldan/) covers
installation, concepts, objects, transactions and history. It includes a runnable
example and command-line workflows. Wheels built from this revision install the
native `cowar` directory archiver alongside the database commands. You can also read the
[user guide in this repository](https://github.com/owebeeone/gyldan/blob/main/docs/index.md).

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
Actions secret. Each key is a read-only GitHub deploy key for one pinned repo.
PyPI publishing uses the `publish.yml` Trusted Publisher and the `pypi` Actions
environment.
