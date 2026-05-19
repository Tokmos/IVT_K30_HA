from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .cloud_coordinator import IVTCloudCoordinator
from .const import CONN_CLOUD, CONF_CONNECTION_TYPE, DOMAIN
from .coordinator import IVTCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    obj = hass.data[DOMAIN][entry.entry_id]

    if entry.data.get(CONF_CONNECTION_TYPE) == CONN_CLOUD:
        coordinator: IVTCloudCoordinator = obj
        async_add_entities(
            IVTCloudSensor(coordinator, sensor_id, name, unit)
            for sensor_id, (name, unit) in coordinator.all_sensor_keys.items()
        )
    else:
        coordinator: IVTCoordinator = obj
        async_add_entities(
            IVTLocalSensor(coordinator, sensor_id, display_name)
            for sensor_id, display_name in coordinator.active_sensors.items()
        )


class IVTLocalSensor(CoordinatorEntity[IVTCoordinator], SensorEntity):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_has_entity_name = True

    def __init__(self, coordinator: IVTCoordinator, sensor_id: str, display_name: str) -> None:
        super().__init__(coordinator)
        self._sensor_id = sensor_id
        self._attr_name = display_name
        self._attr_unique_id = f"{DOMAIN}_{coordinator.config_entry.entry_id}_{sensor_id}"

    @property
    def native_value(self) -> float | None:
        return self.coordinator.data.get(self._sensor_id) if self.coordinator.data else None

    @property
    def device_info(self):
        return {
            "identifiers": {(DOMAIN, self.coordinator.config_entry.entry_id)},
            "name": "IVT Geo 600",
            "manufacturer": "IVT",
            "model": "Geo 600 (Local)",
        }


class IVTCloudSensor(CoordinatorEntity[IVTCloudCoordinator], SensorEntity):
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: IVTCloudCoordinator,
        sensor_id: str,
        display_name: str,
        unit: str | None,
    ) -> None:
        super().__init__(coordinator)
        self._sensor_id = sensor_id
        self._attr_name = display_name
        self._attr_unique_id = f"{DOMAIN}_{coordinator.config_entry.entry_id}_{sensor_id}"
        self._attr_native_unit_of_measurement = unit
        if unit == "C":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
            self._attr_state_class = SensorStateClass.MEASUREMENT
            self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
        elif unit == "%":
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif unit is None and "starts" in sensor_id:
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING

    @property
    def native_value(self) -> float | str | None:
        return self.coordinator.data.get(self._sensor_id) if self.coordinator.data else None

    @property
    def device_info(self):
        return {
            "identifiers": {(DOMAIN, self.coordinator.config_entry.entry_id)},
            "name": "IVT Geo 600",
            "manufacturer": "IVT / Bosch",
            "model": "Geo 600 + K30 (Cloud)",
        }
