"""Daily totals, targets and latest measurements."""

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.util.dt import parse_datetime

from . import MacroLogEntity

UNITS = {"calories": "kcal", "protein": "g", "carbs": "g", "fat": "g", "water": "mL"}
SENSORS = {
    **UNITS,
    **{f"{k}_goal": u for k, u in UNITS.items()},
    "calories_remaining": "kcal",
    "weight": "kg",
    "streak": "d",
    "last_meal": None,
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        MacroLogSensor(entry.runtime_data, key, unit) for key, unit in SENSORS.items()
    )


class MacroLogSensor(MacroLogEntity, SensorEntity):
    def __init__(self, coordinator, key, unit):
        super().__init__(coordinator, key)
        self._key = key
        self._attr_native_unit_of_measurement = unit
        if key == "last_meal":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
        elif key == "weight":
            self._attr_device_class = SensorDeviceClass.WEIGHT

    @property
    def native_value(self):
        value = self.coordinator.data["values"].get(self._key)
        if self._key == "last_meal":
            return parse_datetime(value) if value else None
        return round(value, 2) if isinstance(value, (int, float)) else None
