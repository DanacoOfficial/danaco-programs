---
skill: danaco-assets
danaco-id: danaco-id-0100
program: danaco-assets
plik: references/common-agent-mistakes.md
temat: "Błędy typowe agenta przy doborze zasobów: złe i dobre postępowanie"
---

# Błędy typowe agenta przy doborze zasobów

## Kiedy czytać ten plik

Przed oddaniem zestawu i za każdym razem, gdy wynik jest poprawny technicznie, a „jakiś taki zwykły”.

| # | Błąd | Dlaczego szkodzi | Zamiast tego |
|---|---|---|---|
| 1 | Wyszukiwanie przed koncepcją | zestaw bez głosu, wybór „pierwszy z brzegu” | karta zestawu z idei, dopiero filtry (`selection-for-concept.md`) |
| 2 | Krój z pamięci (Inter, Poppins) bez decyzji | strona nieodróżnialna od tysiąca innych | `kroje-szukaj` z kategorią z karty, 4–6 kandydatów różnego charakteru, arkusz |
| 3 | Ufanie `pl:tak` w indeksie rodziny | pojedyncza waga lub kursywa może nie mieć ogonków | `scripts/pokrycie-glifow.py` na pliku, który pójdzie do projektu |
| 4 | Arkusz kroju bez osi | program składu bierze instancję domyślną (Fraunces: 900, Space Grotesk: 300), co innego niż CSS | instancja nagłówka argumentem osi w `arkusz-pary.sh` |
| 5 | Ikony z kilku zestawów | różne grubości (2 / 1,5 px), siatki (24 / 32 / 256), obrys i wypełnienie | jeden zestaw, `sprawdz-zestaw.py` |
| 6 | Nazwa ikony według polskiego słowa | „dom” trafia w `file-icons:dom` | angielski temat, `--zestaw`, arkusz |
| 7 | Zdjęcie wybrane po podpisie | `pottery` daje sukulenta i kokos; opis jest automatyczny | arkusz miniatur (`arkusz-zdjec.sh`), Read, kryteria z `photos-illustrations-textures.md` |
| 8 | Zdjęcie hero 1920 JPG 265–500 KB bez wariantów | wolna strona, słaby Lighthouse | AVIF/WebP 1280 px 24–41 KB w `<picture>` |
| 9 | Ilustracja „startupowa” w miejscu marki | generyczność | zdjęcie lub ilustracja dopasowana do palety; ilustracje stockowe do pustych stanów |
| 10 | Podmiana nazwy marki nie psuje zestawu | zestaw generyczny | test „zamiana nazwy” z karty zestawu |
| 11 | Pełne pliki TTF/WOFF2 ze wszystkimi osiami | Fraunces 126 KB zamiast 35 KB | `varLib.instancer` osi nieużywanych, potem podzbiór |
| 12 | Brak notatki wyboru | następna sesja wybiera od nowa, zestaw się rozjeżdża | `docs/zasoby.md` z potrzebą, wyborem i powodem |
| 13 | Wynik wyszukiwania pusty = zasobu brak | język opisów jest mieszany (`klik` tak, `click` nie; `postac` nie, `character` tak) | druga postać frazy, jedno słowo, luzowanie filtrów |
| 14 | Edycja zasobu w półce | twarde dowiązania do magazynu: zmiana dotknie każdy projekt | kopia do katalogu projektu |
| 15 | Biblioteka npm „bo jest na półce” | ostrzeżenie peerDependencies, drugi system UI w projekcie | `scripts/ocen-pakiet.sh`, jedna biblioteka na zadanie |
| 16 | Emoji i gradient jako zastępstwo koncepcji | szablonowa estetyka generatora | ikona z zestawu, kolor z palety, faktura z karty zestawu |

## Wzorzec złe / dobre: krój

Złe: „Wybrałem Inter dla nagłówka i tekstu, bo jest czytelny.” Brak decyzji, brak pary, brak sprawdzenia ogonków
w wybranej wadze.

Dobre: „Idea: ślad ręki. Nagłówek: Fraunces (serif z miękką osią, SOFT=100, wght 600), tekst: Instrument
Sans. Oba 18/18 polskich liter (`pokrycie-glifow.py`), arkusz obejrzany, ogonki zgodne z rytmem liter. Pliki
WOFF2 35 + 76 KB.”

## Wzorzec złe / dobre: zdjęcie

Złe: `zdjecia-szukaj pottery` i pierwszy wynik na hero.

Dobre: 9 kandydatów na arkuszu, odrzucone: ogień, misa dźwiękowa, sukulent (inny nastrój); wybrane: dłonie w glinie
(idea) i rząd matowych naczyń (zestaw produktów); warianty AVIF/WebP/JPG; plik opisu `.txt` obok.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-assets` · danaco-id-0100 · plik `references/common-agent-mistakes.md`
