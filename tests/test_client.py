import httpx
import pytest

from talordata_google_play_serp.client import SerpClient, SerpClientConfig


@pytest.mark.anyio
async def test_fetch_google_play_posts_form_payload() -> None:
    requests: list[httpx.Request] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"organic_results": [{"items": [{"title": "Coffee"}]}]})

    client = SerpClient(
        SerpClientConfig(endpoint="https://example.test/serp", api_token="talordata-token"),
        transport=httpx.MockTransport(handler),
    )

    response = await client.fetch_google_play({"q": "coffee"})

    assert response["organic_results"][0]["items"][0]["title"] == "Coffee"
    assert requests[0].headers["authorization"] == "Bearer talordata-token"
    assert requests[0].headers["content-type"] == "application/x-www-form-urlencoded"
    assert requests[0].content.decode() == (
        "engine=google_play&json=2&output_format=json&q=coffee&google_domain=google.com&gl=us&hl=en"
    )


@pytest.mark.anyio
async def test_search_google_play_raises_upstream_error() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"rest_item": {"error": "No results"}})

    client = SerpClient(
        SerpClientConfig(endpoint="https://example.test/serp", api_token="talordata-token"),
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(RuntimeError, match="No results"):
        await client.search_google_play({"q": "coffee"})
