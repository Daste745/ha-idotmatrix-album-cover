from __future__ import annotations

import asyncio
import io
import logging
import os
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, State, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_state_change_event
from PIL import Image, ImageEnhance, ImageOps

from .const import (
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
    DEFAULT_ATTR,
    DEFAULT_CROP_MODE,
    DEFAULT_OUT_FILE,
    DEFAULT_TRIGGER_MODE,
    DEFAULT_UPDATE_ON,
    DOMAIN,
)

log = logging.getLogger(__name__)


def _abs_url(hass: HomeAssistant, maybe_relative: str) -> str:
    if maybe_relative.startswith("/"):
        base = hass.config.internal_url or "http://127.0.0.1:8123"
        return base.rstrip("/") + maybe_relative
    return maybe_relative


def _resize_image(img: Image.Image, crop_mode: str) -> Image.Image:
    if crop_mode == "fit":
        img.thumbnail((32, 32), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 255))
        x = (32 - img.size[0]) // 2
        y = (32 - img.size[1]) // 2
        canvas.paste(img, (x, y), img)
        return canvas

    if crop_mode == "center_crop":
        w, h = img.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        img = img.crop((left, top, left + side, top + side))
        return img.resize((32, 32), Image.Resampling.LANCZOS)

    raise ValueError(f"Invalid crop_mode: {crop_mode}")


def _render_32x32_png(
    image_bytes: bytes,
    crop_mode: str,
    brightness: float,
    contrast: float,
    gamma: float,
    saturation: float,
    sharpness: float,
    posterize_bits: int,
) -> bytes:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")

    img = _resize_image(img, crop_mode)

    # Extract alpha before applying enhancements
    r, g, b, a = img.split()
    rgb = Image.merge("RGB", (r, g, b))

    if brightness != 1.0:
        rgb = ImageEnhance.Brightness(rgb).enhance(brightness)
    if contrast != 1.0:
        rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    if saturation != 1.0:
        rgb = ImageEnhance.Color(rgb).enhance(saturation)
    if sharpness != 1.0:
        rgb = ImageEnhance.Sharpness(rgb).enhance(sharpness)
    if gamma != 1.0:
        inv = 1.0 / float(gamma)
        lut = [int(pow(i / 255.0, inv) * 255.0 + 0.5) for i in range(256)]
        rgb = rgb.point(lut * 3)

    if posterize_bits >= 2 and posterize_bits <= 8:
        rgb = ImageOps.posterize(rgb, int(posterize_bits))

    # Re-attach alpha
    img = Image.merge("RGBA", (*rgb.split(), a))

    out = io.BytesIO()
    img.save(out, format="PNG", optimize=True)
    return out.getvalue()


def _get_media_player_signature(player_state: State, url: str, update_on: str) -> tuple | None:
    if update_on == "track":
        return (
            "track",
            player_state.attributes.get("media_content_id") or "",
            url,
        )

    if update_on == "album":
        album_name = player_state.attributes.get("media_album_name") or ""
        album_artist = (
            player_state.attributes.get("media_album_artist")
            or player_state.attributes.get("media_artist")
            or ""
        )
        return ("album", album_artist, album_name, url)

    if update_on == "always":
        return None

    raise ValueError(f"Invalid update_on value: {update_on}")


async def idotmatrix_set_face(hass: HomeAssistant) -> None:
    await hass.services.async_call(
        "idotmatrix",
        "set_face",
        {
            "face": {
                "layers": [
                    {
                        "id": "cover",
                        "type": "image",
                        "image_path": "now_playing.png",
                        "x": 0,
                        "y": 0,
                        "width": 32,
                        "height": 32,
                    }
                ]
            }
        },
        blocking=False,
    )


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})

    runtime: dict[str, Any] = {
        "unsub": None,
        "lock": asyncio.Lock(),
        "last_media_id": None,
        "last_signature": None,
        "update_fn": None,
    }
    hass.data[DOMAIN] = runtime

    async def _apply_listener() -> None:
        """(Re)subscribe based on current options"""

        # Unsubscribe existing listener
        if runtime.get("unsub"):
            runtime["unsub"]()
            runtime["unsub"] = None

        opts = {**entry.data, **entry.options}

        media_player = opts.get(CONF_MEDIA_PLAYER)
        attr = opts.get(CONF_ATTR, DEFAULT_ATTR)
        out_file = opts.get(CONF_OUT_FILE, DEFAULT_OUT_FILE)
        crop_mode = opts.get(CONF_CROP_MODE, DEFAULT_CROP_MODE)
        trigger_mode = opts.get(CONF_TRIGGER_MODE, DEFAULT_TRIGGER_MODE)
        update_on = opts.get(CONF_UPDATE_ON, DEFAULT_UPDATE_ON)

        brightness = float(opts.get(CONF_BRIGHTNESS, 1.0))
        contrast = float(opts.get(CONF_CONTRAST, 1.0))
        gamma = float(opts.get(CONF_GAMMA, 1.0))
        saturation = float(opts.get(CONF_SATURATION, 1.0))
        sharpness = float(opts.get(CONF_SHARPNESS, 1.0))
        posterize_bits = int(opts.get(CONF_POSTERIZE_BITS, 0))

        if not media_player:
            log.error("%s: media_player option missing", DOMAIN)
            return

        out_path = hass.config.path(out_file)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)

        session = async_get_clientsession(hass)

        async def _update(*, force: bool = False) -> None:
            media_player_state = hass.states.get(media_player)
            if not media_player_state:
                return

            media_id = media_player_state.attributes.get("media_content_id")
            if (
                not force
                and trigger_mode == "media_content_id"
                and media_id
                # Skip if media ID hasn't changed
                and media_id == runtime.get("last_media_id")
            ):
                return

            cover = media_player_state.attributes.get(attr)
            if not isinstance(cover, str) or not cover:
                runtime["last_media_id"] = media_id
                return

            url = _abs_url(hass, cover)

            signature = _get_media_player_signature(media_player_state, url, update_on)

            async with runtime["lock"]:
                try:
                    if (
                        not force
                        and update_on != "always"
                        # Skip if track signature hasn't changed
                        and signature == runtime.get("last_signature")
                    ):
                        return

                    async with session.get(url) as resp:
                        if resp.status != 200:
                            log.warning("Cover fetch failed (%s): %s", resp.status, url)
                            return
                        image_bytes = await resp.read()

                    processed_image = await hass.async_add_executor_job(
                        _render_32x32_png,
                        image_bytes,
                        crop_mode,
                        brightness,
                        contrast,
                        gamma,
                        saturation,
                        sharpness,
                        posterize_bits,
                    )

                    tmp_path = out_path + ".tmp"
                    with open(tmp_path, "wb") as f:
                        f.write(processed_image)
                    os.replace(tmp_path, out_path)

                    await idotmatrix_set_face(hass)

                    runtime["last_media_id"] = media_id
                    if update_on != "always":
                        runtime["last_signature"] = signature

                    log.debug("Updated iDotMatrix cover from %s", url)

                except Exception:
                    log.exception("Cover update failed")

        @callback
        def _on_event(event) -> None:
            if trigger_mode == "media_content_id":
                old = event.data.get("old_state")
                new = event.data.get("new_state")
                old_id = getattr(old, "attributes", {}).get("media_content_id") if old else None
                new_id = getattr(new, "attributes", {}).get("media_content_id") if new else None
                if old_id == new_id:
                    return

            hass.async_create_task(_update())

        runtime["unsub"] = async_track_state_change_event(hass, [media_player], _on_event)
        runtime["update_fn"] = _update

        # Run once right away
        hass.async_create_task(_update())

    async def _options_updated(hass: HomeAssistant, updated_entry: ConfigEntry) -> None:
        await _apply_listener()

    async def _update_now_handler(_call: ServiceCall) -> None:
        """Handle the update_now service call to force update the cover."""
        update_fn = runtime.get("update_fn")
        if update_fn:
            hass.async_create_task(update_fn(force=True))

    entry.async_on_unload(entry.add_update_listener(_options_updated))
    hass.services.async_register(
        DOMAIN,
        "update_now",
        _update_now_handler,
        schema=vol.Schema({}),
    )

    await _apply_listener()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    runtime = hass.data.get(DOMAIN) or {}

    unsub = runtime.get("unsub")
    if unsub:
        unsub()

    hass.data.pop(DOMAIN, None)
    return True
