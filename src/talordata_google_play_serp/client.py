from collections.abc import Mapping
from typing import Any

import httpx

from pydantic import BaseModel, ConfigDict

from talordata_google_play_serp.cleaner import clean_google_play_response, read_serp_error
from talordata_google_play_serp.models import PlayItem
from talordata_google_play_serp.payload import build_google_play_payload
from talordata_google_play_serp.settings import DEFAULT_SERP_ENDPOINT


class SerpClientConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    endpoint: str = DEFAULT_SERP_ENDPOINT
    api_token: str
    timeout_seconds: float = 30.0


class SerpClient:
    def __init__(
        self,
        config: SerpClientConfig,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._config = config
        self._transport = transport

    async def _post(self, payload: Mapping[str, str]) -> Mapping[str, Any]:
        headers = {
            "Authorization": f"Bearer {self._config.api_token}",
            "Content-Type": "application/x-www-form-urlencoded",
        }
        async with httpx.AsyncClient(
            timeout=self._config.timeout_seconds,
            transport=self._transport,
        ) as client:
            response = await client.post(
                self._config.endpoint,
                headers=headers,
                data=dict(payload),
            )
        if response.status_code >= 400:
            raise RuntimeError(
                f"SERP upstream returned {response.status_code}: {response.text}"
            )
        return response.json()

    async def fetch_google_play(self, params: Mapping[str, Any]) -> Mapping[str, Any]:
        payload = build_google_play_payload(params)
        return await self._post(payload)

    async def search_google_play(self, params: Mapping[str, Any]) -> list[PlayItem]:
        response = await self.fetch_google_play(params)
        items = clean_google_play_response(response)
        if not items and (message := read_serp_error(response)):
            raise RuntimeError(message)
        return items
