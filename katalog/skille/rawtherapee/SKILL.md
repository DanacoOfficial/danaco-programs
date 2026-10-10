---
name: rawtherapee
description: "RawTherapee 5.13 w oknie (GTK, polski interfejs): interaktywne wywoływanie zdjęć RAW, podgląd z histogramem i przygotowanie profilu .pp3, który potem wsadowo stosuje rawtherapee-cli. Na serwerze bez monitora działa tylko na wirtualnym ekranie xvfb-run, a pracę w oknie widać wyłącznie przez zrzuty ekranu. Używaj, gdy trzeba obejrzeć RAW w edytorze, pokazać klientowi zrzut okna, sprawdzić wersję programu do zgłoszenia błędu albo ręcznie dopracować profil .pp3 na wirtualnym ekranie. Wsadowe wywoływanie serii RAW bez okna, profile i kontrolę jasności prowadzi rawtherapee-cli; style i podglądy darktable-cli oraz darktable."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie na wirtualnym ekranie (xvfb-run); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0988
  program: rawtherapee
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "5.13 (AppImage)"
---

# rawtherapee — okno RawTherapee na wirtualnym ekranie

Okno służy do oglądania i ręcznego strojenia; wszystko, co ma się powtórzyć na serii zdjęć, zapisuje
się w tekstowym profilu `.pp3` i wykonuje `rawtherapee-cli`. Bez zrzutów ekranu praca w oknie na
serwerze jest ślepa — każdą zmianę potwierdzaj obrazem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rawtherapee` → `/danaco-nexus/danaco-programs/grafika/rawtherapee/program/app/AppRun` (AppImage) |
| wersja | `RawTherapee, version 5.13` |
| ekran | tylko `xvfb-run -a` albo wspólny `DISPLAY=:99`; bez ekranu `cannot open display`, kod 1 |
| konfiguracja | `$XDG_CONFIG_HOME/RawTherapee-AppImage/` (`options`, `profiles/`); pamięć `$XDG_CACHE_HOME/RawTherapee-AppImage/` |
| okno | tytuł `RawTherapee 5.13`, 1200×680, interfejs po polsku (Edytor, Kolejka, Przeglądarka) |
| start | ok. 15–20 s do gotowego okna z otwartym plikiem |

| Zadanie | Program |
|---|---|
| seria RAW do JPEG, TIFF 16 bit, profil `.pp3`, kontrola jasności | `rawtherapee-cli` |
| podgląd RAW i zrzut okna, ręczne strojenie profilu | `rawtherapee` |
| style, podglądy osadzone, oceny XMP | `darktable-cli`, `darktable-mcp` |
| skalowanie gotowych JPEG | `vips`, `sharp` |

Każde zadanie uruchamiaj z własnym `XDG_CONFIG_HOME` i `XDG_CACHE_HOME` w katalogu zadania — `~`
jest zamknięty do zapisu, a wspólna konfiguracja psuje pracę równoległą.

## Przepisy

### Przepis 1. Wersja programu

```bash przepis
export XDG_CONFIG_HOME=$PWD/konf XDG_CACHE_HOME=$PWD/cache
xvfb-run -a rawtherapee -v 2>&1 | head -1
# oczekiwane: RawTherapee, version 5.13
```

### Przepis 2. Edytor z plikiem RAW i zrzut okna

```bash przepis
# limit: 240
export XDG_CONFIG_HOME=$PWD/konf XDG_CACHE_HOME=$PWD/cache
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -depth 8 z.ppm
python3 -I "$SKILL_DIR/scripts/dng-z-obrazu.py" z.ppm zdjecie.dng > /dev/null
sh "$SKILL_DIR/scripts/zrzut-okna.sh" zdjecie.dng okno.png 20
vipsheader okno.png
test -f konf/RawTherapee-AppImage/options && echo "konfiguracja w katalogu zadania"
# oczekiwane: "RawTherapee 5.13"
# oczekiwane: okno.png: 1280x800
# oczekiwane: konfiguracja w katalogu zadania
```

Plik podany w poleceniu otwiera się od razu w edytorze (histogram, nawigator, panel Ekspozycja);
katalog — w przeglądarce plików. Zrzut obejrzyj (`Read` na pliku PNG) albo pomniejsz
`magick okno.png -resize 640x maly.png` przed wysłaniem klientowi.

### Przepis 3. Bez ekranu program nie wystartuje

```bash przepis
export XDG_CONFIG_HOME=$PWD/konf XDG_CACHE_HOME=$PWD/cache
kod=0; DISPLAY= timeout 60 rawtherapee > bez-ekranu.log 2>&1 || kod=$?
echo "kod=$kod"; grep -o 'cannot open display' bez-ekranu.log | head -1
# oczekiwane: kod=1
# oczekiwane: cannot open display
```

## Profil z okna do wsadu

Ustawienia wybrane w oknie zapisz przyciskiem zapisu profilu (panel Profil przetwarzania) do pliku
`.pp3` w katalogu projektu, a serię wywołaj:

```bash
rawtherapee-cli -o wynik -p profil-z-okna.pp3 -j90 -Y -c sesja
```

Profil częściowy (tylko zmienione sekcje) nakłada się na profil bazowy kolejnym `-p` — opis sekcji
i kontrola wyniku w skillu `rawtherapee-cli`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `cannot open display`, kod 1 | brak ekranu | `xvfb-run -a` albo `DISPLAY=:99` |
| `Locale not supported by C library` | brak pełnej lokalizacji | nieszkodliwe |
| konfiguracja w `~/.config` się nie zapisuje | `~` zamknięty | `XDG_CONFIG_HOME` i `XDG_CACHE_HOME` zadania |
| proces wisi po pracy | okno czeka na użytkownika | `kill` PID własnego procesu, `timeout` |
| zrzut czarny | za krótkie czekanie | 20 s i więcej przy obciążonym serwerze |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/zrzut-okna.sh` | uruchomienie okna z plikiem lub katalogiem na wirtualnym ekranie, tytuł okna i zrzut PNG |
| `scripts/dng-z-obrazu.py` | próbny DNG z mozaiką Bayera z obrazu PPM do testu bez prawdziwego RAW |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rawtherapee` · danaco-id-0988 · plik `SKILL.md`
