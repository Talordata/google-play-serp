import pytest

from talordata_google_play_serp.payload import build_google_play_payload


def test_build_google_play_payload_defaults_to_search() -> None:
    payload = build_google_play_payload({"q": "coffee"})

    assert payload == {
        "engine": "google_play",
        "json": "2",
        "output_format": "json",
        "q": "coffee",
        "google_domain": "google.com",
        "gl": "us",
        "hl": "en",
    }


def test_build_google_play_payload_accepts_search_engine() -> None:
    payload = build_google_play_payload({"q": "coffee", "engine": "google_play"})

    assert payload["engine"] == "google_play"
    assert payload["q"] == "coffee"


def test_build_google_play_payload_rejects_unsupported_engine() -> None:
    with pytest.raises(ValueError, match="google_play"):
        build_google_play_payload({"q": "coffee", "engine": "unsupported_play_engine"})


def test_build_google_play_payload_requires_query() -> None:
    with pytest.raises(ValueError, match="q is required"):
        build_google_play_payload({})
