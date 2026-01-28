from __future__ import annotations

from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_HOUSE_NUMBER,
    CONF_HOUSE_NUMBER_EXTENSION,
    CONF_POSTAL_CODE,
    DOMAIN,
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
    async_add_entities([RD4WasteCalendar(coordinator=coordinator, entry=entry)])


class RD4WasteCalendar(CoordinatorEntity[RD4DataUpdateCoordinator], CalendarEntity):
    _attr_has_entity_name = True
    _attr_icon = "mdi:trash-can"

    def __init__(
        self,
        coordinator: RD4DataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_calendar"
        self._events: list[CalendarEvent] = []

    @property
    def name(self) -> str:
        return "Afvalkalender"

    @property
    def event(self) -> CalendarEvent | None:
        upcoming = self.coordinator.data.get("upcoming", {})
        if not upcoming:
            return None

        next_date = None
        next_types: list[str] = []

        for waste_type, data in upcoming.items():
            collection_date = data.get("date")
            if collection_date:
                if next_date is None or collection_date < next_date:
                    next_date = collection_date
                    next_types = [waste_type]
                elif collection_date == next_date:
                    next_types.append(waste_type)

        if next_date and next_types:
            type_names = [WASTE_TYPES.get(t, t) for t in next_types]
            summary = ", ".join(type_names)
            return CalendarEvent(
                start=next_date,
                end=next_date + timedelta(days=1),
                summary=f"Afval: {summary}",
                description=f"Ophaaldag voor: {summary}",
            )

        return None

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        events: list[CalendarEvent] = []

        try:
            current_year = start_date.year
            end_year = end_date.year

            all_collections = []
            for year in range(current_year, end_year + 1):
                collections = await self.coordinator.api.async_get_waste_calendar(year)
                all_collections.extend(collections)

            date_collections: dict[str, list[str]] = {}
            for item in all_collections:
                date_str = item.get("date")
                waste_type = item.get("type")
                if date_str and waste_type:
                    if date_str not in date_collections:
                        date_collections[date_str] = []
                    if waste_type not in date_collections[date_str]:
                        date_collections[date_str].append(waste_type)

            for date_str, waste_types in date_collections.items():
                try:
                    event_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                except ValueError:
                    continue

                if start_date.date() <= event_date <= end_date.date():
                    type_names = [WASTE_TYPES.get(t, t) for t in waste_types]
                    summary = ", ".join(type_names)
                    events.append(
                        CalendarEvent(
                            start=event_date,
                            end=event_date + timedelta(days=1),
                            summary=f"Afval: {summary}",
                            description=f"Ophaaldag voor: {summary}",
                        )
                    )

        except Exception as err:
            _LOGGER.error("Error fetching calendar events: %s", err)

        return sorted(events, key=lambda e: e.start)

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
