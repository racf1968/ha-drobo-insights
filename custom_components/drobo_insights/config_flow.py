"""Set up a Drobo from its NASD status endpoint."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT

from .api import DroboError, PORT, async_get_status
from .const import DEFAULT_HOST, DOMAIN

class DroboConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            try:
                data = await async_get_status(host, user_input[CONF_PORT])
            except DroboError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(data.serial)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=data.name, data={
                    CONF_HOST: host, CONF_PORT: user_input[CONF_PORT]})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_HOST, default=(user_input or {}).get(CONF_HOST, DEFAULT_HOST)): vol.All(str, vol.Length(min=1)),
                vol.Required(CONF_PORT, default=(user_input or {}).get(CONF_PORT, PORT)): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)),
            }),
            errors=errors,
        )
