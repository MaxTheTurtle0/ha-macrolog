"""Optional drink shortcuts for dashboards and automations."""

from homeassistant.components.button import ButtonEntity

from . import MacroLogEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    if coordinator.data["allowWater"]:
        async_add_entities(WaterButton(coordinator, amount) for amount in (250, 500))


class WaterButton(MacroLogEntity, ButtonEntity):
    _attr_icon = "mdi:cup-water"

    def __init__(self, coordinator, amount):
        super().__init__(coordinator, f"log_water_{amount}")
        self._amount = amount

    async def async_press(self):
        await self.coordinator.log_water(self._amount)
