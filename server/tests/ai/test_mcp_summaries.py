import pytest

from mcp_endpoint import summaries


def site(name: str, online: bool = True) -> dict:
    return {
        "id": name.lower(), "name": name, "agentOnline": online, "secondsSinceReport": 90,
        "nodes": [], "storage": [], "hardware": None,
        "guests": [{"name": "web", "status": "running"}, {"name": "test", "status": "stopped"}],
        "attention": [{"severity": "error", "title": "Schijf", "advice": "Vervang", "siteId": name.lower()}],
    }


def test_locations_counts_guests_and_problems():
    overview = summaries.locations([site("Thuis")])[0]
    assert (overview["guestCount"], overview["runningCount"], overview["problemCount"]) == (2, 1, 1)


def test_a_silent_site_says_how_old_its_figures_are():
    assert summaries.locations([site("School", online=False)])[0]["secondsSinceReport"] == 90


def test_problems_of_one_site_by_name_in_any_case():
    answer = summaries.problems([site("Thuis"), site("School")], "school")
    assert [entry["location"] for entry in answer] == ["School"]
    assert answer[0]["problems"] == [{"severity": "error", "title": "Schijf", "advice": "Vervang"}]


def test_guests_can_be_filtered_on_status():
    answer = summaries.guests([site("Thuis")], None, "stopped")
    assert [guest["name"] for guest in answer[0]["guests"]] == ["test"]


def test_an_unknown_site_names_the_known_ones():
    with pytest.raises(summaries.UnknownSite, match="Thuis"):
        summaries.hardware([site("Thuis")], "kantoor")


def test_the_always_on_tag_is_shown_with_the_other_tags():
    guest = {"name": "web", "status": "running", "alwaysOn": True, "tags": ["klas-3a"]}
    site = {"id": "home", "name": "Home", "agentOnline": True, "guests": [guest]}
    assert summaries.guests([site])[0]["guests"][0]["tags"] == ["always-on", "klas-3a"]
