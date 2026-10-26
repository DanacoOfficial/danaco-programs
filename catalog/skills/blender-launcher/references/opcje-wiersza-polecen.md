---
skill: blender-launcher
danaco-id: danaco-id-0007
program: blender-launcher
plik: references/opcje-wiersza-polecen.md
temat: "Opcje wiersza poleceń przekazywane do Blendera 5.2.1, kolejność przetwarzania, silniki i urządzenia"
---

# Opcje wiersza poleceń Blendera przez blender-launcher

**Kiedy czytać ten plik.** Gdy dobierasz opcje renderu bez okna, nie wiesz, w jakiej kolejności
je podać, albo render kończy się „sukcesem”, a wynik jest nie ten, co trzeba. `blender-launcher`
przekazuje wszystkie opcje do `blender` bez zmian, więc tabela obowiązuje dla obu poleceń.

## Co robi skrypt startowy, a czego nie

`blender-launcher` ustawia środowisko procesu: dopisuje katalog `lib` z paczki Blendera do
`LD_LIBRARY_PATH` i, jeśli systemowa biblioteka TBB jest nowsza od dostarczonej, ładuje ją.
Następnie uruchamia program Blendera (`/danaco-nexus/danaco-programs/3d/blender/program/blender`) z
argumentami, które dostał. Z tego wynikają trzy zasady:

- nie istnieją opcje „launchera”; każda opcja z tej strony jest opcją `blender`,
- zmiana `blender` na `blender-launcher` ma sens wyłącznie przy problemie z bibliotekami,
- kod wyjścia i wyjście tekstowe są takie same jak w `blender`.

## Tabela opcji

| Opcja | Znaczenie |
|---|---|
| `-b [plik.blend]` | tryb bez okna; plik jest opcjonalny, bez niego otwiera się scena domyślna |
| `-P skrypt.py` | wykonanie skryptu Pythona po wczytaniu sceny |
| `--python-expr "…"` | pojedyncze wyrażenie Pythona zamiast pliku |
| `--` | koniec opcji Blendera; skrypt czyta resztę z `sys.argv[sys.argv.index("--")+1:]` |
| `-E CYCLES` | silnik Cycles |
| `-E BLENDER_EEVEE` | silnik EEVEE |
| `-E BLENDER_WORKBENCH` | silnik Workbench (szybki, bez światła fizycznego) |
| `-o WZÓR` | ścieżka wyjścia; `####` zastępuje numer klatki |
| `-F PNG`, `-F JPEG`, `-F OPEN_EXR` | format obrazu wyjściowego |
| `-f N` | render pojedynczej klatki N |
| `-a` | render całej animacji z zakresu sceny |
| `-s N`, `-e N` | pierwsza i ostatnia klatka zakresu |
| `-t N` | liczba wątków; bez tej opcji Cycles używa wszystkich wątków serwera |
| `--factory-startup` | ustawienia fabryczne, wynik nie zależy od konfiguracji konta |
| `-noaudio` | bez inicjalizacji urządzenia dźwiękowego |
| `--python-exit-code N` | kod wyjścia, gdy skrypt Pythona zgłosi błąd |
| `-- --cycles-device CPU` | wskazanie CPU dla Cycles (argument po `--`) |

## Kolejność przetwarzania

Blender wykonuje argumenty od lewej do prawej. W praktyce:

1. Plik `.blend` podawaj bezpośrednio po `-b`, zanim padną `-E`, `-o` i `-f`; ustawienia
   renderu muszą trafić do sceny, którą wczytano.
2. `-P` wykonuje się w miejscu, w którym stoi w wierszu; skrypt, który ustawia silnik albo
   ścieżkę wyjścia, powinien stać przed `-f` albo `-a`, albo sam wywołać render.
3. Wszystko po `--` Blender ignoruje, dlatego nadaje się na argumenty własnych skryptów i na
   opcję `--cycles-device CPU`.

Wzorzec sprawdzony na serwerze:

```bash
blender-launcher -b scena.blend -E CYCLES -o //render/klatka_#### -F PNG -f 1 -- --cycles-device CPU
```

Ścieżka `//render/…` jest względna wobec pliku `.blend`. Bez pliku `.blend` użyj ścieżki
bezwzględnej, bo inaczej pojawi się błąd `Couldn't create directory for file`.

## Silniki i urządzenia

- Dostępne silniki to `CYCLES`, `BLENDER_EEVEE` i `BLENDER_WORKBENCH`. Nazwy
  `BLENDER_EEVEE_NEXT` (z wersji 4.2) w 5.2.1 nie ma.
- Błędna nazwa po `-E` nie zgłasza błędu: render idzie silnikiem domyślnym. W skrypcie Pythona
  ta sama nazwa daje `TypeError`, dlatego pewniejszy jest silnik ustawiony w skrypcie:
  `scena.render.engine = "CYCLES"`.
- Cycles bez wskazania urządzenia szuka GPU; na serwerze renderuje się na CPU
  (`-- --cycles-device CPU` albo `scena.cycles.device = "CPU"`), z odszumianiem.
- EEVEE działa przez llvmpipe (programowy OpenGL) i wypisuje `EGL Error 0x3009`; to
  nieszkodliwe. Na prostych scenach nie jest szybszy od Cycles na CPU, więc domyślnym wyborem
  jest Cycles na CPU z odszumianiem.
- Workbench nadaje się do podglądu układu i do testów sprawdzających, że potok działa.

## Opcje formatu i klatek

| Cel | Opcje |
|---|---|
| jedna klatka PNG | `-o "$PWD/wynik_####" -F PNG -f 1` (powstaje `wynik_0001.png`) |
| zakres klatek | `-s 1 -e 24 -a` |
| format z kanałem alfa | `-F PNG` przy `film_transparent = True` w scenie |
| dane do dalszej obróbki | `-F OPEN_EXR` |

Wzór `####` zastępuje numer klatki z zerami wiodącymi (cztery cyfry). Wzór z jedną grupą
`####` wystarcza także dla pojedynczej klatki; plik dostaje numer klatki.

## Kod wyjścia i błędy skryptu

Bez `--python-exit-code` błąd w skrypcie Pythona kończy się wypisem śladu stosu, ale proces
zwraca 0, więc `&&` w skryptach powłoki nie zatrzyma kolejnych kroków. Zawsze dodawaj
`--python-exit-code 1`. W samym skrypcie użyj `sys.exit("komunikat")` dla błędów danych
wejściowych, na przykład braku argumentu po `--`.

## Wątki i priorytet

Bez `-t` Cycles bierze wszystkie wątki serwera i blokuje innych użytkowników. Na serwerze
współdzielonym używaj `-t 8` (domyślne w `$SKILL_DIR/scripts/ograniczony-start.sh`), `nice -n 19`,
`ionice -c3` i `timeout`. Szczegóły: `references/render-na-serwerze.md`.

## Sprawdzone czasy (32 wątki, 28.09.2026)

| Zadanie | Czas |
|---|---|
| sześcian w Cycles, 8 próbek, 320×240 | 0,6 s |
| kula ze światłem i kamerą, 480×360, 16 próbek | 2,0 s |
| 5 klatek animacji, 320×240, 8 próbek | 2,5 s |
| eksport STL sceny z małpą | 0,78 ms |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-launcher` · danaco-id-0007 · plik `references/opcje-wiersza-polecen.md`
