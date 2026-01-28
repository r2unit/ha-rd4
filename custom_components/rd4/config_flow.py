from __future__ import annotations

import logging
import re
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import RD4AddressNotFoundError, RD4Api, RD4ConnectionError
from .const import (
    CONF_HOUSE_NUMBER,
    CONF_HOUSE_NUMBER_EXTENSION,
    CONF_POSTAL_CODE,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

POSTAL_CODE_REGEX = re.compile(r"^\d{4}\s?[A-Za-z]{2}$")


def validate_postal_code(postal_code: str) -> str:
    postal_code = postal_code.strip().upper()
    if not POSTAL_CODE_REGEX.match(postal_code):
        raise vol.Invalid("Invalid postal code format")
    if " " not in postal_code and len(postal_code) == 6:
        postal_code = f"{postal_code[:4]} {postal_code[4:]}"
    return postal_code


STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_POSTAL_CODE): str,
        vol.Required(CONF_HOUSE_NUMBER): str,
        vol.Optional(CONF_HOUSE_NUMBER_EXTENSION, default=""): str,
    }
)


async def validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    postal_code = validate_postal_code(data[CONF_POSTAL_CODE])
    house_number = data[CONF_HOUSE_NUMBER].strip()
    house_number_extension = data.get(CONF_HOUSE_NUMBER_EXTENSION, "").strip() or None

    api = RD4Api(
        session=async_get_clientsession(hass),
        postal_code=postal_code,
        house_number=house_number,
        house_number_extension=house_number_extension,
    )

    await api.async_validate_address()

    title = f"RD4 {postal_code} {house_number}"
    if house_number_extension:
        title += f" {house_number_extension}"

    return {
        "title": title,
        CONF_POSTAL_CODE: postal_code,
        CONF_HOUSE_NUMBER: house_number,
        CONF_HOUSE_NUMBER_EXTENSION: house_number_extension,
    }


class RD4ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                info = await validate_input(self.hass, user_input)
            except vol.Invalid:
                errors["base"] = "invalid_postal_code"
            except RD4ConnectionError:
                errors["base"] = "cannot_connect"
            except RD4AddressNotFoundError:
                errors["base"] = "address_not_found"
            except Exception:
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(
                    f"{info[CONF_POSTAL_CODE]}_{info[CONF_HOUSE_NUMBER]}_{info[CONF_HOUSE_NUMBER_EXTENSION] or ''}"
                )
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=info["title"],
                    data={
                        CONF_POSTAL_CODE: info[CONF_POSTAL_CODE],
                        CONF_HOUSE_NUMBER: info[CONF_HOUSE_NUMBER],
                        CONF_HOUSE_NUMBER_EXTENSION: info[CONF_HOUSE_NUMBER_EXTENSION],
                    },
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )
