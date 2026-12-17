"""Connection health, kept available so failed polls appear disconnected."""
from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from .entity import DroboEntity

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([DroboConnectivity(entry.runtime_data)])

class DroboConnectivity(DroboEntity, BinarySensorEntity):
    _attr_name = "Connectivity"
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator):
        super().__init__(coordinator, "connectivity")

    @property
    def available(self):
        return True

    @property
    def is_on(self):
        return self.coordinator.last_update_success
