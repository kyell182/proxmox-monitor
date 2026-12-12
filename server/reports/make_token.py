"""Makes a token for an agent: `python -m reports.make_token <site-id>`.

The token goes to the agent once; the line goes into the tokens file of the server."""

import sys

from reports.tokens import format_line, new_token


def main(arguments: list[str]) -> int:
    if len(arguments) != 1:
        print("Usage: python -m reports.make_token <site-id>", file=sys.stderr)
        return 2
    token = new_token()
    try:
        line = format_line(arguments[0], token)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    print(f"Token for the agent (shown once, keep it secret):\n  {token}\n")
    print(f"Line for the tokens file of the server:\n  {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
