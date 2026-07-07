from typing import Any

from pydantic import BaseModel, ConfigDict


class PlayItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = None
    link: str | None = None
    author: str | None = None
    rating: str | None = None
    price: str | None = None
    thumbnail: str | None = None
    product_id: str | None = None
    raw: dict[str, Any]
