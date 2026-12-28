from actions.rules.vlan_tag import new_vlan_tags, with_vlan_tag


def test_the_tag_follows_the_vlan_and_the_other_tags_stay():
    assert with_vlan_tag("always-on;vlan10", 20) == "always-on;vlan20"
    assert with_vlan_tag("VLAN-10", 0) == ""
    assert with_vlan_tag("", 30) == "vlan30"


def test_a_new_machine_without_a_vlan_gets_no_tag():
    assert new_vlan_tags(None) == {}
    assert new_vlan_tags(10) == {"tags": "vlan10"}
