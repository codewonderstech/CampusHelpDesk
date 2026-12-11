"""JSON persistence and exception handling helpers (Day 9).

Handles loading and saving ServiceRequest objects to UTF-8 JSON files
using pathlib and json from the Python standard library.
"""

import json
from pathlib import Path

from models.service_request import ServiceRequest

DEFAULT_DATA_FILE = (
    Path(__file__).resolve().parent.parent / "data" / "requests.json"
)


class StorageError(Exception):
    """Raised when loading or saving request data fails."""


def load_requests(
    file_path: Path | str = DEFAULT_DATA_FILE,
) -> list[ServiceRequest]:
    """Load and validate service requests from a JSON file.

    Returns an empty list when the file does not exist yet.
    Raises StorageError for corrupted JSON, invalid record structures,
    duplicate request IDs, permission errors, or other I/O failures.
    """
    path = Path(file_path)
    if not path.exists():
        return []

    if path.is_dir():
        raise StorageError(
            f"Data path '{path}' is a directory, expected a JSON file."
        )

    try:
        raw_text = path.read_text(encoding="utf-8")
        raw_data = json.loads(raw_text)
    except PermissionError as exc:
        raise StorageError(
            f"Permission denied while reading '{path}': {exc}"
        ) from exc
    except OSError as exc:
        raise StorageError(
            f"Unable to read data file '{path}': {exc}"
        ) from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise StorageError(
            f"Invalid or corrupted JSON in '{path}': {exc}"
        ) from exc

    if not isinstance(raw_data, list):
        raise StorageError(
            f"Invalid data format in '{path}': expected a JSON array."
        )

    loaded_requests: list[ServiceRequest] = []
    seen_ids: set[str] = set()

    for index, record in enumerate(raw_data):
        try:
            service_request = ServiceRequest.from_dict(record)
        except ValueError as exc:
            raise StorageError(
                f"Invalid request record at index {index} in '{path}': {exc}"
            ) from exc

        if service_request.request_id in seen_ids:
            raise StorageError(
                f"Duplicate request ID '{service_request.request_id}' "
                f"found in '{path}'."
            )
        seen_ids.add(service_request.request_id)
        loaded_requests.append(service_request)

    return loaded_requests


def save_requests(
    requests: list[ServiceRequest],
    file_path: Path | str = DEFAULT_DATA_FILE,
) -> None:
    """Serialize and save all ServiceRequest objects to a UTF-8 JSON file.

    Raises StorageError on permission or other I/O errors.
    """
    path = Path(file_path)
    payload = [request.to_dict() for request in requests]

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file_obj:
            json.dump(payload, file_obj, indent=2, ensure_ascii=False)
    except PermissionError as exc:
        raise StorageError(
            f"Permission denied while saving '{path}': {exc}"
        ) from exc
    except OSError as exc:
        raise StorageError(
            f"Unable to save data file '{path}': {exc}"
        ) from exc
