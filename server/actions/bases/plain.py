from shared.api_model import ApiModel


class PlainAction(ApiModel):
    """A proposal for which nobody has to type a password or a username."""

    @property
    def needs_password(self) -> bool:
        return False

    @property
    def allows_username(self) -> bool:
        return False
