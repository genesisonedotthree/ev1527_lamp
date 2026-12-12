from __future__ import annotations

from typing import Any
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.helpers import selector

from .const import (
    CONF_BASE_ADDRESS,
    CONF_ENTITY_ID,
    CONF_ESPHOME_SERVICE,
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
            if user_input[CONF_SENDER_TYPE] == SENDER_RFLINK:
                return self.async_create_entry(
                    title=self._user_input[CONF_NAME],
                    data=self._user_input,
                )
            return await self.async_step_sender_details()

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default="Akku-Lampe"): str,
                vol.Required(CONF_SENDER_TYPE, default=SENDER_RFLINK_UI): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            {"value": SENDER_RFLINK_UI, "label": "RFLink UI (HACS)"},
                            {"value": SENDER_RFLINK, "label": "RFLink (Legacy YAML)"},
                            {"value": SENDER_BROADLINK, "label": "Broadlink RM4 Pro (remote.*)"},
                            {"value": SENDER_ESPHOME, "label": "ESPHome RF-Blaster (esphome.* Aktion)"},
                        ],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Optional(CONF_BASE_ADDRESS, default="015130"): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_sender_details(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            self._user_input.update(user_input)
            return self.async_create_entry(
                title=self._user_input[CONF_NAME],
                data=self._user_input,
            )

        sender = self._user_input[CONF_SENDER_TYPE]
        if sender == SENDER_RFLINK_UI:
            schema = vol.Schema(
                {
                    vol.Required(CONF_ENTITY_ID): selector.EntitySelector(
                        selector.EntitySelectorConfig(
                            integration="rflink_ui",
                            domain="radio_frequency",
                            )
                    )
                }
            )
        elif sender == SENDER_BROADLINK:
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
        else:
            schema = vol.Schema(
                {
                    vol.Required(CONF_ESPHOME_SERVICE, default="esphome.rf_bridge_send_raw"): str
                }
            )

        return self.async_show_form(step_id="sender_details", data_schema=schema)
