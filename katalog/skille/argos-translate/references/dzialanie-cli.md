---
skill: argos-translate
danaco-id: danaco-id-0374
program: argos-translate
plik: references/dzialanie-cli.md
temat: "Jak argos-translate przetwarza argumenty i tekst: cztery tryby wywołania, standardowe wejście, błędy, akapity i zdania, zmienne ARGOS_*, argospm"
---

# Działanie argos-translate krok po kroku

## Kiedy czytać ten plik

Czytaj go, gdy wynik `argos-translate` zaskakuje: tekst wraca bez zmian, program czeka na wejście, brakuje wierszy
w tłumaczeniu pliku, pojawia się błąd o niezainstalowanym języku albo trzeba zmienić ustawienia silnika
(zmienne `ARGOS_*`). Opis powstał z lektury kodu zainstalowanego środowiska `python-tlumacz` (moduły
`argostranslate.cli`, `translate`, `settings`, `argospm`) i z opakowania `/danaco-nexus/danaco-programs/bin/argos-translate`.

## Spis treści

1. Cztery tryby wywołania
2. Standardowe wejście i pusty argument
3. Błędy i kody wyjścia
4. Droga tekstu przez silnik
5. Zmienne środowiska ARGOS_*
6. Pakiety modeli i argospm
7. Co program zapisuje na dysku
8. Praca wyłącznie offline

## 1. Cztery tryby wywołania

Polecenie przyjmuje opcjonalny argument `TEKST` oraz opcje `--from-lang` (`-f`) i `--to-lang` (`-t`). Zachowanie zależy
od tego, które z trzech elementów podano.

| Podane | Co robi program |
|---|---|
| `TEKST` i oba języki | tłumaczy tekst i wypisuje wynik |
| `TEKST` bez dwóch języków | wypisuje tekst bez zmian (tłumaczenie tożsamościowe), bez żadnego błędu |
| oba języki bez `TEKST` | czyta cały tekst ze standardowego wejścia i tłumaczy |
| nic albo sam jeden język bez tekstu | wypisuje pomoc i kończy z kodem 0 |

Drugi wiersz jest najczęstszym źródłem pomyłek: pominięcie `--to-lang` nie kończy się błędem, tylko zwraca
oryginał. Kontroluj więc, czy wynik różni się od źródła. Gdy oba kody są takie same (`--from-lang pl --to-lang pl`),
silnik również zwraca tekst bez zmian, bo dla każdego zainstalowanego języka istnieje tłumaczenie tożsamościowe.

Opcje długie można skracać do jednoznacznego przedrostka (domyślne zachowanie `argparse`), dlatego wywołanie z
rejestru z `--from pl --to en` działa tak samo jak pełne `--from-lang pl --to-lang en`. W przepisach paczki
używane są pełne nazwy, bo nie zależą od reguł skracania.

## 2. Standardowe wejście i pusty argument

- Tekst ze standardowego wejścia jest czytany w całości (`"".join(sys.stdin)`), łącznie z końcowym znakiem nowej linii.
- Warunek wyboru źródła tekstu to prawdziwość argumentu `TEKST`. Pusty łańcuch `""` jest fałszywy, więc przy podanych
  obu językach program zamiast pustego tekstu czeka na standardowe wejście. W skrypcie, w którym zmienna może
  być pusta (`argos-translate -f pl -t en "$tekst"`), obsłuż ten przypadek: sprawdź zmienną przed wywołaniem
  albo przekieruj wejście z pliku.
- Wynik jest wypisywany instrukcją `print`, więc po tłumaczeniu pojawia się jeden dodatkowy znak nowej linii.
  Tłumaczenie tekstu, który kończy się znakiem nowej linii, kończy się więc pustym wierszem. Przy zliczaniu wierszy
  przycinaj końcowe znaki nowej linii po obu stronach (robi to `scripts/tlumacz-plik.sh`).

## 3. Błędy i kody wyjścia

| Sytuacja | Komunikat | Kod |
|---|---|---|
| kod języka nie jest zainstalowany | `argos-translate: error: 'de' is not an installed language.` (po wierszu `usage:`) | 2 |
| brak argumentów | pomoc programu (opis `Open-source offline translation.`) | 0 |
| tłumaczenie poprawne | tekst na standardowym wyjściu | 0 |

Kody języków sprawdzane są po kolei: najpierw `--from-lang`, potem `--to-lang`. Komunikat o błędzie trafia na
standardowe wyjście błędów, więc przy przekierowaniu samego wyniku do pliku nie wpadnie do tłumaczenia.
Kody są dwuliterowe (ISO 639-1): `pl`, `en`. Opcji `--version` program nie ma.

## 4. Droga tekstu przez silnik

Silnikiem jest CTranslate2 z modelami Argos. Dla jednego wywołania przebieg jest następujący.

1. Tekst jest dzielony po znaku nowej linii na akapity. Każdy wiersz wejścia to osobny akapit, więc układ wierszy
   pliku jest zachowany, a puste wiersze zostają puste.
2. Każdy akapit jest dzielony na zdania. Na tym serwerze opakowanie ustawia `ARGOS_CHUNK_TYPE=MINISBD`, czyli podział
   modelem MiniSBD.
3. Zdania są tokenizowane modelem sentencepiece pakietu i tłumaczone partiami (`translate_batch`) z wiązką 4,
   karą za długość 0,2 i zastępowaniem słów nieznanych modelowi.
4. Tłumaczenia zdań są składane w akapit, a akapity łączone znakiem nowej linii. Początkowe znaki nowej linii
   są obcinane, więc puste wiersze na początku tekstu znikają, a pozostałe wiersze zostają na swoich miejscach.

Z tego przebiegu wynika kilka praktycznych reguł:

- Liczba niepustych wierszy wyniku powinna równać się liczbie niepustych wierszy źródła. Rozbieżność jest
  sygnałem do sprawdzenia tekstu.
- Zdania są tłumaczone niezależnie od siebie, więc model nie rozwiąże zaimka ani skrótu, który odsyła do
  poprzedniego zdania lub wiersza. Zdanie zależne od kontekstu sprawdź w wyniku ze szczególną uwagą.
- Znaczniki Markdown i HTML są dla modelu zwykłym tekstem i potrafią się rozjechać. Tłumacz czysty tekst, a
  formatowanie składaj po fakcie.
- Polecenie zwraca jedną, najlepszą hipotezę. Alternatywy (`hypotheses`) są dostępne tylko przez API Pythona.

## 5. Zmienne środowiska ARGOS_*

Opakowanie ustawia trzy zmienne, jeśli nie ma ich w otoczeniu. Pozostałe mają wartości domyślne ze środowiska.

| Zmienna | Wartość na serwerze | Znaczenie |
|---|---|---|
| `ARGOS_PACKAGES_DIR` | `/danaco-nexus/danaco-programs/modele/dokumenty/argos-translate` | katalog z modelami (ustawia opakowanie) |
| `ARGOS_DEVICE_TYPE` | `cpu` | urządzenie obliczeń, dozwolone `cpu` i `cuda` (ustawia opakowanie) |
| `ARGOS_CHUNK_TYPE` | `MINISBD` | sposób podziału na zdania: `DEFAULT`, `ARGOSTRANSLATE`, `STANZA`, `SPACY`, `MINISBD` (ustawia opakowanie) |
| `ARGOS_BEAM_SIZE` | 4 | szerokość wiązki |
| `ARGOS_BATCH_SIZE` | 32 | rozmiar partii w tokenach |
| `ARGOS_INTER_THREADS` | 1 | liczba równoległych tłumaczeń |
| `ARGOS_INTRA_THREADS` | 0 | liczba wątków na jedno tłumaczenie (0 oznacza ustawienie biblioteki) |
| `ARGOS_COMPUTE_TYPE` | `auto` | typ obliczeń CTranslate2 |
| `ARGOS_DEBUG` | wyłączone | wartość `1` włącza dziennik diagnostyczny |

Wartość ze zmiennej środowiska ma pierwszeństwo przed plikiem ustawień `settings.json` w katalogu konfiguracji.
Zmiennej `ARGOS_MODEL_PROVIDER` (wartości `OPENNMT`, `LIBRETRANSLATE`, `OPENAI`) nie zmieniaj: dwa ostatnie
dostawcy wysyłają tekst do usług zewnętrznych, a skill dotyczy wyłącznie pracy offline.

## 6. Pakiety modeli i argospm

Modele pl→en i en→pl leżą jako pakiety w katalogu `ARGOS_PACKAGES_DIR`. Zarządza nimi polecenie `argospm`.

| Polecenie | Działanie | Uwagi |
|---|---|---|
| `argospm list` | wypisuje nazwy zainstalowanych pakietów, jedna na wiersz | bezpieczne; wynik zawiera `translate-pl_en` i `translate-en_pl` |
| `argospm search --from-lang pl` | pokazuje pakiety z indeksu zdalnego | wymaga sieci i indeksu |
| `argospm update` | pobiera indeks pakietów | wymaga sieci |
| `argospm install NAZWA` | pobiera i instaluje pakiet | zmienia katalog modeli, decyzja właściciela serwera |
| `argospm remove NAZWA` | usuwa pakiet | zmienia katalog modeli, decyzja właściciela serwera |

Nowe pary językowe instaluje wyłącznie właściciel serwera. Do tłumaczenia na inne języki służy `madlad`.

## 7. Co program zapisuje na dysku

Import silnika tworzy katalogi danych, konfiguracji i pamięci podręcznej (`argos-translate`) w miejscach z
`XDG_DATA_HOME`, `XDG_CONFIG_HOME` i `XDG_CACHE_HOME`, a gdy ich brak, w katalogu domowym. Model podziału na zdania
MiniSBD ma własny podkatalog `minisbd` w katalogu danych. Zgodnie z zasadami serwera nie zapisuje się w katalogu domowym:
przy błędzie `Permission denied` w `~/.local` lub `~/.config` ustaw te trzy zmienne na katalog w `$TMPDIR`.

## 8. Praca wyłącznie offline

Tłumaczenie z dostawcą `OPENNMT` (domyślnym) odbywa się lokalnie na procesorze i nie wysyła tekstu poza serwer. Poza
serwerem lądują tylko dane poleceń `argospm update`, `search` i `install`, które pobierają indeks i pakiety.
Dla poufnych dokumentów to właśnie jest uzasadnienie wyboru tego programu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `argos-translate` · danaco-id-0374 · plik `references/dzialanie-cli.md`
