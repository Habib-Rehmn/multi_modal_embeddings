import json
from typing import Any


def sanitize_metadata(metadata: dict[str, Any]) -> dict[str, str | int | float | bool]:
    sanitized: dict[str, str | int | float | bool] = {}

    for key, value in metadata.items():
        if value is None:
            sanitized[key] = ""
        elif isinstance(value, str | int | float | bool):
            sanitized[key] = value
        else:
            sanitized[key] = json.dumps(value, ensure_ascii=True)

    return sanitized
