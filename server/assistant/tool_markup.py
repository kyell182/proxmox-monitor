"""Some models now and then write their tool calls as text inside their thinking, where the
gateway does not see them. This reads them back, in the form Qwen writes them."""

import json
import re

CALL = re.compile(r"<tool_call>\s*<function=([\w-]+)>(.*?)</function>\s*</tool_call>", re.DOTALL)
PARAMETER = re.compile(r"<parameter=([\w-]+)>(.*?)</parameter>", re.DOTALL)


def calls_in(text: str) -> list[tuple[str, str]]:
    """Name and arguments (as JSON) of every call written in the text."""
    return [
        (name, json.dumps({key: value.strip() for key, value in PARAMETER.findall(body)}, ensure_ascii=False))
        for name, body in CALL.findall(text)
    ]
