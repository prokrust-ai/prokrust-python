"""Build and verify a protected release. This script has no upload credentials."""

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

PROJECT = "prokrust"


def version_for(tag: str) -> str:
    number = r"(?:0|[1-9][0-9]*)"
    match = re.fullmatch(
        rf"v({number}\.{number}\.{number})(?:-rc\.([1-9][0-9]*))?", tag
    )
    if not match:
        raise ValueError("Expected vMAJOR.MINOR.PATCH or vMAJOR.MINOR.PATCH-rc.N")
    base, rc = match.groups()
    return base + (f"rc{rc}" if rc else "")


def prepare(version: str) -> None:
    path = Path("pyproject.toml")
    original = path.read_text()
    updated, count = re.subn(
        r'^version = "[^"]+"$', f'version = "{version}"', original, flags=re.MULTILINE
    )
    project = tomllib.loads(updated)["project"]
    if count != 1 or project["version"] != version or project["name"] != PROJECT:
        raise ValueError("Unexpected package metadata")
    path.write_text(updated)


def consumer(version: str, spec: str) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, "-m", "venv", tmp], check=True)
        python = str(Path(tmp) / "bin/python")
        subprocess.run(
            [
                python,
                "-I",
                "-m",
                "pip",
                "install",
                "--no-cache-dir",
                "--index-url",
                "https://pypi.org/simple",
                spec,
            ],
            cwd=tmp,
            check=True,
        )
        subprocess.run(
            [
                python,
                "-I",
                "-c",
                "from importlib.metadata import version; "
                "from prokrust import AsyncClient, Client, Resource, models; "
                f"assert version('prokrust') == '{version}'; "
                "spec = models.SyntheticConnectionSpec(seed=1, partitions=2, rows_per_partition=3); "
                "assert spec.model_dump(exclude_unset=True)['rowsPerPartition'] == 3; "
                "assert Resource(name='demo').name == 'demo'",
            ],
            cwd=tmp,
            check=True,
        )


def published(version: str) -> dict[str, str]:
    try:
        with urlopen(
            f"https://pypi.org/pypi/{PROJECT}/{version}/json", timeout=20
        ) as response:
            data = json.load(response)
    except HTTPError as exc:
        if exc.code == 404:
            return {}
        raise
    if data["info"]["name"] != PROJECT or data["info"]["version"] != version:
        raise ValueError("Unexpected PyPI release identity")
    if any(item["yanked"] for item in data["urls"]):
        raise ValueError("Refusing to resume a yanked release")
    return {item["filename"]: item["digests"]["sha256"] for item in data["urls"]}


def missing(expected: dict[str, str], remote: dict[str, str]) -> set[str]:
    if any(expected.get(name) != digest for name, digest in remote.items()):
        raise ValueError(
            "Existing PyPI files differ. Review the release before retrying."
        )
    return expected.keys() - remote.keys()


def distributions(version: str) -> dict[str, str]:
    dist = Path("dist")
    expected = {
        f"{PROJECT}-{version}-py3-none-any.whl",
        f"{PROJECT}-{version}.tar.gz",
    }
    if {path.name for path in dist.iterdir()} != expected:
        raise ValueError("Expected one matching wheel and source archive")
    return {
        name: hashlib.sha256((dist / name).read_bytes()).hexdigest()
        for name in expected
    }


def main(command: str, tag: str) -> None:
    version = version_for(tag)
    if command == "prepare":
        prepare(version)
    elif command == "check":
        files = distributions(version)
        for name in files:
            consumer(version, str(Path("dist", name).resolve()))
        todo = missing(files, published(version))
        Path("upload").mkdir()
        for name in todo:
            shutil.copyfile(Path("dist", name), Path("upload", name))
    elif command == "verify":
        files = distributions(version)
        for attempt in range(12):
            if attempt:
                time.sleep(10)
            if not missing(files, published(version)):
                consumer(version, f"{PROJECT}=={version}")
                return
        raise RuntimeError("Both distributions are not yet visible on PyPI")
    else:
        raise ValueError("Expected prepare, check or verify")


if __name__ == "__main__":
    main(*sys.argv[1:])
