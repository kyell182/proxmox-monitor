import pytest

from actions.rules.planning import Refusal
from actions.rules.tags import checked_new, checked_removed, merged, tag_settings, tagged


class Action:
    tags: list = []


def planned():
    return {"action": Action(), "changes": [], "warnings": ["al iets"]}


def test_the_tags_are_on_the_card_with_what_they_open():
    result = tagged(planned(), ["AI-Scripts", "klas-3a", "klas-3a"])

    assert result["action"].tags == ["ai-scripts", "klas-3a"]
    assert result["changes"] == [("Tags", "ai-scripts, klas-3a")]
    assert len(result["warnings"]) == 2 and "ai-scripts" in result["warnings"][1]


def test_without_tags_nothing_changes():
    result = tagged(planned(), [])

    assert result["action"].tags == [] and result["changes"] == [] and result["warnings"] == ["al iets"]


def test_an_ai_tag_can_be_given_but_never_taken_away():
    assert checked_new(["ai-no-delete"]) == ["ai-no-delete"]
    with pytest.raises(Refusal, match="alleen een mens"):
        checked_removed(["ai-no-delete"])


def test_a_made_up_ai_tag_or_a_space_is_refused():
    for wrong in (["ai-alles-mag"], ["twee woorden"]):
        with pytest.raises(Refusal):
            checked_new(wrong)


def test_the_tags_that_were_there_stay_beside_the_vlan_tag():
    assert merged("ai-template;klas", ["klas", "ai-no-delete"]) == "ai-template;klas;ai-no-delete"
    assert tag_settings(["always-on"], 10) == {"tags": "vlan10;always-on"}
