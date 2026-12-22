"""Configure MacroLog and replace revoked keys."""

import probatio
from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_API_KEY
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import DOMAIN, Client, InvalidKey, Unavailable

FORM = probatio.Schema(
    {
        probatio.Required(probatio.Secret(CONF_API_KEY)): TextSelector(
            TextSelectorConfig(type=TextSelectorType.PASSWORD)
        )
    }
)


class MacroLogFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        return await self._form("user", user_input)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._form("reauth_confirm", user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self._form("reconfigure", user_input)

    async def _form(self, step, user_input):
        errors = {}
        if user_input is not None:
            key = user_input[CONF_API_KEY].strip()
            try:
                client = Client(async_get_clientsession(self.hass), key)
                data = await client.summary(self.hass.config.time_zone)
            except InvalidKey:
                errors["base"] = "invalid_auth"
            except Unavailable:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(data["accountId"])
                params = {CONF_API_KEY: key}
                if step == "user":
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(title="MacroLog", data=params)
                entry = (
                    self._get_reauth_entry()
                    if step == "reauth_confirm"
                    else self._get_reconfigure_entry()
                )
                if entry.unique_id != data["accountId"]:
                    errors["base"] = "wrong_account"
                else:
                    return self.async_update_reload_and_abort(
                        entry, data_updates=params
                    )
        return self.async_show_form(step_id=step, data_schema=FORM, errors=errors)
