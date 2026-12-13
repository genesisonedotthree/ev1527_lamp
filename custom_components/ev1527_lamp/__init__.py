from __future__ import annotations

import asyncio
import logging
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME, Platform
from homeassistant.core import HomeAssistant

from .const import (
    CONF_BASE_ADDRESS,
    CONF_ENTITY_ID,
    CONF_ESPHOME_SERVICE,
    CONF_SENDER_TYPE,
    DEFAULT_BASE_ADDRESS,
    DOMAIN,
    SENDER_BROADLINK,
    SENDER_ESPHOME,
    SENDER_RFLINK,
    SENDER_RFLINK_UI,
    encode_ev1527_rf_protocol,
    get_24bit_code,
    get_broadlink_b64,
    get_rflink_id,
    get_rflink_ui_command,
)

_LOGGER = logging.getLogger(__name__)
PLATFORMS: list[Platform] = [Platform.LIGHT, Platform.BUTTON]

class EV1527LampController:
    """Zentraler Controller pro Lampe für Zustand und Funk-Versand."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.name: str = entry.data[CONF_NAME]
        self.sender_type: str = entry.data[CONF_SENDER_TYPE]
        self.target_entity: str | None = entry.data.get(CONF_ENTITY_ID)
        self.esphome_service: str | None = entry.data.get(CONF_ESPHOME_SERVICE)
        self.base_address: int = (
            int(entry.data.get(CONF_BASE_ADDRESS, DEFAULT_BASE_ADDRESS), 16)
            if isinstance(entry.data.get(CONF_BASE_ADDRESS), str)
            else DEFAULT_BASE_ADDRESS
        )

        self._send_lock = asyncio.Lock()
        self.light_entity = None

        self.is_on: bool = False
        self.brightness_step: int = 3
        self.color_mode: str = "color_temp"
        self.color_temp_kelvin: int = 2700
        self.hs_color: tuple[float, float] = (0.0, 100.0)
        self.effect: str | None = None

    async def async_send_key(self, key_name: str) -> None:
        """Sendet eine Taste über den gewählten RF-Sender (mit Warteschlange)."""
        async with self._send_lock:
            if self.sender_type == SENDER_RFLINK:
                device_id = get_rflink_id(key_name, self.base_address)
                await self.hass.services.async_call(
                    "rflink",
                    "send_command",
                    {"device_id": device_id, "command": "on"},
                    blocking=True,
                )

            elif self.sender_type == SENDER_RFLINK_UI and self.target_entity:
                cmd_str = get_rflink_ui_command(key_name, self.base_address)
                await self.hass.services.async_call(
                    "rflink_ui",
                    "send_command",
                    {
                        "protocol": "EV1527",
                        "command": cmd_str,
                    },
                    target={"entity_id": self.target_entity},
                    blocking=True,
                )

            elif self.sender_type == SENDER_BROADLINK and self.target_entity:
                b64_code = get_broadlink_b64(key_name, self.base_address)
                await self.hass.services.async_call(
                    "remote",
                    "send_command",
                    {
                        "entity_id": self.target_entity,
                        "command": f"b64:{b64_code}",
                    },
                    blocking=True,
                )

            elif self.sender_type == SENDER_ESPHOME and self.target_entity:
                from homeassistant.components import radio_frequency

                rf_command = encode_ev1527_rf_protocol(key_name, self.base_address)
                if hasattr(radio_frequency, "async_send_command"):
                    await radio_frequency.async_send_command(
                        self.hass, self.target_entity, rf_command
                    )
                else:
                    await self.hass.services.async_call(
                        "radio_frequency",
                        "send_command",
                        {"command": rf_command},
                        target={"entity_id": self.target_entity},
                        blocking=True,
                    )


            await asyncio.sleep(0.32)

    
    def calibrate_to_default(self) -> None:
        """Synchronisiert interne Werte auf Startzustand (Ein, Warmweiß, Stufe 3) ohne Funk."""
        self.is_on = True
        self.brightness_step = 3
        self.color_mode = "color_temp"
        self.color_temp_kelvin = 2700
        self.effect = None
        if self.light_entity:
            self.light_entity.async_write_ha_state()

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = EV1527LampController(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok

    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
