"""The base of everything that goes over the API."""
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    """Serialised in camelCase so the web page can use the data as it is."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
