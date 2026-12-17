"""One status poll for every entity."""
from datetime import timedelta
import logging

from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import DroboError, async_get_status
from .const import DOMAIN, POLL_SECONDS

_LOGGER = logging.getLogger(__name__)

class DroboCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=entry,
                         update_interval=timedelta(seconds=POLL_SECONDS))
        self.host = entry.data[CONF_HOST]
        self.port = entry.data[CONF_PORT]
        self.serial = entry.unique_id

    async def _async_update_data(self):
        try:
            data = await async_get_status(self.host, self.port)
            if data.serial != self.serial:
                raise DroboError("Different Drobo serial at configured address")
            return data
        except DroboError as exc:
            raise UpdateFailed(str(exc)) from exc
