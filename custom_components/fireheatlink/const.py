"""Stale integracji Sterownik pieca CO (fireheatlink)."""
DOMAIN = "fireheatlink"
DEFAULT_NAME = "Sterownik pieca"
DEFAULT_NAME_TH = "Wyświetlacz pokojowy"     # od 1.2.0: wyswietlacz pokojowy jako osobne urzadzenie (tryb pompy ciepla)
CONF_EXT_SENSOR = "ext_sensor"               # od 1.2.0: czujnik HA z temperatura urzadzenia (np. pompy ciepla), wysylany do wyswietlacza
SCAN_INTERVAL_S = 5
