"""Sterownik pieca CO: integracja przez lokalne API (HTTP w LAN, bez brokera MQTT)."""
from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator, UpdateFailed

from .api import BoilerApi, BoilerError, is_thermostat
from .const import CONF_EXT_SENSOR, DEFAULT_NAME, DEFAULT_NAME_TH, DOMAIN, SCAN_INTERVAL_S

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.SWITCH, Platform.NUMBER]


class BoilerCoordinator(DataUpdateCoordinator[dict]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=timedelta(seconds=SCAN_INTERVAL_S))
        self.api = BoilerApi(async_get_clientsession(hass), entry.data[CONF_HOST])
        self.uid = entry.unique_id or entry.entry_id

    async def _async_update_data(self) -> dict:
        try:
            return await self.api.status()
        except BoilerError as e:
            raise UpdateFailed(str(e)) from e

    @property
    def is_th(self) -> bool:
        """Od 1.2.0: to wyswietlacz pokojowy (nie sterownik pieca)."""
        return is_thermostat(self.data or {})

    async def send(self, cmd: str) -> None:
        await self.api.command(cmd)
        await self.async_request_refresh()


class BoilerEntity(CoordinatorEntity[BoilerCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: BoilerCoordinator, key: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.uid}_{key}"
        self._attr_translation_key = key
        th = coordinator.is_th
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.uid)},
            name=DEFAULT_NAME_TH if th else DEFAULT_NAME,
            manufacturer="FireHeatLink",
            model="Room Display" if th else "Boiler Controller",
            sw_version=(coordinator.data or {}).get("fw") if th else None,
            configuration_url=None if th else f"http://{coordinator.api.host}",
        )


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coord = BoilerCoordinator(hass, entry)
    await coord.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coord
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    if coord.is_th:
        _setup_ext_sensor(hass, entry, coord)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


def _setup_ext_sensor(hass: HomeAssistant, entry: ConfigEntry, coord: BoilerCoordinator) -> None:
    """Od 1.2.0: temperatura urzadzenia (np. pompy ciepla) z wybranego czujnika HA trafia do wyswietlacza pokojowego:
    przy kazdej zmianie i co 60 s (wyswietlacz uznaje ja za aktualna przez 10 min i pokazuje na ekranie)."""
    ent = entry.options.get(CONF_EXT_SENSOR)
    if not ent:
        return

    async def push(*_) -> None:
        st = hass.states.get(ent)
        try:
            v = float(st.state) if st else None
        except (TypeError, ValueError):
            v = None
        if v is None or not -50 <= v <= 120:
            return
        try:
            await coord.api.command(f"EXT_TEMP:{round(v, 1)}")
        except BoilerError as e:
            _LOGGER.debug("wyswietlacz pokojowy nie przyjal temperatury urzadzenia: %s", e)

    async def on_change(event: Event) -> None:
        await push()

    entry.async_on_unload(async_track_state_change_event(hass, [ent], on_change))
    entry.async_on_unload(async_track_time_interval(hass, push, timedelta(seconds=60)))
    hass.async_create_task(push())


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return ok
