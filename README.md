# Sterownik pieca CO dla Home Assistanta / Boiler Controller for Home Assistant

## PL

Integracja łączy się ze sterownikiem **bezpośrednio po sieci domowej** (HTTP, `boiler.local`). Nie używa serwera MQTT ani internetu.

**Instalacja przez HACS**
1. HACS → menu (⋮) → *Własne repozytoria* → wklej adres tego repozytorium GitHub, kategoria *Integracja*.
2. Pobierz „Sterownik pieca CO”, uruchom ponownie Home Assistanta.
3. Jeśli sterownik jest w tej samej sieci WiFi co Home Assistant, pojawi się w *Ustawienia → Urządzenia i usługi* jako wykryty. Kliknij *Skonfiguruj*. Jeśli nie, dodaj integrację ręcznie i wpisz `boiler.local` lub adres IP sterownika.

**Co dostajesz:** stan (zatrzymany / auto / ręczny / alarm), temperatury (piec, woda, ślimak, pokój, spaliny, powrót z grzejników, czujnik dodatkowy), różnica piec – powrót, dmuchawa, zużyty opał, alarm, pompy, zawór trójdrożny i ślimak, ostrzeżenia z czujnika powrotu (brak przepływu, grzejniki nie odbierają ciepła); przełączniki: praca, tryb ręczny, sterowanie pokojowe; nastawy: piec, CWU, pokój, maks. temperatura pieca w trybie pokojowym.

**Wyświetlacz pokojowy (od 1.2.0, tryb „Krzywa Home Assistant”):** wyświetlacz pokojowy można dodać jako osobne urządzenie (wykrywany sam albo adres `termostat.local`). Działa też bez sterownika pieca. W trybie „Krzywa Home Assistant” (wybieranym na wyświetlaczu; dopiero wtedy wyświetlacz udostępnia `termostat.local` dla HA) liczy zadaną z krzywej grzewczej (temperatura na dworze z internetu i korekta z pokoju), a integracja pokazuje ją jako czujnik „Zadana z krzywej” — ustawiasz nią pompę ciepła automatyzacją. W opcjach integracji możesz wybrać czujnik z aktualną temperaturą urządzenia (np. zasilania pompy ciepła): trafia na wyświetlacz obok zadanej. Encje: zadana z krzywej, temperatura pokoju, zadana pokoju, temperatura na dworze, korekta z pokoju, temperatura urządzenia, tryb; nastawy: zadana pokoju, nachylenie, przesunięcie, najmniej, najwyżej i korekta z pokoju krzywej.

**Uwaga:** lokalne API sterownika nie ma hasła, więc używaj go tylko w zaufanej sieci domowej.

## EN

The integration talks to the controller **directly over your home network** (HTTP, `boiler.local`). It does not use the MQTT server or the internet.

**Install with HACS**
1. HACS → menu (⋮) → *Custom repositories* → paste this GitHub repository URL, category *Integration*.
2. Download "Boiler Controller", restart Home Assistant.
3. If the controller is on the same WiFi network as Home Assistant it shows up as discovered under *Settings → Devices & services*. Click *Configure*. Otherwise add the integration manually and enter `boiler.local` or the controller's IP address.

**Entities:** state (stopped / auto / manual / alarm), temperatures (boiler, water, auger, room, flue gas, radiator return, extra sensor), boiler minus return difference, blower, fuel used, alarm, pumps, three-way valve and auger, return sensor warnings (no flow, radiators not taking heat); switches: running, manual mode, room control; setpoints: boiler, hot water, room, max boiler temperature in room mode.

**Room display (since 1.2.0, "Home Assistant curve" mode):** the room display can be added as a separate device (found automatically or at `termostat.local`). It also works without a boiler controller. In "Home Assistant curve" mode (chosen on the display; only then the display offers `termostat.local` to HA) it calculates the target from the heating curve (outdoor temperature from the internet plus room correction) and the integration shows it as the "Curve target" sensor — use it in an automation to set your heat pump. In the integration options you can pick a sensor with the current device temperature (e.g. heat pump flow temperature): it is sent to the display and shown next to the target. Entities: curve target, room temperature, room setpoint, outdoor temperature, room correction, device temperature, mode; settings: room setpoint, curve slope, offset, minimum, maximum and room correction factor.

**Note:** the controller's local API has no password, so use it only on a trusted home network.

## Licencja / Licence

PL: darmowe do pobrania i używania wyłącznie ze sterownikiem FireHeatLink, bez prawa modyfikacji i rozpowszechniania. Szczegóły w pliku [LICENSE](LICENSE).

EN: free to download and use, only with a FireHeatLink controller, with no right to modify or redistribute. See [LICENSE](LICENSE).
