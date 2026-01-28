from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import RD4Api, RD4ApiError
from .const import (
    CONF_HOUSE_NUMBER,
    CONF_HOUSE_NUMBER_EXTENSION,
    CONF_POSTAL_CODE,
    DOMAIN,
    UPDATE_INTERVAL_HOURS,
)

_LOGGER = logging.getLogger(__name__)


class RD4DataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.api = RD4Api(
            session=async_get_clientsession(hass),
            postal_code=entry.data[CONF_POSTAL_CODE],
            house_number=entry.data[CONF_HOUSE_NUMBER],
            house_number_extension=entry.data.get(CONF_HOUSE_NUMBER_EXTENSION),
        )

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(hours=UPDATE_INTERVAL_HOURS),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            upcoming = await self.api.async_get_upcoming_collections()
            waste_types = await self.api.async_get_waste_types()

            return {
                "upcoming": upcoming,
                "waste_types": waste_types,
            }
        except RD4ApiError as err:
            raise UpdateFailed(f"Error fetching RD4 data: {err}") from err
