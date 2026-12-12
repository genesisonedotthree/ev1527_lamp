from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import EV1527LampController
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    controller: EV1527LampController = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([EV1527CalibrateButton(controller, entry)])


class EV1527CalibrateButton(ButtonEntity):
    _attr_has_entity_name = True
    _attr_name = "Kalibrieren (Startzustand)"
    _attr_translation_key = "calibrate"
    _attr_icon = "mdi:sync"

    def __init__(self, controller: EV1527LampController, entry: ConfigEntry) -> None:
        self._ctrl = controller
        self._attr_unique_id = f"{entry.entry_id}_calibrate"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=controller.name,
        )

    async def async_press(self) -> None:
        """Setzt die Lampe in HA auf An, Warmweiß, Stufe 3 (ohne Funkbefehl)."""
        self._ctrl.calibrate_to_default()
