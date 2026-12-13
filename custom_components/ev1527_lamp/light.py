from __future__ import annotations

from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_EFFECT,
    ATTR_HS_COLOR,
    ColorMode,
    LightEntity,
    LightEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import EV1527LampController
from .const import DOMAIN, HUE_TO_KEY


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    controller: EV1527LampController = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([EV1527LampLight(controller, entry)])


class EV1527LampLight(LightEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_name = None
    _attr_supported_color_modes = {ColorMode.COLOR_TEMP, ColorMode.HS}
    _attr_supported_features = LightEntityFeature.EFFECT
    _attr_effect_list = ["Auto Loop"]
    _attr_min_color_temp_kelvin = 2700
    _attr_max_color_temp_kelvin = 6500
    _attr_assumed_state = True

    def __init__(self, controller: EV1527LampController, entry: ConfigEntry) -> None:
        self._ctrl = controller
        self._ctrl.light_entity = self
        self._attr_unique_id = f"{entry.entry_id}_light"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=controller.name,
            manufacturer="Generic EV1527",
            model="24-Key RGB+CCT Rechargeable Lamp",
        )

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last_state := await self.async_get_last_state()) is not None:
            self._ctrl.is_on = last_state.state == "on"
            attrs = last_state.attributes
            if (bri := attrs.get(ATTR_BRIGHTNESS)) is not None:
                self._ctrl.brightness_step = max(1, min(6, round((bri - 1) / 254 * 5) + 1))
            if (kelvin := attrs.get(ATTR_COLOR_TEMP_KELVIN)) is not None:
                self._ctrl.color_temp_kelvin = int(kelvin)
            if (hs := attrs.get(ATTR_HS_COLOR)) is not None:
                self._ctrl.hs_color = (float(hs[0]), float(hs[1]))
            if (cm := attrs.get("color_mode")) in (ColorMode.COLOR_TEMP, ColorMode.HS):
                self._ctrl.color_mode = cm
            self._ctrl.effect = attrs.get(ATTR_EFFECT)

    @property
    def is_on(self) -> bool:
        return self._ctrl.is_on

    @property
    def brightness(self) -> int:
        # Rechnet Stufe 1..6 sauber auf 1..255 um
        return round(((self._ctrl.brightness_step - 1) / 5) * 254 + 1)

    @property
    def color_mode(self) -> ColorMode:
        return ColorMode.HS if self._ctrl.color_mode == "hs" else ColorMode.COLOR_TEMP

    @property
    def color_temp_kelvin(self) -> int:
        return self._ctrl.color_temp_kelvin

    @property
    def hs_color(self) -> tuple[float, float]:
        return self._ctrl.hs_color

    @property
    def effect(self) -> str | None:
        return self._ctrl.effect

    async def async_turn_on(self, **kwargs: Any) -> None:
        # 1. Einschalten (nur funken, wenn aktuell aus)
        if not self._ctrl.is_on:
            await self._ctrl.async_send_key("power")
            self._ctrl.is_on = True

        # 2. Helligkeit anpassen (6 Stufen, Differenz als Klicks senden)
        if ATTR_BRIGHTNESS in kwargs:
            target_step = max(1, min(6, round((kwargs[ATTR_BRIGHTNESS] - 1) / 254 * 5) + 1))
            diff = target_step - self._ctrl.brightness_step
            if diff > 0:
                for _ in range(diff):
                    await self._ctrl.async_send_key("bright_up")
            elif diff < 0:
                for _ in range(abs(diff)):
                    await self._ctrl.async_send_key("bright_down")
            self._ctrl.brightness_step = target_step

        # 3. Farbe setzen (15 Tasten über Hue-Winkel)
        if ATTR_HS_COLOR in kwargs:
            hue, sat = kwargs[ATTR_HS_COLOR]
            key_name = "red"
            for max_hue, mapped_key in HUE_TO_KEY:
                if hue < max_hue:
                    key_name = mapped_key
                    break
            await self._ctrl.async_send_key(key_name)
            self._ctrl.hs_color = (hue, sat)
            self._ctrl.color_mode = "hs"
            self._ctrl.effect = None

        # 4. Weißton setzen (CW = 6500K, M = 4000K, WW = 2700K)
        if ATTR_COLOR_TEMP_KELVIN in kwargs:
            kelvin = int(kwargs[ATTR_COLOR_TEMP_KELVIN])
            if kelvin >= 5000:
                await self._ctrl.async_send_key("cw")
                self._ctrl.color_temp_kelvin = 6500
            elif kelvin >= 3300:
                await self._ctrl.async_send_key("nw")
                self._ctrl.color_temp_kelvin = 4000
            else:
                await self._ctrl.async_send_key("ww")
                self._ctrl.color_temp_kelvin = 2700
            self._ctrl.color_mode = "color_temp"
            self._ctrl.effect = None

        # 5. Effekt "Auto Loop"
        if ATTR_EFFECT in kwargs and kwargs[ATTR_EFFECT] == "Auto Loop":
            await self._ctrl.async_send_key("loop")
            self._ctrl.effect = "Auto Loop"

        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        if self._ctrl.is_on:
            await self._ctrl.async_send_key("power")
            self._ctrl.is_on = False
            self.async_write_ha_state()


