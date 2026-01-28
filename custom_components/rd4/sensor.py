from __future__ import annotations

from datetime import date
import logging
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_HOUSE_NUMBER,
    CONF_HOUSE_NUMBER_EXTENSION,
    CONF_POSTAL_CODE,
    DOMAIN,
    WASTE_TYPE_ICONS,
    WASTE_TYPES,
)
from .coordinator import RD4DataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: RD4DataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[SensorEntity] = []

    for waste_type in coordinator.data.get("waste_types", []):
        entities.append(
            RD4WasteCollectionSensor(
                coordinator=coordinator,
                entry=entry,
                waste_type=waste_type,
            )
        )

    entities.append(RD4NextCollectionSensor(coordinator=coordinator, entry=entry))

    async_add_entities(entities)


class RD4WasteCollectionSensor(CoordinatorEntity[RD4DataUpdateCoordinator], SensorEntity):
    _attr_device_class = SensorDeviceClass.DATE
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: RD4DataUpdateCoordinator,
        entry: ConfigEntry,
        waste_type: str,
    ) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._waste_type = waste_type
        self._attr_unique_id = f"{entry.entry_id}_{waste_type}"
        self._attr_translation_key = waste_type
        self._attr_icon = WASTE_TYPE_ICONS.get(waste_type, "mdi:trash-can")

    @property
    def name(self) -> str:
        return WASTE_TYPES.get(self._waste_type, self._waste_type)

    @property
    def native_value(self) -> date | None:
        upcoming = self.coordinator.data.get("upcoming", {})
        waste_data = upcoming.get(self._waste_type)
        if waste_data:
            return waste_data.get("date")
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        upcoming = self.coordinator.data.get("upcoming", {})
        waste_data = upcoming.get(self._waste_type)
        if waste_data:
            return {
                "days_until": waste_data.get("days_until"),
                "waste_type": self._waste_type,
            }
        return {"waste_type": self._waste_type}

    @property
    def device_info(self) -> dict[str, Any]:
        postal_code = self._entry.data[CONF_POSTAL_CODE]
        house_number = self._entry.data[CONF_HOUSE_NUMBER]
        extension = self._entry.data.get(CONF_HOUSE_NUMBER_EXTENSION, "")

        address = f"{postal_code} {house_number}"
        if extension:
            address += f" {extension}"

        return {
            "identifiers": {(DOMAIN, self._entry.entry_id)},
            "name": f"RD4 {address}",
            "manufacturer": "RD4",
            "model": "Afvalkalender",
        }


class RD4NextCollectionSensor(CoordinatorEntity[RD4DataUpdateCoordinator], SensorEntity):
    _attr_has_entity_name = True
    _attr_icon = "mdi:calendar-clock"

    def __init__(
        self,
        coordinator: RD4DataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_next_collection"

    @property
    def name(self) -> str:
        return "Volgende ophaling"

    @property
    def native_value(self) -> str | None:
        upcoming = self.coordinator.data.get("upcoming", {})
        if not upcoming:
            return None

        next_collection = None
        next_type = None
        for waste_type, data in upcoming.items():
            collection_date = data.get("date")
            if collection_date and (
                next_collection is None or collection_date < next_collection
            ):
                next_collection = collection_date
                next_type = waste_type

        if next_type:
            return WASTE_TYPES.get(next_type, next_type)
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        upcoming = self.coordinator.data.get("upcoming", {})
        if not upcoming:
            return {}

        next_collection = None
        next_type = None
        for waste_type, data in upcoming.items():
            collection_date = data.get("date")
            if collection_date and (
                next_collection is None or collection_date < next_collection
            ):
                next_collection = collection_date
                next_type = waste_type

        if next_type and next_collection:
            return {
                "date": next_collection.isoformat(),
                "days_until": upcoming[next_type].get("days_until"),
                "waste_type": next_type,
                "all_upcoming": {
                    wt: {"date": d["date"].isoformat(), "days_until": d["days_until"]}
                    for wt, d in upcoming.items()
                },
            }
        return {}

    @property
    def device_info(self) -> dict[str, Any]:
        postal_code = self._entry.data[CONF_POSTAL_CODE]
        house_number = self._entry.data[CONF_HOUSE_NUMBER]
        extension = self._entry.data.get(CONF_HOUSE_NUMBER_EXTENSION, "")

        address = f"{postal_code} {house_number}"
        if extension:
            address += f" {extension}"

        return {
            "identifiers": {(DOMAIN, self._entry.entry_id)},
            "name": f"RD4 {address}",
            "manufacturer": "RD4",
            "model": "Afvalkalender",
        }
