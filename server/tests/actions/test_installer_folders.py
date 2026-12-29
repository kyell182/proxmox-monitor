import shutil
from pathlib import Path

from actions.install import families
from actions.install.families import BUILT_IN, installers_in

EXAMPLE = Path(__file__).parents[3] / "installers" / "_voorbeeld-centos-stream"


def _copy(tmp_path: Path, name: str, change=lambda text: text) -> None:
    folder = shutil.copytree(EXAMPLE, tmp_path / name)
    settings = folder / "installer.toml"
    settings.write_text(change(settings.read_text(encoding="utf-8")), encoding="utf-8")


def test_every_built_in_installer_can_be_read():
    assert len(installers_in(BUILT_IN)) == len([one for one in BUILT_IN.iterdir() if one.is_dir()])


def test_the_copied_example_is_an_installer(tmp_path):
    _copy(tmp_path, "centos")

    [family] = installers_in(tmp_path)

    assert family.label == "CentOS Stream 10" and family.matches("centos-stream-10-latest-x86_64-dvd1.iso")


def test_a_folder_that_starts_with_an_underscore_is_skipped(tmp_path):
    _copy(tmp_path, "_nog-niet-klaar")

    assert installers_in(tmp_path) == []


def test_a_wrong_folder_is_reported_and_the_others_stay(tmp_path, caplog):
    _copy(tmp_path, "goed")
    _copy(tmp_path, "fout", lambda text: text.replace("{{url}}", "{{adres}}"))

    assert [family.label for family in installers_in(tmp_path)] == ["CentOS Stream 10"]
    assert "'fout'" in caplog.text and "{{adres}}" in caplog.text


def test_an_own_installer_goes_before_a_built_in_one(tmp_path, monkeypatch):
    _copy(tmp_path, "eigen", lambda text: text.replace("centos-stream-10", "debian"))
    monkeypatch.setattr(families, "OWN", tmp_path)
    families.families.cache_clear()
    try:
        assert families.family_of("debian-13-dvd1.iso").label == "CentOS Stream 10"
    finally:
        families.families.cache_clear()
