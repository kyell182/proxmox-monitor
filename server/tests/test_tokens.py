import pytest

from reports.make_token import main
from reports.tokens import TokenRegistry, format_line, hash_token, new_token, parse_lines


def test_a_token_is_found_by_its_hash_only():
    token = new_token()
    line = format_line("school", token)
    assert token not in line
    assert line.endswith(hash_token(token))


def test_comments_and_blank_lines_are_skipped():
    assert parse_lines("# agents\n\nschool:" + "a" * 64 + "\n") == {"a" * 64: "school"}


def test_a_broken_line_is_named():
    with pytest.raises(ValueError, match="Line 2"):
        parse_lines("# ok\nschool:not-a-hash")


def test_site_id_must_be_simple():
    with pytest.raises(ValueError):
        format_line("Sc hool", "x")


def test_registry_knows_the_site_of_a_token(tmp_path):
    token = new_token()
    path = tmp_path / "tokens.txt"
    path.write_text(format_line("school", token) + "\n")
    registry = TokenRegistry(path)
    assert registry.site_for(token) == "school"
    assert registry.site_for("wrong") is None


def test_a_missing_file_lets_nobody_in(tmp_path):
    assert TokenRegistry(tmp_path / "none.txt").site_for("anything") is None


def test_deleting_a_line_revokes_the_token_without_restart(tmp_path):
    token = new_token()
    path = tmp_path / "tokens.txt"
    path.write_text(format_line("school", token) + "\n")
    registry = TokenRegistry(path)
    assert registry.site_for(token) == "school"
    path.write_text("# revoked\n")
    import os
    os.utime(path, (path.stat().st_atime, path.stat().st_mtime + 5))
    assert registry.site_for(token) is None


def test_a_broken_edit_keeps_the_previous_tokens(tmp_path):
    token = new_token()
    path = tmp_path / "tokens.txt"
    path.write_text(format_line("school", token) + "\n")
    registry = TokenRegistry(path)
    path.write_text("garbage\n")
    import os
    os.utime(path, (path.stat().st_atime, path.stat().st_mtime + 5))
    assert registry.site_for(token) == "school"


def test_make_token_prints_a_usable_pair(capsys):
    assert main(["janssen"]) == 0
    printed = capsys.readouterr().out
    token = next(line.strip() for line in printed.splitlines() if line.startswith("  ") and ":" not in line)
    line = next(line.strip() for line in printed.splitlines() if line.strip().startswith("janssen:"))
    assert line == format_line("janssen", token)
