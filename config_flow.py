from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import selector

from .const import (
    ATTR_CHOICES,
    CONF_ATTR,
    CONF_BRIGHTNESS,
    CONF_CONTRAST,
    CONF_CROP_MODE,
    CONF_GAMMA,
    CONF_MEDIA_PLAYER,
    CONF_OUT_FILE,
    CONF_POSTERIZE_BITS,
    CONF_SATURATION,
    CONF_SHARPNESS,
    CONF_TRIGGER_MODE,
    CONF_UPDATE_ON,
    CROP_CHOICES,
    DEFAULT_ATTR,
    DEFAULT_BRIGHTNESS,
    DEFAULT_CONTRAST,
    DEFAULT_CROP_MODE,
    DEFAULT_GAMMA,
    DEFAULT_OUT_FILE,
    DEFAULT_POSTERIZE_BITS,
    DEFAULT_SATURATION,
    DEFAULT_SHARPNESS,
    DEFAULT_TRIGGER_MODE,
    DEFAULT_UPDATE_ON,
    DOMAIN,
    TRIGGER_CHOICES,
    UPDATE_ON_CHOICES,
)


class CoverToIDotMatrixConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        if user_input is not None:
            return self.async_create_entry(
                title="Cover to iDotMatrix",
                data={
                    CONF_MEDIA_PLAYER: user_input[CONF_MEDIA_PLAYER],
                },
                options={
                    CONF_ATTR: user_input.get(CONF_ATTR, DEFAULT_ATTR),
                    CONF_OUT_FILE: user_input.get(CONF_OUT_FILE, DEFAULT_OUT_FILE),
                    CONF_CROP_MODE: user_input.get(CONF_CROP_MODE, DEFAULT_CROP_MODE),
                    CONF_TRIGGER_MODE: user_input.get(CONF_TRIGGER_MODE, DEFAULT_TRIGGER_MODE),
                    CONF_UPDATE_ON: user_input.get(CONF_UPDATE_ON, DEFAULT_UPDATE_ON),
                },
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_MEDIA_PLAYER): selector({"entity": {"domain": "media_player"}}),
                vol.Optional(CONF_ATTR, default=DEFAULT_ATTR): vol.In(ATTR_CHOICES),
                vol.Optional(CONF_CROP_MODE, default=DEFAULT_CROP_MODE): vol.In(CROP_CHOICES),
                vol.Optional(CONF_TRIGGER_MODE, default=DEFAULT_TRIGGER_MODE): vol.In(
                    TRIGGER_CHOICES
                ),
                vol.Optional(CONF_OUT_FILE, default=DEFAULT_OUT_FILE): str,
                vol.Optional(CONF_UPDATE_ON, default=DEFAULT_UPDATE_ON): vol.In(UPDATE_ON_CHOICES),
                vol.Optional(CONF_BRIGHTNESS, default=DEFAULT_BRIGHTNESS): vol.Coerce(float),
                vol.Optional(CONF_CONTRAST, default=DEFAULT_CONTRAST): vol.Coerce(float),
                vol.Optional(CONF_GAMMA, default=DEFAULT_GAMMA): vol.Coerce(float),
                vol.Optional(CONF_SATURATION, default=DEFAULT_SATURATION): vol.Coerce(float),
                vol.Optional(CONF_SHARPNESS, default=DEFAULT_SHARPNESS): vol.Coerce(float),
                vol.Optional(CONF_POSTERIZE_BITS, default=DEFAULT_POSTERIZE_BITS): vol.Coerce(int),
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry):
        return CoverToIDotMatrixOptionsFlow(config_entry)


class CoverToIDotMatrixOptionsFlow(OptionsFlow):
    def __init__(self, entry: ConfigEntry):
        self.entry = entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        opts = self.entry.options

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_MEDIA_PLAYER,
                    default=self.entry.data.get(CONF_MEDIA_PLAYER),
                ): selector({"entity": {"domain": "media_player"}}),
                vol.Optional(CONF_ATTR, default=opts.get(CONF_ATTR, DEFAULT_ATTR)): vol.In(
                    ATTR_CHOICES
                ),
                vol.Optional(
                    CONF_CROP_MODE,
                    default=opts.get(CONF_CROP_MODE, DEFAULT_CROP_MODE),
                ): vol.In(CROP_CHOICES),
                vol.Optional(
                    CONF_TRIGGER_MODE,
                    default=opts.get(CONF_TRIGGER_MODE, DEFAULT_TRIGGER_MODE),
                ): vol.In(TRIGGER_CHOICES),
                vol.Optional(
                    CONF_OUT_FILE,
                    default=opts.get(CONF_OUT_FILE, DEFAULT_OUT_FILE),
                ): str,
                vol.Optional(
                    CONF_BRIGHTNESS,
                    default=opts.get(CONF_BRIGHTNESS, DEFAULT_BRIGHTNESS),
                ): vol.Coerce(float),
                vol.Optional(
                    CONF_CONTRAST,
                    default=opts.get(CONF_CONTRAST, DEFAULT_CONTRAST),
                ): vol.Coerce(float),
                vol.Optional(
                    CONF_GAMMA,
                    default=opts.get(CONF_GAMMA, DEFAULT_GAMMA),
                ): vol.Coerce(float),
                vol.Optional(
                    CONF_SATURATION,
                    default=opts.get(CONF_SATURATION, DEFAULT_SATURATION),
                ): vol.Coerce(float),
                vol.Optional(
                    CONF_SHARPNESS,
                    default=opts.get(CONF_SHARPNESS, DEFAULT_SHARPNESS),
                ): vol.Coerce(float),
                vol.Optional(
                    CONF_POSTERIZE_BITS,
                    default=opts.get(CONF_POSTERIZE_BITS, DEFAULT_POSTERIZE_BITS),
                ): vol.Coerce(int),
                vol.Optional(
                    CONF_UPDATE_ON,
                    default=opts.get(CONF_UPDATE_ON, DEFAULT_UPDATE_ON),
                ): vol.In(UPDATE_ON_CHOICES),
            }
        )

        return self.async_show_form(step_id="init", data_schema=schema)
