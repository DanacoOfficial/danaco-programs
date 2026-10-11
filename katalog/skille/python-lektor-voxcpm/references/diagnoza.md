---
skill: python-lektor-voxcpm
danaco-id: danaco-id-0526
program: python-lektor-voxcpm
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: błędy syntezy, wymowy, pamięci i oceny"
---

# Diagnoza: objaw, przyczyna, naprawa

## Kiedy czytać ten plik

Czytaj, gdy synteza kończy się błędem, trwa nieproporcjonalnie długo albo wynik brzmi źle lub inaczej niż poprzednio.

## Uruchomienie i zasoby

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: voxcpm` | interpreter systemowy zamiast środowiska | `python-lektor-voxcpm skrypt.py` |
| próba pobrania z sieci przy `from_pretrained` | brak `local_files_only=True` albo ścieżka zdalna | ścieżka `/danaco-nexus/danaco-programs/modele/lektor/voxcpm2`, `local_files_only=True`, `load_denoiser=False` |
| `Killed` albo brak pamięci | kilka procesów naraz (ok. 11 GB każdy) | jeden proces; sprawdź `free -g` przed startem; serię i długi tekst generuj jednym procesem |
| start trwa minutami bez wiersza w dzienniku | zadanie czeka na wolne miejsce w kolejce ciężkich prób albo wczytuje model po przerwie | to nie jest błąd: sprawdź kolejkę miejsc i `ps`, nie uruchamiaj drugiej kopii |
| pierwszy plik serii trwa wielokrotnie dłużej niż następne | wczytywanie modelu i rozgrzewka | seria jednym procesem; czas modelu liczony osobno |
| czas zdania rośnie kilkakrotnie | obciążenie serwera albo ponowienia modelu po wykryciu wadliwego wyniku (`retry_badcase`, do 3 prób) | czas na zdanie z `czasy.tsv`; sprawdź `cat /proc/loadavg` |
| `.segmenty.tsv` bez zapisu przy `--napraw` | brak katalogu `.segmenty` z pełnej syntezy | wykonaj pełną syntezę bez `--napraw` |
| `Liczba segmentów zmieniła się` | edycja tekstu zmieniła podział na zdania | pełna synteza; przy poprawce zachowaj liczbę zdań |

## Wymowa i treść

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| liczba przeczytana inaczej niż w tekście | cyfry | `przygotuj_tekst.py`, słownie z odmianą |
| angielskie liczby w wyniku | `normalize=True` | nie używaj; liczby słownie |
| nazwa obca z polską wymową | pisownia oryginalna | zapis fonetyczny (`przygotowanie-tekstu.md`), wpis w `wymowa.tsv` |
| słowo pominięte lub dodane | zbyt długie zdanie, wypadnięcie w środku frazy | skróć zdanie, rozdziel na przecinku; zmień ziarno tego zdania (`--napraw`) |
| miary: `znaki_pl` poniżej progu | utrata nosowości, „e” zamiast „ę”, „u” zamiast „ó” w rozpoznaniu | zmień ziarno, skróć zdanie; jeśli stale: zapis fonetyczny i odsłuch człowieka |
| połączone dwa słowa w jedno albo przerwa w środku słowa | pauzy z interpunkcji lub rozpoznanie ASR | odsłuch fragmentu; porównaj `pauza_max_s` |
| koniec zdania urwany | granica segmentu lub kończące „…” | `cisza_koniec_s` i odsłuch; zmień ziarno segmentu |

## Barwa i spójność

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| barwa dryfuje między zdaniami | opis tylko w części zdań albo różne ziarna | opis doklejany do każdego zdania, jedno ziarno (robi to skrypt) |
| ten sam tekst, inny wynik | brak ustawienia ziarna | `--seed` albo `torch.manual_seed` bezpośrednio przed `generate()` |
| segment głośniejszy lub cichszy od sąsiadów | zmienność poziomu między zdaniami | ostrzeżenie skryptu (±3 dB od mediany), `--wyrownaj`, naprawa ziarnem |
| klon powtarza słowa próbki na początku | transkrypt niezgodny z próbką | popraw transkrypt, przytnij próbkę do pełnych zdań |
| szum w wyniku klonu | próbka z szumem | odszum próbkę (`deep-filter`) |

## Ocena i dostawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| WER wysoki mimo dobrego odsłuchu | wzorzec ze słowami zamiast cyfr, których model rozpoznania nie zapisał słownie | kolumna `wzorzec` w `warianty.tsv` z zapisem, jaki daje transkrypcja |
| WER zero dla ewidentnej wady | ASR „naprawia” błąd kontekstem | odsłuch; miary nie zastępują słuchu |
| `whisperx` zmyśla zdania na ciszy | cisza lub długa pauza w pliku | `cisza_poczatek_s`, `cisza_koniec_s`; przytnij |
| `LocalEntryNotFoundError` w ocenie | brak `--model turbo` i `--model_cache_only True` | skrypt `ocena_wariantow.sh` ustawia je |
| `dostawa_mowy.sh`: NIEZGODNY, głośność | materiał zbyt dynamiczny dla celu | sprawdź pojedyncze zdanie głośne ponad resztę (`--wyrownaj`) |
| MP3 lub Opus przekracza sufit | kodek zmienia szczyty | sufit dla formatów stratnych niższy o 0,5 dB; skrypt dopuszcza tolerancję 0,5 dB dla nie-WAV |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `references/diagnoza.md`
