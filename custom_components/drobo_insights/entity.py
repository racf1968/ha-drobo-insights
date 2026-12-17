"""Shared device identity."""
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN

class DroboEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key):
        super().__init__(coordinator)
        data = coordinator.data
        self._attr_unique_id = f"{data.serial}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, data.serial)},
            name=data.name,
            manufacturer="Drobo",
            model=data.model,
            sw_version=data.firmware,
            serial_number=data.serial,
        )
