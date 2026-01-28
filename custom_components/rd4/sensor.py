from __future__ import annotations

import logging

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    host = entry.data["host"]
    port = entry.data.get("port", 80)

    sensors = [
        RD4Sensor(entry.entry_id, host, port),
    ]

    async_add_entities(sensors)


class RD4Sensor(SensorEntity):
    def __init__(self, entry_id: str, host: str, port: int) -> None:
        self._entry_id = entry_id
        self._host = host
        self._port = port
        self._attr_name = f"RD4 {host}"
        self._attr_unique_id = f"{entry_id}_sensor"
        self._attr_native_value = None

    async def async_update(self) -> None:
        pass
