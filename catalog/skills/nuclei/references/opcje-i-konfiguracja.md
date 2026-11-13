---
skill: nuclei
danaco-id: danaco-id-0076
program: nuclei
plik: references/opcje-i-konfiguracja.md
temat: "Opcje wiersza poleceń nuclei, pobieranie szablonów i opcja -duc, konfiguracja, pamięć podręczna, format wyjścia JSON"
---

# Opcje i konfiguracja nuclei

## Kiedy czytać ten plik

Czytaj go, gdy układasz wywołanie `nuclei`, program próbuje coś pobierać, szukasz szablonów społeczności, chcesz zmienić format
wyjścia, szukasz pola w wyniku `-jsonl` albo diagnozujesz brak trafień. Składnia szablonów jest w
`references/szablony-i-matchery.md`, a zasady audytu w `references/metodyka-audytu.md`.

## Szablony społeczności i opcja -duc

Szablony społeczności (13 622 pliki YAML, około 100 MB) leżą w
`/danaco-nexus/danaco-cache/packages/nuclei-templates` jako płytki klon git. Nakładka `bin/nuclei` ustawia:

| Zmienna | Wartość | Skutek |
|---|---|---|
| `NUCLEI_TEMPLATES_DIR` | `/danaco-nexus/danaco-cache/packages/nuclei-templates` | `-id`, `-tags`, `-severity` i skan bez `-t` korzystają z tych szablonów |
| `NUCLEI_CONFIG_DIR` | `/danaco-nexus/danaco-cache/accounts/<konto>/nuclei` | konfiguracja konta poza zamkniętym katalogiem domowym |

Obie zmienne można nadpisać przed wywołaniem (np. własny katalog szablonów projektu). Plik
`.templates-config.json` w katalogu konfiguracji zapisuje czasem ścieżkę zależną od katalogu bieżącego;
przy ustawionej zmiennej `NUCLEI_TEMPLATES_DIR` nie ma on wpływu na skan.

Bez `-duc` program przy każdym starcie łączy się z serwerami ProjectDiscovery i próbuje aktualizować
szablony. Wspólny katalog aktualizuje wyłącznie administrator:

```bash
git -C /danaco-nexus/danaco-cache/packages/nuclei-templates pull --depth 1
```

Dlatego zawsze zaczynaj od `nuclei -duc`. Nagłówek `Listing available nuclei templates for …` przy `-tl`
pokazuje katalog, z którego program czyta szablony.

## Konfiguracja i pamięć podręczna

| Element | Ścieżka | Uwaga |
|---|---|---|
| konfiguracja | `/danaco-nexus/danaco-cache/accounts/<konto>/nuclei` | ustawia nakładka |
| pamięć podręczna | `/danaco-nexus/danaco-cache/accounts/<konto>/xdg/nuclei` | log podaje ją jako „Nuclei Cache Directory” |
| szablony społeczności | `/danaco-nexus/danaco-cache/packages/nuclei-templates` | aktualizacja `git pull`, nie przez program |
| `.pdcp` | integracja z chmurą ProjectDiscovery | nieużywana lokalnie, można ją ignorować |

Praca odbywa się na CPU, a sieć służy wyłącznie do kontaktu z celem skanowania. Z opcją `-duc` nie ma
ruchu telemetrycznego ani aktualizacji.

## Opcje podstawowe

| Grupa | Opcja | Znaczenie |
|---|---|---|
| cel | `-u`, `-target` | pojedynczy adres lub host; można powtarzać |
| cel | `-l`, `-list` | plik z listą celów, jeden w wierszu |
| szablony | `-t`, `-templates` | plik lub katalog szablonów; można powtarzać |
| szablony | `-validate` | sprawdza składnię szablonów bez skanowania |
| szablony | `-tl` | lista szablonów pasujących do filtrów |
| szablony | `-td` | pełna treść szablonu z kolorowaniem YAML |
| filtry | `-severity`, `-es` | poziomy `info`, `low`, `medium`, `high`, `critical`, `unknown`; `-es` wyklucza |
| filtry | `-tags`, `-etags` | tagi z pola `info.tags`; `-etags` wyklucza |
| filtry | `-id`, `-eid` | identyfikatory szablonów; `-eid` wyklucza |
| wyjście | `-jsonl` | jeden obiekt JSON w wierszu z pełnymi danymi żądania i odpowiedzi |
| wyjście | `-o PLIK` | zapis wyniku do pliku |
| wyjście | `-silent` | tylko trafienia, bez bannera i informacji |
| wyjście | `-stats` | pasek postępu z licznikami RPS, trafień i błędów |
| diagnostyka | `-debug-req`, `-debug-resp` | pełny zrzut żądania lub odpowiedzi HTTP |
| tempo | `-rl`, `-c`, `-timeout` | limit żądań, współbieżność, limit czasu |
| ogólne | `-duc` | wyłącza kontrolę i pobieranie aktualizacji |
| ogólne | `-version` | wersja silnika |

Opcje spoza tej tabeli sprawdź w pomocy programu (`nuclei -h`) przed użyciem.

## Format wyniku JSON

Opcja `-jsonl` zapisuje jeden obiekt na wiersz. Każdy obiekt ma od około 1600 do 1800 znaków, bo zawiera pełne
żądanie i odpowiedź. Pola, z których korzystasz najczęściej:

| Pole | Zawartość |
|---|---|
| `template-id` | identyfikator szablonu |
| `info.severity` | waga z szablonu |
| `matched-at` | adres, na którym nastąpiło trafienie |
| `extracted-results` | lista wartości z ekstraktorów |

Przykład wyciągnięcia identyfikatorów trafionych szablonów:

```bash
jq -r '."template-id"' wynik.jsonl | sort -u
```

## Tryb cichy i statystyki

Z opcjami `-silent -stats` zniknął banner ASCII i linie `[INF]`, a zostały tylko trafienia i pasek stanu
w rodzaju `Templates: 2 | Hosts: 1 | RPS: 7 | Matched: 2 | Errors: 0 | Requests: 2/2 (100%)`. Taki format
dobrze wygląda w logach potoku. Uwaga: z `-silent` zepsuty szablon znika bez ostrzeżenia, więc zawsze
najpierw `-validate`.

## Kody wyjścia

Kod wyjścia wynosi 0 przy poprawnym zakończeniu skanu, niezależnie od liczby trafień. Wynik skanu ustalaj
z treści wyjścia (`-jsonl` albo liczba linii trafień), nie z kodu.

## Podsumowanie wywołania bazowego

```bash
nuclei -duc -silent -rl 10 -c 5 -timeout 10 -l zakres.txt -t szablon.yaml -jsonl -o wynik.jsonl
```

Opcje w tym wywołaniu: `-duc` wyłącza pobieranie, `-silent` ogranicza wyjście, `-rl`, `-c` i `-timeout`
limitują obciążenie celu, `-l` wskazuje zakres z pisemnej zgody, `-jsonl -o` zapisuje wynik do dalszego
przetwarzania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nuclei` · danaco-id-0076 · plik `references/opcje-i-konfiguracja.md`
