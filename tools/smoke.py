"""Exercise the single installed distribution through its native provider."""

import subprocess
import sys
import tempfile
from importlib.metadata import distributions, metadata, version
from pathlib import Path

from gyldan_core.validation import value
from gyldan_shared import Catalog

from gyldan import ObjectHandle, concept, concept_property, instance_id


@concept
class Task:
    rank: int = concept_property(validator=value >= 0)


def archive(executable, *arguments):
    result = subprocess.run([executable, *map(str, arguments)], capture_output=True)
    if result.returncode not in (0, 3):
        raise RuntimeError(result.stderr.decode(errors="replace"))


def main(expected_version):
    installed = {
        item.metadata["Name"]
        for item in distributions()
        if item.metadata["Name"].startswith("gyldan")
    }
    assert installed == {"gyldan"}
    assert version("gyldan") == expected_version
    package_metadata = metadata("gyldan")
    readme = Path(__file__).resolve().parents[1] / "README.md"
    assert package_metadata["Description"] == readme.read_text(encoding="utf-8")
    assert package_metadata["Description-Content-Type"] == "text/markdown"
    assert (
        "Documentation, https://owebeeone.github.io/gyldan/"
        in package_metadata.get_all("Project-URL")
    )
    suffix = ".exe" if sys.platform == "win32" else ""
    for command in ("gyldan-shared", "gyldan-journal-upgrade", "cowar"):
        launcher = Path(sys.executable).with_name(command + suffix)
        subprocess.run([str(launcher), "--help"], check=True, capture_output=True)
    with tempfile.TemporaryDirectory(prefix="gyldan-smoke-") as temporary:
        root = Path(temporary)
        executable = Path(sys.executable).with_name("cowar" + suffix)
        source, packed, restored = root / "catalog", root / "catalog.cowar", root / "restored"
        catalog = Catalog(source)
        with catalog.create("wheelcheck") as database:
            identity = database.database_id()
            handle = ObjectHandle(database.get_handle("main"))
            with handle.transaction():
                handle.define(Task)
            before = handle.get_version()
            with handle.transaction():
                handle.define(Task)
            assert handle.get_version() == before
            with handle.transaction():
                task = handle.create("Task", rank=1)
                record = instance_id(task)
                busy = subprocess.run([executable, "-cf", packed, source], capture_output=True)
                assert busy.returncode == 2 and b"Gyldan unit writer lock" in busy.stderr, busy.stderr
                assert not packed.exists()
            assert task.rank == 1
        archive(executable, "-cf", packed, source)
        archive(executable, "--verify", "-f", packed)
        archive(executable, "-xf", packed, restored)
        with Catalog(restored).open(database_id=identity, read_only=True) as recovered:
            assert ObjectHandle(recovered.get_handle("main")).get(record).rank == 1


if __name__ == "__main__":
    main(sys.argv[1])
