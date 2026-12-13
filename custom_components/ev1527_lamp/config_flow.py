from __future__ import annotations

from typing import Any
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.helpers import selector

from .const import (
    CONF_BASE_ADDRESS,
    CONF_ENTITY_ID,
    CONF_SENDER_TYPE,
    DOMAIN,
    SENDER_BROADLINK,
    SENDER_ESPHOME,
    SENDER_RFLINK,
    SENDER_RFLINK_UI,
)

class EV1527LampConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._user_input: dict[str, Any] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            self._user_input.update(user_input)
            sender = user_input[CONF_SENDER_TYPE]
            if sender == SENDER_RFLINK:
                return self.async_create_entry(
                    title=self._user_input[CONF_NAME],
                    data=self._user_input,
                )
            if sender == SENDER_RFLINK_UI:
                return await self.async_step_rflink_ui_details()
            if sender == SENDER_BROADLINK:
                return await self.async_step_broadlink_details()
            return await self.async_step_native_rf_details()

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default="Akku-StehLampe"): str,
                vol.Required(CONF_SENDER_TYPE, default=SENDER_ESPHOME): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            SENDER_ESPHOME,
                            SENDER_RFLINK_UI,
                            SENDER_BROADLINK,
                            SENDER_RFLINK,
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                        translation_key="sender_type",
                    )
                ),
                vol.Optional(CONF_BASE_ADDRESS, default="015130"): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_native_rf_details(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            self._user_input.update(user_input)
            return self.async_create_entry(
                title=self._user_input[CONF_NAME],
                data=self._user_input,
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_ENTITY_ID): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="radio_frequency")
                )
            }
        )
        return self.async_show_form(step_id="native_rf_details", data_schema=schema)

    async def async_step_rflink_ui_details(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            self._user_input.update(user_input)
            return self.async_create_entry(
                title=self._user_input[CONF_NAME],
                data=self._user_input,
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_ENTITY_ID): selector.EntitySelector(
                    selector.EntitySelectorConfig(
                        domain="radio_frequency",
                        integration="rflink_ui",
                    )
                )
            }
        )
        return self.async_show_form(step_id="rflink_ui_details", data_schema=schema)

    async def async_step_broadlink_details(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            self._user_input.update(user_input)
            return self.async_create_entry(
                title=self._user_input[CONF_NAME],
                data=self._user_input,
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_ENTITY_ID): selector.EntitySelector(
                    selector.EntitySelectorConfig(
                        integration="broadlink",
                        domain="remote",
                    )
                )
            }
        )
        return self.async_show_form(step_id="broadlink_details", data_schema=schema)etails", data_schema=schema)
