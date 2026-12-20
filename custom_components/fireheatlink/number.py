from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import UnitOfTemperature

from . import BoilerEntity
from .const import DOMAIN

# klucz, pole statusu, komenda, min, max, krok  (zakresy takie same jak w sterowniku)
ITEMS = (
    ("set_boiler", "tempPiecZadana", "SET_PIEC", 40, 90, 1),
    ("set_water", "tempWodaZadana", "SET_WODA", 30, 60, 1),
    ("set_room", "tempPokojuZadana", "SET_TEMP_POKOJU", 15, 30, 0.5),
    ("set_boiler_max_room", "tempPiecMaxRoomMode", "SET_PIEC_MAX_ROOM", 60, 85, 1),
)

# nastawy dostepne tylko przy danym wyposazeniu (bez CWU w kreatorze zadana CWU jest ukryta)
NEEDS = {"set_water": lambda d: d.get("cwuSens") is not False}


# od 1.2.0: wyswietlacz pokojowy - zadana pokoju i krzywa trybu pompy ciepla (zapisywane w wyswietlaczu)
# klucz, pole statusu, min, max, krok, czy temperatura
TH_CURVE = (
    ("th_slope", "hpSlope", 0.2, 3.0, 0.1, False),
    ("th_shift", "hpShift", -10, 10, 1, False),
    ("th_min", "hpMin", 15, 65, 1, True),
    ("th_max", "hpMax", 25, 65, 1, True),
    ("th_k", "hpK", 0, 8, 0.5, False),
)


async def async_setup_entry(hass, entry, add):
    c = hass.data[DOMAIN][entry.entry_id]
    if c.is_th:
        add([BoilerNumber(c, "th_room_set_num", "roomSet", "SET_ROOM", 5, 30, 0.5)] + [ThCurveNumber(c, *i) for i in TH_CURVE])
        return
    add(BoilerNumber(c, *i) for i in ITEMS)


class BoilerNumber(BoilerEntity, NumberEntity):
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator, key, field, cmd, lo, hi, step) -> None:
        super().__init__(coordinator, key)
        self._field, self._cmd = field, cmd
        self._needs = NEEDS.get(key)
        self._attr_native_min_value, self._attr_native_max_value, self._attr_native_step = lo, hi, step

    @property
    def available(self) -> bool:
        return super().available and (self._needs is None or self._needs(self.coordinator.data))

    @property
    def native_value(self):
        return self.coordinator.data.get(self._field)

    async def async_set_native_value(self, value: float) -> None:
        v = int(value) if float(value).is_integer() else round(value, 1)
        await self.coordinator.send(f"{self._cmd}:{v}")


class ThCurveNumber(BoilerEntity, NumberEntity):
    """Jedna nastawa krzywej trybu pompy ciepla; zapis wysyla cala krzywa (SET_HP_CURVE) z pozostalymi wartosciami ze statusu."""
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator, key, field, lo, hi, step, is_temp) -> None:
        super().__init__(coordinator, key)
        self._field = field
        self._attr_native_min_value, self._attr_native_max_value, self._attr_native_step = lo, hi, step
        if is_temp:
            self._attr_device_class = NumberDeviceClass.TEMPERATURE
            self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    @property
    def native_value(self):
        return self.coordinator.data.get(self._field)

    async def async_set_native_value(self, value: float) -> None:
        d = dict(self.coordinator.data)
        d[self._field] = value
        cmd = "SET_HP_CURVE:%.1f:%d:%d:%d:%.1f" % (float(d.get("hpSlope", 0.8)), int(round(float(d.get("hpShift", 0)))),
                                                    int(round(float(d.get("hpMin", 22)))), int(round(float(d.get("hpMax", 50)))), float(d.get("hpK", 3)))
        await self.coordinator.send(cmd)
