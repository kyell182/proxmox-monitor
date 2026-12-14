from auth.user import identify, role_for
from shared.settings import OidcSettings

SETTINGS = OidcSettings("http://idp/", "id", "secret", "monitor-admin", "monitor-viewer", "http://localhost:8000", "x" * 32)


def test_admin_group_wins_over_viewer():
    assert role_for(["monitor-viewer", "monitor-admin"], SETTINGS) == "admin"


def test_viewer_group_gives_viewer():
    assert role_for(["monitor-viewer"], SETTINGS) == "viewer"


def test_other_groups_give_no_access():
    assert role_for(["students"], SETTINGS) is None
    assert identify({"sub": "abc", "groups": ["students"]}, SETTINGS) is None


def test_user_is_named_after_the_login():
    user = identify({"sub": "abc", "preferred_username": "kyell", "name": "Kyell", "groups": ["monitor-admin"]}, SETTINGS)
    assert (user.username, user.name, user.role) == ("kyell", "Kyell", "admin")


def test_missing_name_falls_back_to_the_username():
    user = identify({"sub": "abc", "preferred_username": "kyell", "groups": ["monitor-viewer"]}, SETTINGS)
    assert user.name == "kyell"
