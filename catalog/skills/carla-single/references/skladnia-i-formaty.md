---
skill: carla-single
danaco-id: danaco-id-0490
program: carla-single
plik: references/skladnia-i-formaty.md
temat: "Składnia carla-single 2.5.10: architektura, format, nazwa lub URI, etykieta, obsługiwane formaty wtyczek, LV2_PATH, porównanie z jalv lv2apply carla"
---

# Składnia i formaty polecenia carla-single

## Kiedy czytać ten plik

Czytaj go, gdy uruchamiasz pojedynczą wtyczkę (LV2, VST2, VST3, LADSPA, DSSI, SF2) jako osobnego klienta JACK, gdy ustalasz poprawną składnię polecenia, gdy wtyczka
nie jest znaleziona albo gdy wybierasz między `carla-single`, `jalv`, `lv2apply` i `carla`. Serwer JACK i diagnostykę opisuje `references/serwer-jack-i-diagnostyka.md`.

## Składnia

```
carla-single [architektura] format nazwa-albo-URI [etykieta]
```

| Element | Znaczenie |
|---|---|
| architektura | opcjonalna; lista możliwych wartości w wyniku polecenia bez argumentów (wiersz `Possible archs`) |
| format | typ wtyczki: LV2, VST2, VST3, LADSPA, DSSI, SF2 |
| nazwa-albo-URI | nazwa pliku wtyczki lub URI wtyczki LV2 |
| etykieta | opcjonalna etykieta wtyczki w pakiecie, wymagana dla niektórych formatów |

Polecenie bez argumentów wypisuje użycie oraz listę obsługiwanych architektur i formatów, i kończy się kodem 0. Dzięki temu nadaje się na prosty test obecności:

```bash
timeout 10 carla-single 2>&1 | grep -o 'Possible archs'
```

Wersja programu to Carla 2.5.10. Dokładne wartości formatów i architektur odczytaj z wyniku polecenia bez argumentów; nie zakładaj ich z pamięci.

## Przykład dla wtyczki LV2

```bash
LV2_PATH=/usr/lib/lv2:/usr/lib/x86_64-linux-gnu/lv2 carla-single lv2 http://calf.sourceforge.net/plugins/Reverb
```

Wtyczka Calf Reverb załadowała się i działała do przerwania limitem czasu (kod 124) na serwerze JACK ze sterownikiem dummy. Program działa jako klient na żywo, więc w skryptach
zawsze używaj `timeout`.

## LV2_PATH

`carla-single` nie przeszukuje samodzielnie katalogu `/usr/lib/x86_64-linux-gnu/lv2`, w którym leżą wtyczki Calf. Dla wtyczek LV2 z systemu ustaw
`LV2_PATH=/usr/lib/lv2:/usr/lib/x86_64-linux-gnu/lv2`. Bez tego program kończy się komunikatem `Failed to find the requested plugin`. Dla wtyczek z innych bundli dopisz ich
katalog do zmiennej na czas jednego polecenia.

## Wybór wtyczki

| Potrzeba | Polecenie |
|---|---|
| lista URI wtyczek LV2 | `lv2ls` |
| porty i parametry wtyczki LV2 | `lv2info URI` |
| wtyczki innych formatów | nazwa pliku wtyczki w katalogu zainstalowanych wtyczek |

## Porównanie z innymi programami

| Cecha | `carla-single` | `jalv` | `lv2apply` | `carla` |
|---|---|---|---|---|
| formaty wtyczek | LV2, VST2, VST3, LADSPA, DSSI, SF2 | LV2 | LV2 | wiele formatów |
| tryb pracy | klient JACK na żywo | klient JACK na żywo | plik na plik | host z oknem |
| wymaga serwera JACK | tak | tak | nie | tak |
| łańcuch wtyczek | nie | nie | nie | tak |
| zapis do pliku | nie | nie | tak | zależnie od sesji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `carla-single` · danaco-id-0490 · plik `references/skladnia-i-formaty.md`
