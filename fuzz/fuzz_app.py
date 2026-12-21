import json
import sys

import atheris


def TestOneInput(data: bytes) -> None:
    fdp = atheris.FuzzedDataProvider(data)
    raw = fdp.ConsumeUnicodeNoSurrogates(256)
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            _ = {str(k): str(v) for k, v in parsed.items()}
    except (ValueError, TypeError, RecursionError):
        return


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
