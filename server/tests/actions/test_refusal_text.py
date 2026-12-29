from actions.cluster.refusal_text import refusal_text


def test_a_missing_right_is_named_with_the_place():
    text = refusal_text(403, "Permission check failed (/vms/100, VM.Config.Options)")
    assert "het recht VM.Config.Options op /vms/100" in text


def test_a_wrong_token_points_at_the_setting():
    assert "ACTIONS_TOKEN_" in refusal_text(401, "No ticket")


def test_anything_else_keeps_what_proxmox_said():
    assert refusal_text(500, "storage is full") == "Proxmox weigerde (HTTP 500 storage is full)."
