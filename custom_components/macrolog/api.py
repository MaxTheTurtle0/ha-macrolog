"""MacroLog's scoped Home Assistant API."""

import asyncio
import re
from uuid import uuid4

from aiohttp import ClientError, ClientSession

DOMAIN = "macrolog"
URL = "https://api-production-0179a.up.railway.app/api/home-assistant"


class InvalidKey(Exception):
    """The key is invalid or has been revoked."""


class Unavailable(Exception):
    """The service could not complete the request."""


class Client:
    def __init__(self, session: ClientSession, key: str):
        self._session = session
        self._key = key

    async def _request(self, zone, body=None):
        if not re.fullmatch(r"mlha_[a-zA-Z0-9_-]{43}", self._key):
            raise InvalidKey
        try:
            async with (
                asyncio.timeout(15),
                self._session.request(
                    "POST" if body else "GET",
                    URL,
                    params={"timeZone": zone},
                    headers={"Authorization": f"Bearer {self._key}"},
                    json=body,
                    allow_redirects=False,
                ) as response,
            ):
                if response.status == 401:
                    raise InvalidKey
                if response.status != 200:
                    raise Unavailable
                result = await response.json()
                if not isinstance(result, dict):
                    raise Unavailable
                return result
        except (ClientError, TimeoutError, ValueError) as err:
            raise Unavailable from err

    async def summary(self, zone):
        data = await self._request(zone)
        if not (
            isinstance(data.get("values"), dict)
            and isinstance(data.get("accountId"), str)
            and data["accountId"]
            and isinstance(data.get("allowWater"), bool)
        ):
            raise Unavailable
        return data

    async def log_water(self, zone, amount):
        await self._request(zone, {"amountMl": amount, "idempotencyKey": str(uuid4())})
