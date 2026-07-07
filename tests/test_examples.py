from talordata_google_play_serp.cleaner import clean_google_play_response


def test_local_google_play_sample_output_cleans_items() -> None:
    response = {
        "organic_results": [
            {
                "items": [
                    {
                        "title": "Brew Timer",
                        "author": "TalorData Apps",
                        "rating": "4.6",
                        "product_id": "com.talordata.brewtimer",
                    }
                ]
            }
        ]
    }

    items = clean_google_play_response(response)

    assert len(items) > 0
    assert any(item.title for item in items)
