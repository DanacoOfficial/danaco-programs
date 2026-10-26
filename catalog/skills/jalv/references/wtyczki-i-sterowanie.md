---
skill: jalv
danaco-id: danaco-id-0501
program: jalv
plik: references/wtyczki-i-sterowanie.md
temat: "Wybór wtyczki LV2 dla jalv: lv2ls lv2info, URI Calf, widoczność wtyczek, tryb konsolowy i okno, granice względem lv2apply i carla-single"
---

# Wybór wtyczki LV2 i sterowanie w jalv

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz wtyczkę LV2 do uruchomienia na żywo, gdy sprawdzasz jej URI i porty, gdy decydujesz między `jalv`, `lv2apply` i `carla-single` albo gdy
wtyczka nie została znaleziona. Uruchamianie serwera JACK opisuje `references/serwer-jack-i-uruchamianie.md`.

## Znajdowanie wtyczki

| Potrzeba | Polecenie |
|---|---|
| lista URI wszystkich widocznych wtyczek | `lv2ls` |
| lista nazw | `lv2ls -n` |
| porty, symbole i zakresy | `lv2info URI` |

`jalv` widzi te same wtyczki co `lv2ls` bez ustawiania `LV2_PATH`; na tym serwerze jest ich 360. Wtyczki Calf leżą w `/usr/lib/x86_64-linux-gnu/lv2`, a
pakiety LSP, x42 i Dragonfly w `/usr/lib/lv2`. Wtyczki z innych katalogów, na przykład z pakietu Shotcut, wymagają ustawienia `LV2_PATH` na czas polecenia.

## Przykładowe URI sprawdzone na serwerze

| Wtyczka | URI |
|---|---|
| Calf Compressor | `http://calf.sourceforge.net/plugins/Compressor` |
| Calf Reverb | `http://calf.sourceforge.net/plugins/Reverb` |
| x42 darc (mono) | `http://gareus.org/oss/lv2/darc#mono` |

Calf Compressor uruchomiony przez `jalv -i` na serwerze JACK z sterownikiem `dummy` działał do przerwania limitem czasu (kod 124).

## Tryb konsolowy i okno

| Tryb | Opcja | Zastosowanie |
|---|---|---|
| konsola | `-i` | sterowanie z terminala; bez okna; działa na serwerze bez ekranu |
| okno | brak `-i` | graficzny interfejs wtyczki; wymaga środowiska graficznego |

W trybie konsolowym host odbiera polecenia ze standardowego wejścia. Dostępne polecenia sprawdź w pomocy hosta (`jalv -h`) przed użyciem; nie zakładaj ich z pamięci.

## Wybór hosta

| Potrzeba | Host | Dlaczego |
|---|---|---|
| efekt LV2 na plik WAV, wsadowo | `lv2apply` | bez JACK i bez okna |
| jedna wtyczka LV2 na żywo, minimalny host | `jalv` | prosty, tryb konsolowy |
| wtyczki różnych formatów (VST2, VST3, LADSPA, SF2) jako klient JACK | `carla-single` | obsługuje wiele formatów |
| host z oknem i łańcuchem | `carla` | pełny zestaw funkcji |
| łańcuch efektów VST3 w skrypcie | `pedalboard` (`python-dzwiek`) | programowy łańcuch |

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 1 i brak połączenia z systemem audio | brak serwera JACK | uruchom `jackd -n nazwa -d dummy`, ustaw `JACK_DEFAULT_SERVER` |
| wtyczka nie znaleziona | literówka URI albo niewidoczny katalog | `lv2ls`, ustaw `LV2_PATH` |
| host zawisł w skrypcie | tryb konsolowy czeka na stdin | `timeout` i kontrolowane wejście |
| brak okna | brak środowiska graficznego | tryb `-i` |
| brak pliku z wynikiem | `jalv` nie zapisuje dźwięku | nagranie z portów JACK albo `lv2apply` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jalv` · danaco-id-0501 · plik `references/wtyczki-i-sterowanie.md`
