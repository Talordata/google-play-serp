from collections.abc import Mapping
from typing import Any


GOOGLE_PLAY_ENGINE = "google_play"

SUPPORTED_FIELDS = {
    "q",
    "engine",
    "gl",
    "hl",
    "google_domain",
    "device",
    "no_cache",
    "start",
    "num",
}


def _stringify(value: Any) -> str:
    if isinstance(value, bool):
        return str(value).lower()
    return str(value)


def _has_value(value: Any) -> bool:
    return value is not None and str(value).strip() != ""


def resolve_engine(engine: str | None = None) -> str:
    if engine and engine != GOOGLE_PLAY_ENGINE:
        raise ValueError("Only google_play is supported for Google Play SERP requests.")
    return GOOGLE_PLAY_ENGINE


def build_google_play_payload(params: Mapping[str, Any]) -> dict[str, str]:
    engine = resolve_engine(engine=params.get("engine"))
    payload: dict[str, str] = {
        "engine": engine,
        "json": "2",
        "output_format": "json",
    }

    for key, default in (
        ("q", None),
        ("google_domain", "google.com"),
        ("gl", "us"),
        ("hl", "en"),
        ("num", None),
        ("start", None),
        ("device", None),
        ("no_cache", None),
    ):
        value = params.get(key, default)
        if value is None or str(value).strip() == "":
            continue
        if key in SUPPORTED_FIELDS:
            payload[key] = _stringify(value)

    if not payload.get("q"):
        raise ValueError("q is required for google_play")

    return payload
