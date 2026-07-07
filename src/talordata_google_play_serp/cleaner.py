from collections.abc import Iterable, Mapping
import json
from typing import Any

from talordata_google_play_serp.models import PlayItem


RESULT_PATHS = (
    ("organic_results",),
    ("items",),
    ("data", "organic_results"),
    ("data", "items"),
    ("result", "organic_results"),
    ("response", "organic_results"),
)


def _parse_json_mapping(value: Any) -> Mapping[str, Any] | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = json.loads(value)
    except ValueError:
        return None
    if isinstance(parsed, Mapping):
        return parsed
    return None


def unwrap_serp_response(value: Any) -> Mapping[str, Any]:
    parsed = _parse_json_mapping(value)
    if parsed is not None:
        return unwrap_serp_response(parsed)
    if not isinstance(value, Mapping):
        return {}
    if isinstance(value.get("json"), Mapping):
        return unwrap_serp_response(value["json"])
    parsed_json = _parse_json_mapping(value.get("json"))
    if parsed_json is not None:
        return unwrap_serp_response(parsed_json)
    for key in ("result", "data", "response"):
        nested = value.get(key)
        if isinstance(nested, Mapping):
            unwrapped = unwrap_serp_response(nested)
            if unwrapped:
                return unwrapped
        parsed_nested = _parse_json_mapping(nested)
        if parsed_nested is not None:
            return unwrap_serp_response(parsed_nested)
    return value


def _read_path(data: Mapping[str, Any], path: tuple[str, ...]) -> Any:
    current: Any = data
    for key in path:
        if not isinstance(current, Mapping):
            return None
        current = current.get(key)
    return current


def _flatten_play_items(value: Any) -> list[Any]:
    if not isinstance(value, list):
        return []
    items: list[Any] = []
    for entry in value:
        if isinstance(entry, Mapping) and isinstance(entry.get("items"), list):
            items.extend(entry["items"])
        else:
            items.append(entry)
    return items


def _first_items_at_paths(data: Mapping[str, Any], paths: Iterable[tuple[str, ...]]) -> list[Any]:
    for path in paths:
        items = _flatten_play_items(_read_path(data, path))
        if items:
            return items
    return []


def _read_text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _is_error_code(value: Any) -> bool:
    if value in (None, 0, "0", "success", "Success"):
        return False
    return True


def _clean_item(item: Any) -> PlayItem | None:
    if not isinstance(item, Mapping):
        return None
    title = _read_text(item.get("title") or item.get("name"))
    link = _read_text(item.get("link") or item.get("url"))
    if not title and not link:
        return None
    return PlayItem(
        title=title,
        link=link,
        author=_read_text(item.get("author") or item.get("developer")),
        rating=_read_text(item.get("rating")),
        price=_read_text(item.get("price")),
        thumbnail=_read_text(item.get("thumbnail") or item.get("image")),
        product_id=_read_text(item.get("product_id") or item.get("app_id")),
        raw=dict(item),
    )


def clean_google_play_response(response: Mapping[str, Any]) -> list[PlayItem]:
    response = unwrap_serp_response(response)
    raw_items = _first_items_at_paths(response, RESULT_PATHS)
    return [item for raw in raw_items if (item := _clean_item(raw)) is not None]


def read_serp_error(response: Mapping[str, Any]) -> str | None:
    if _is_error_code(response.get("code")):
        message = _read_text(response.get("message") or response.get("msg") or response.get("error"))
        data_message = _read_text(response.get("data"))
        if data_message and _parse_json_mapping(data_message) is None:
            return data_message
        if message:
            return message

    response = unwrap_serp_response(response)
    for key in ("message", "error", "msg"):
        value = _read_text(response.get(key))
        if value:
            return value
    rest_item = response.get("rest_item")
    if isinstance(rest_item, Mapping):
        return _read_text(rest_item.get("error") or rest_item.get("message"))
    return None
