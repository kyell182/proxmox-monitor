from actions.guest.time_zone import with_time_zone


def test_the_zone_of_the_server_is_set_before_the_rest():
    script = with_time_zone("apt-get update", "Europe/Brussels")

    assert script.splitlines()[0].endswith("echo Europe/Brussels > /etc/timezone")
    assert script.splitlines()[1] == "apt-get update"


def test_no_script_or_a_strange_name_adds_nothing():
    assert with_time_zone("", "Europe/Brussels") == ""
    assert with_time_zone("true", "x; rm -rf /") == "true"
    assert with_time_zone("true", "") == "true"
