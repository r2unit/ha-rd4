from __future__ import annotations

import asyncio
import logging
from datetime import datetime
from typing import Any

import aiohttp

from .const import API_BASE_URL

_LOGGER = logging.getLogger(__name__)


class RD4ApiError(Exception):
    pass


class RD4ConnectionError(RD4ApiError):
    pass


class RD4AddressNotFoundError(RD4ApiError):
    pass


class RD4Api:
    def __init__(
        self,
        session: aiohttp.ClientSession,
        postal_code: str,
        house_number: str,
        house_number_extension: str | None = None,
    ) -> None:
        self._session = session
        self._postal_code = postal_code.replace(" ", "+")
        self._house_number = house_number
        self._house_number_extension = house_number_extension

    async def _request(
        self, endpoint: str, params: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        url = f"{API_BASE_URL}{endpoint}"
        try:
            async with asyncio.timeout(10):
                async with self._session.get(url, params=params) as response:
                    data = await response.json()
                    if not data.get("success", False):
                        message = data.get("message", "Unknown error")
                        if "adres" in message.lower() or "vinden" in message.lower():
                            raise RD4AddressNotFoundError(message)
                        raise RD4ApiError(message)
                    return data
        except asyncio.TimeoutError as err:
            raise RD4ConnectionError("Timeout connecting to RD4 API") from err
        except aiohttp.ClientError as err:
            raise RD4ConnectionError(f"Error connecting to RD4 API: {err}") from err

    async def async_validate_address(self) -> bool:
        params = {
            "postal_code": self._postal_code,
            "house_number": self._house_number,
            "year_min": datetime.now().year,
            "year_max": datetime.now().year + 1,
        }
        if self._house_number_extension:
            params["house_number_extension"] = self._house_number_extension

        await self._request("/waste-calendar/types", params)
        return True

    async def async_get_waste_calendar(
        self, year: int | None = None
    ) -> list[dict[str, Any]]:
        if year is None:
            year = datetime.now().year

        params = {
            "postal_code": self._postal_code,
            "house_number": self._house_number,
            "year": year,
        }
        if self._house_number_extension:
            params["house_number_extension"] = self._house_number_extension

        data = await self._request("/waste-calendar", params)
        items = data.get("data", {}).get("items", [[]])
        return items[0] if items else []

    async def async_get_waste_types(self) -> list[str]:
        params = {
            "postal_code": self._postal_code,
            "house_number": self._house_number,
            "year_min": datetime.now().year,
            "year_max": datetime.now().year + 1,
        }
        if self._house_number_extension:
            params["house_number_extension"] = self._house_number_extension

        data = await self._request("/waste-calendar/types", params)
        items = data.get("data", {}).get("items", [[]])
        return items[0] if items else []

    async def async_get_upcoming_collections(self) -> dict[str, dict[str, Any]]:
        today = datetime.now().date()
        current_year = today.year

        collections = await self.async_get_waste_calendar(current_year)

        if today.month >= 11:
            next_year_collections = await self.async_get_waste_calendar(
                current_year + 1
            )
            collections.extend(next_year_collections)

        upcoming: dict[str, dict[str, Any]] = {}

        for item in collections:
            waste_type = item.get("type")
            date_str = item.get("date")
            if not waste_type or not date_str:
                continue

            try:
                collection_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                continue

            if collection_date < today:
                continue

            if waste_type not in upcoming:
                upcoming[waste_type] = {
                    "date": collection_date,
                    "date_str": date_str,
                    "days_until": (collection_date - today).days,
                }

        return upcoming
