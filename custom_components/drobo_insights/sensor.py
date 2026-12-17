"""Capacity and slot sensors."""
from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.const import PERCENTAGE, UnitOfInformation
from .entity import DroboEntity

async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    sensors = [
        DroboSensor(c, "health", "Health", lambda d: d.health, icon="mdi:shield-check"),
        DroboSensor(c, "total", "Protected capacity", lambda d: d.total, size=True),
        DroboSensor(c, "used", "Used capacity", lambda d: d.used, size=True),
        DroboSensor(c, "free", "Free capacity", lambda d: d.free, size=True),
        DroboSensor(c, "utilization", "Storage utilization", lambda d: d.utilization, percent=True),
        DroboSensor(c, "disks", "Installed disks", lambda d: sum(s.capacity > 0 for s in d.slots if d.model != "Drobo 5N" or s.number < 5), icon="mdi:harddisk"),
        DroboSensor(c, "relayout", "Relayout remaining (raw)", lambda d: d.relayout, icon="mdi:progress-clock"),
        DroboSensor(c, "firmware", "Firmware", lambda d: d.firmware),
    ]
    sensors.extend(DroboSlotSensor(c, slot.number) for slot in c.data.slots)
    async_add_entities(sensors)

class DroboSensor(DroboEntity, SensorEntity):
    def __init__(self, c, key, name, getter, *, size=False, percent=False, icon=None):
        super().__init__(c, key)
        self._attr_name = name
        self.getter = getter
        if icon:
            self._attr_icon = icon
        if size:
            self._attr_device_class = SensorDeviceClass.DATA_SIZE
            self._attr_native_unit_of_measurement = UnitOfInformation.BYTES
            self._attr_state_class = SensorStateClass.MEASUREMENT
        if percent:
            self._attr_native_unit_of_measurement = PERCENTAGE
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self):
        return self.getter(self.coordinator.data)

    @property
    def extra_state_attributes(self):
        if self._attr_name == "Health":
            data = self.coordinator.data
            return {"raw_status": data.status,
                    "warning_threshold_percent": data.warning_threshold,
                    "critical_threshold_percent": data.critical_threshold}
        return None

class DroboSlotSensor(DroboEntity, SensorEntity):
    _attr_icon = "mdi:harddisk"

    def __init__(self, c, number):
        super().__init__(c, f"slot_{number}")
        self.number = number
        self._attr_name = "mSATA accelerator" if c.data.model == "Drobo 5N" and number == 5 else f"Bay {number + 1}"

    @property
    def slot(self):
        return next((s for s in self.coordinator.data.slots if s.number == self.number), None)

    @property
    def native_value(self):
        return self.slot.status if self.slot else None

    @property
    def extra_state_attributes(self):
        s = self.slot
        if not s:
            return None
        return {"slot_number": s.number, "raw_status": s.code,
                "capacity_bytes": s.capacity, "model": s.model or None,
                "firmware": s.firmware or None, "disk_serial": s.serial or None,
                "reported_error_count": s.errors}
