"""MacroLog for Home Assistant."""

import logging
from datetime import timedelta

from homeassistant.const import CONF_API_KEY, Platform
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
    UpdateFailed,
)

from .api import DOMAIN, Client, InvalidKey, Unavailable

PLATFORMS = [Platform.SENSOR, Platform.BUTTON]


class Coordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        super().__init__(
            hass,
            logging.getLogger(__name__),
            name=DOMAIN,
            config_entry=entry,
            update_interval=timedelta(minutes=5),
            always_update=False,
        )
        self.client = Client(async_get_clientsession(hass), entry.data[CONF_API_KEY])

    async def _async_update_data(self):
        try:
            data = await self.client.summary(self.hass.config.time_zone)
            if data["accountId"] != self.config_entry.unique_id:
                raise InvalidKey
            return data
        except InvalidKey as err:
            raise ConfigEntryAuthFailed from err
        except Unavailable as err:
            raise UpdateFailed("MacroLog unavailable") from err

    async def log_water(self, amount):
        if not self.data["allowWater"]:
            raise HomeAssistantError("Water logging is disabled")
        try:
            await self.client.log_water(self.hass.config.time_zone, amount)
        except (InvalidKey, Unavailable) as err:
            raise HomeAssistantError(
                "Could not confirm water entry. Check MacroLog before retrying."
            ) from err
        await self.async_request_refresh()


class MacroLogEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key):
        super().__init__(coordinator)
        uid = coordinator.config_entry.unique_id
        self._attr_unique_id = f"{uid}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, uid)},
            name="MacroLog",
            manufacturer="MacroLog",
            entry_type=DeviceEntryType.SERVICE,
        )


async def async_setup_entry(hass, entry):
    coordinator = Coordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
