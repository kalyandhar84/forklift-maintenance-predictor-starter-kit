from __future__ import annotations

from pathlib import Path
import json
from jsonschema import Draft202012Validator


def load_json(path: str | Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate_json_file(schema_path: str | Path, file_path: str | Path) -> list[str]:
    schema = load_json(schema_path)
    validator = Draft202012Validator(schema)
    text = Path(file_path).read_text(encoding="utf-8").strip()
    if not text:
        return ["File is empty"]
    errors = []
    if file_path and str(file_path).endswith(".jsonl"):
        for line_number, line in enumerate(text.splitlines(), start=1):
            instance = json.loads(line)
            for error in validator.iter_errors(instance):
                errors.append(f"line {line_number}: {error.message}")
    else:
        data = json.loads(text)
        instances = data if isinstance(data, list) else [data]
        for index, instance in enumerate(instances):
            for error in validator.iter_errors(instance):
                errors.append(f"index {index}: {error.message}")
    return errors
