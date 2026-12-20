"""Konfiguracja z interfejsu: automatyczne wykrycie (mDNS) albo reczny adres."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_HOST
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import BoilerApi, BoilerError, device_uid, is_thermostat
from .const import CONF_EXT_SENSOR, DEFAULT_NAME, DEFAULT_NAME_TH, DOMAIN


class FireHeatLinkFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    _host: str = ""
    _title: str = DEFAULT_NAME

    async def _probe(self, host: str) -> str:
        """Zwraca unikalny id sterownika (albo wyswietlacza pokojowego, od 1.2.0) albo rzuca BoilerError."""
        st = await BoilerApi(async_get_clientsession(self.hass), host).status()
        self._title = DEFAULT_NAME_TH if is_thermostat(st) else DEFAULT_NAME
        return device_uid(st, host)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return FireHeatLinkOptions(config_entry)

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip().removeprefix("http://").strip("/")
            try:
                uid = await self._probe(host)
            except BoilerError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(uid)
                self._abort_if_unique_id_configured(updates={CONF_HOST: host})
                return self.async_create_entry(title=self._title, data={CONF_HOST: host})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_HOST, default="boiler.local"): str}),
            errors=errors,
        )

    async def async_step_zeroconf(self, discovery_info):
        host = str(discovery_info.ip_address)
        try:
            uid = await self._probe(host)
        except BoilerError:
            return self.async_abort(reason="not_boiler")
        await self.async_set_unique_id(uid)
        self._abort_if_unique_id_configured(updates={CONF_HOST: host})
        self._host = host
        self.context["title_placeholders"] = {"name": self._title}
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            return self.async_create_entry(title=self._title, data={CONF_HOST: self._host})
        return self.async_show_form(step_id="confirm", description_placeholders={"host": self._host})


class FireHeatLinkOptions(config_entries.OptionsFlow):
    """Od 1.2.0: wyswietlacz pokojowy - czujnik HA z aktualna temperatura urzadzenia (np. temperatura zasilania pompy ciepla)."""

    def __init__(self, entry) -> None:
        self._entry = entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        coord = self.hass.data.get(DOMAIN, {}).get(self._entry.entry_id)
        if coord is None or not coord.is_th:
            return self.async_abort(reason="no_options")
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        cur = self._entry.options.get(CONF_EXT_SENSOR)
        schema = vol.Schema({
            vol.Optional(CONF_EXT_SENSOR, description={"suggested_value": cur}):
                selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
        })
        return self.async_show_form(step_id="init", data_schema=schema)
