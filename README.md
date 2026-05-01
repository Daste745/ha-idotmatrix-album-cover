# iDotMatrix Album Cover Display for Home Assistant

Uses the [iDotMatrix-HomeAssistant](https://github.com/tukies/iDotMatrix-HomeAssistant) integration to display album covers from a selected media player on an iDotMatrix pixel display.

## Usage

1. Install [iDotMatrix-HomeAssistant](https://github.com/tukies/iDotMatrix-HomeAssistant) and add an iDotMatrix device
2. Copy `__init__.py`, `config_flow.py`, `const.py`, `icons.json` and `manifest.json` into `<config_dir>/custom_components/idotmatrix_album_cover`
3. Restart Home Assistant
4. Add the "iDotMatrix Album Cover" extension via **Settings > Devices & services > Add integration**
5. In integration options, select a media player you want to display the album cover from
6. (optional) To force this integrtion to update more often, you can change `trigger_mode` (what player state needs to change) and `update_on` (album/track/anything needs to change)
7. (optional) Tweak image settings to make album covers more visible on the small display

## Support

Tested with player entities exposed by the [Jellyfin](https://www.home-assistant.io/integrations/jellyfin/) integration. The `media_player` configuration option should be generic to any player, so this should work with anything that exposes a player with an `entity_picture_local` or `entity_picture` entity.

## TODO

- [ ] Make display size configurable (or detect automatically)
- [ ] Allow selecting target iDotMatrix device
- [ ] Action to forcefully refresh displayed image
- [ ] Refresh image after changing image enhancement options
- [ ] Add integration icon
- [ ] Support multiple players (display cover from the latest playing one?)
- [ ] Support HACS
- [ ] Add diagnostic entities (last updated, etc.)
- [ ] Add pretty settings names
