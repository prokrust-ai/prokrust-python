import tomllib

import pytest

from scripts import release


@pytest.mark.parametrize(
    "tag, expected",
    [
        ("v0.1.0-rc.1", "0.1.0rc1"),
        ("v12.0.30-rc.14", "12.0.30rc14"),
        ("v1.2.3", "1.2.3"),
    ],
)
def test_release_version(tag, expected, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    path = tmp_path / "pyproject.toml"
    path.write_text('[project]\nname = "prokrust"\nversion = "0.1.0"\n')
    release.main("prepare", tag)
    assert tomllib.loads(path.read_text())["project"]["version"] == expected


@pytest.mark.parametrize(
    "tag", ["1.2.3", "v01.0.1", "v1.0.2-rc.0", "v1.0.0+meta", "v1.2.3-beta.1"]
)
def test_reject_tag(tag):
    with pytest.raises(ValueError):
        release.version_for(tag)


def test_resume_only_identical_files():
    files = {"wheel": "abc", "sdist": "def"}
    assert release.missing(files, {}) == set(files)
    assert release.missing(files, {"wheel": "abc"}) == {"sdist"}
    assert not release.missing(files, files)
    for invalid in [{"extra": "abc"}, {"wheel": "unknown"}]:
        with pytest.raises(ValueError):
            release.missing(files, invalid)
