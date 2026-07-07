import json

from talordata_google_play_serp.cleaner import clean_google_play_response, read_serp_error


def test_clean_google_play_response_flattens_organic_items() -> None:
    response = {
        "organic_results": [
            {
                "items": [
                    {
                        "title": "Instagram",
                        "author": "Instagram",
                        "rating": "4.0",
                        "link": "https://play.google.com/store/apps/details?id=com.instagram.android",
                        "product_id": "com.instagram.android",
                    }
                ]
            }
        ]
    }

    items = clean_google_play_response(response)

    assert len(items) == 1
    assert items[0].title == "Instagram"
    assert items[0].product_id == "com.instagram.android"


def test_clean_google_play_response_unwraps_talordata_json_string_envelope() -> None:
    response = {
        "code": 0,
        "data": json.dumps(
            {
                "organic_results": [
                    {
                        "items": [
                            {
                                "title": "Threads",
                                "link": "https://play.google.com/store/apps/details?id=com.instagram.barcelona",
                            }
                        ]
                    }
                ]
            }
        ),
    }

    items = clean_google_play_response(response)

    assert len(items) == 1
    assert items[0].title == "Threads"


def test_read_serp_error_reads_rest_item_error() -> None:
    assert read_serp_error({"rest_item": {"error": "No results"}}) == "No results"


def test_read_serp_error_reads_talordata_envelope_data_message() -> None:
    response = {"code": 400, "data": "Not supported for this region"}

    assert read_serp_error(response) == "Not supported for this region"
