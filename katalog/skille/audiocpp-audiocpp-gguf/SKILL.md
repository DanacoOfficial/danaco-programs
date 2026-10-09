---
name: audiocpp-audiocpp-gguf
description: "audiocpp-audiocpp_gguf: inspektor i konwerter wag silnika audio.cpp (ggml): pokazuje zawartość pliku GGUF modelu dźwięku (liczba tensorów, rodzina specyfikacji, osadzone pliki) opcją inspect oraz zamienia wagi safetensors lub PyTorch na GGUF z kwantyzacją (f16, bf16, q8_0, q4_k i inne, z keep-type, sidecar i specyfikacją rodziny). Użyj, gdy pada: zajrzyj do pliku GGUF modelu dźwięku, ile tensorów i jaka kwantyzacja, przygotuj model dźwięku do audio.cpp, zmniejsz model kwantyzacją, sprawdź komplet pakietu MiniMax Music 3. Wynik zapisuj w katalogu projektu lub w TMPDIR. Do modeli językowych GGUF służą narzędzia llama.cpp, do uruchamiania modeli audiocpp-audiocpp_cli, a serwer HTTP to audiocpp-audiocpp_server."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program audio.cpp: licencja projektu w src/LICENSE (zgodna z MIT); wagi każdego modelu mają własną licencję (docs/model_licenses.md)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0485
  program: audiocpp-audiocpp_gguf
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "dev"
---

# audiocpp-audiocpp_gguf

Skill opisuje polecenie `audiocpp-audiocpp_gguf`: narzędzie z pakietu audio.cpp do podglądu plików GGUF modeli dźwięku i do konwersji wag na GGUF z kwantyzacją.
Uruchamianie modeli opisuje skill `audiocpp-audiocpp-cli`, a serwer HTTP skill `audiocpp-audiocpp-server`.

## Do czego służy

Program ma dwa tryby pracy:

- **inspekcja** (`--inspect PLIK.gguf`): odczytuje nagłówek i metadane pliku GGUF i wypisuje liczbę tensorów, rodzinę specyfikacji i osadzone pliki pomocnicze;
- **konwersja** (`--input ... --output ... --type ... --family ...`): zamienia wagi modelu dźwięku na GGUF, opcjonalnie z kwantyzacją, aby model był mniejszy i
  szybszy w ładowaniu.

Zastosowania:

- sprawdzenie, jakiej rodziny i ile tensorów ma plik GGUF modelu dźwięku,
- kontrola kompletu plików pakietu przed uruchomieniem modelu,
- przygotowanie modelu dźwięku do audio.cpp z wag safetensors lub PyTorch,
- zmniejszenie modelu kwantyzacją (q8_0, q4_k i niższe) z porównaniem jakości.

Na serwerze nie ma innych wag źródłowych niż pakiet MiniMax Music 3 (już w GGUF) i pakiety lektora, więc w praktyce najczęściej wykonujesz inspekcję. Konwersja
wymaga dostarczenia oryginalnych wag.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Dlaczego |
|---|---|---|
| podgląd pliku GGUF modelu dźwięku | `audiocpp-audiocpp_gguf` | inspektor audio.cpp |
| konwersja wag modelu dźwięku do GGUF | `audiocpp-audiocpp_gguf` | zna rodziny audio.cpp |
| opis pakietu przed uruchomieniem modelu | `audiocpp-audiocpp_cli --inspect` | opisuje komplet komponentów |
| uruchomienie modelu | `audiocpp-audiocpp_cli` | wiersz poleceń silnika |
| usługa HTTP | `audiocpp-audiocpp_server` | modele w pamięci |
| podgląd lub kwantyzacja modeli językowych GGUF | narzędzia llama.cpp | inny rodzaj modeli |
| muzyka z polskim tekstem | `acestep-cpp` | własne wagi i program |

Zasada rozstrzygania: gdy plik GGUF należy do modelu dźwięku z rodziny audio.cpp, użyj tego programu. Dla modeli językowych wybierz narzędzia llama.cpp.

### Czego program nie robi

- Nie uruchamia modeli i niczego nie generuje.
- Nie obsługuje modeli językowych GGUF.
- Nie pobiera wag.
- Nie konwertuje bez specyfikacji rodziny, chyba że wskazano opcję prób `--allow-missing-model-spec`.
- Nie ocenia jakości dźwięku po kwantyzacji; ocenia ją człowiek odsłuchem.

## Instalacja i ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/audiocpp-audiocpp_gguf` (binarium, nie czytaj go `cat`) |
| Źródła i dokumentacja | `/danaco-nexus/danaco-programs/dzwiek/audio-cpp/src` (`docs/gguf.md`, `docs/models/<rodzina>.md`) |
| Specyfikacje rodzin | `/danaco-nexus/danaco-programs/dzwiek/audio-cpp/src/model_specs/<rodzina>.json` |
| Pakiet MiniMax Music 3 | `/danaco-nexus/danaco-programs/modele/muzyka/minimax-music3-gguf/` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |

Katalog modeli `/danaco-nexus/danaco-programs/modele` wymaga uprawnień grupy zapisu, więc wyniki konwersji zapisuj w katalogu projektu albo w `$TMPDIR`.

## Zasady uruchamiania

1. **Inspekcja przed konwersją.** Sprawdź plik źródłowy i docelowy narzędziem `--inspect`.
2. **Wynik poza katalogiem programu.** Katalog projektu lub `$TMPDIR`.
3. **Specyfikacja rodziny wymagana.** Bez niej konwersja się zatrzymuje.
4. **Pamięć jak dla pełnych wag.** Sprawdź `free -g` przed konwersją dużego modelu.
5. **Najpierw `q8_0`.** Potem niższe typy po porównaniu jakości odsłuchem i metryką.
6. **Wrażliwe warstwy w wyższej precyzji.** `--keep-type wzorzec=f16`.
7. **Nie nadpisuj wag bez polecenia.** `--overwrite` stosuj świadomie.
8. **Sprawdź miejsce na dysku.** Pliki GGUF są duże.
9. **Licencja wag przed dystrybucją.** `docs/model_licenses.md`.
10. **Opcje tylko z pomocy programu.** Nie dopisuj flag z pamięci.

## Opcje

| Opcja | Działanie |
|---|---|
| `--inspect PLIK` | opis pliku GGUF bez konwersji |
| `--input PLIK` lub `--input nazwa=PLIK` | wagi źródłowe, wielokrotnie dla komponentów |
| `--output PLIK` | plik GGUF wynikowy |
| `--type TYP` | `orig`, `f16`, `bf16`, `q8_0`, `q2_k` do `q6_k` |
| `--family RODZINA` | rodzina modelu |
| `--root KATALOG` | katalog modelu źródłowego |
| `--keep-type wzorzec=typ` | warstwy w podanym typie |
| `--exclude-prefix PREFIKS` | pominięcie tensorów o prefiksie |
| `--sidecar` | dołączenie plików towarzyszących |
| `--overwrite` | nadpisanie istniejącego wyniku |
| `--allow-missing-model-spec` | zgoda na brak specyfikacji; tylko próby |

Szczegóły konwersji i kwantyzacji: `references/konwersja-i-kwantyzacja.md`. Inspekcja i pakiet MiniMax Music 3: `references/inspekcja-pakietow.md`.

## Przepisy

Przepisy uruchamiane robią wyłącznie inspekcję plików istniejącego pakietu; nie ładują modeli i nie zapisują plików poza `$TMPDIR`.

### Przepis 1: pomoc zawiera opcję inspekcji

```bash przepis
audiocpp-audiocpp_gguf --help 2>&1 | grep -o -e '--inspect' | sort -u
# oczekiwane: --inspect
```

### Przepis 2: pomoc zawiera opcję typu kwantyzacji

```bash przepis
audiocpp-audiocpp_gguf --help 2>&1 | grep -o -e '--type' | sort -u
# oczekiwane: --type
```

### Przepis 3: liczba tensorów wokodera

```bash przepis
M=/danaco-nexus/danaco-programs/modele/muzyka/minimax-music3-gguf
audiocpp-audiocpp_gguf --inspect "$M/vocoder.gguf" 2>&1 | grep -o 'tensors=[0-9]*' | sort -u
# oczekiwane: tensors=121
```

### Przepis 4: rodzina specyfikacji wokodera

```bash przepis
M=/danaco-nexus/danaco-programs/modele/muzyka/minimax-music3-gguf
audiocpp-audiocpp_gguf --inspect "$M/vocoder.gguf" 2>&1 | grep -o 'model_spec_family=[A-Za-z0-9_]*' | sort -u
# oczekiwane: model_spec_family=minimax_music3
```

### Przepis 5: kod wyjścia inspekcji

```bash przepis
M=/danaco-nexus/danaco-programs/modele/muzyka/minimax-music3-gguf
audiocpp-audiocpp_gguf --inspect "$M/vocoder.gguf" > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 6: inspekcja nieistniejącego pliku kończy się błędem

```bash przepis
audiocpp-audiocpp_gguf --inspect /danaco-nexus/danaco-cache/brak-takiego-pliku.gguf > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=1
```

### Przepis 7: opis wszystkich plików pakietu skryptem z paczki

```bash przepis
sh "$SKILL_DIR/scripts/opisz-pakiet-gguf.sh" /danaco-nexus/danaco-programs/modele/muzyka/minimax-music3-gguf | grep -c '^vocoder.gguf:'
# oczekiwane: 1
```

### Przepis 8: konwersja wag do q8_0

```bash przepis-bez-uruchomienia
# powód: wymaga wag źródłowych w formacie safetensors, których na serwerze nie ma
audiocpp-audiocpp_gguf --input model.safetensors --output "$TMPDIR/model-q8_0.gguf" --type q8_0 --family kokoro_tts
```

### Przepis 9: pakiet z kilku komponentów

```bash przepis-bez-uruchomienia
# powód: wymaga wag źródłowych komponentów i katalogu modelu, których na serwerze nie ma
audiocpp-audiocpp_gguf --input enc=encoder.safetensors --input dec=decoder.safetensors \
  --output "$TMPDIR/pakiet-q4_k.gguf" --type q4_k --family RODZINA --root KATALOG_MODELU
```

## Scenariusze zleceń

### A. Podgląd pliku GGUF

1. Wskaż plik i uruchom `--inspect`.
2. Zanotuj liczbę tensorów, rodzinę specyfikacji i osadzone pliki.
3. Brak rodziny zgłoś: plik wymaga specyfikacji przy uruchomieniu albo należy do innego rodzaju modeli.

### B. Kontrola kompletu pakietu

1. Uruchom `scripts/opisz-pakiet-gguf.sh KATALOG`.
2. Sprawdź, że każdy plik ma wiersz z rozmiarem, tensorami i rodziną.
3. Porównaj listę plików z tabelą w `references/inspekcja-pakietow.md` albo z dokumentacją rodziny.
4. Opisz cały pakiet bez ładowania modelu poleceniem `audiocpp-audiocpp_cli --inspect`.

### C. Konwersja z kwantyzacją

1. Ustal rodzinę i sprawdź specyfikację w `src/model_specs`.
2. Sprawdź pamięć (`free -g`) i miejsce na dysku.
3. Wykonaj konwersję do `q8_0` w `$TMPDIR` lub katalogu projektu.
4. Opisz wynik (`--inspect`) i uruchom krótkie zadanie modelem poleceniem `audiocpp-audiocpp_cli`.
5. Porównaj jakość odsłuchem; dopiero potem rozważ `q4_k`.
6. Zapisz typ, rozmiar i wynik porównania w raporcie.

### D. Zmniejszenie istniejącego modelu

1. Sprawdź, czy dostępne są wagi źródłowe; kwantyzacja z już skwantyzowanego pliku niskiej precyzji nie odtwarza jakości.
2. Wykonaj konwersję do nowego pliku, bez nadpisywania oryginału.
3. Porównaj rozmiary i jakość.

## Najczęstsze pułapki

1. **Zapis wyniku w katalogu programu lub modeli.** Błąd uprawnień.
2. **Brak specyfikacji rodziny.** Konwersja zatrzymuje się.
3. **Za mało pamięci przy dużym modelu.** Sprawdź `free -g`.
4. **Zbyt agresywna kwantyzacja.** Spadek jakości; zaczynaj od `q8_0`.
5. **Użycie do modeli językowych.** Właściwe są narzędzia llama.cpp.
6. **Nadpisanie wagi bez kopii zatwierdzonej przez właściciela.** `--overwrite` tylko na polecenie.
7. **Brak miejsca na dysku.** Sprawdź `df -h` w miejscu zapisu.
8. **Założenie, że brak rodziny oznacza uszkodzenie.** Plik może po prostu nie mieć wbudowanej specyfikacji.
9. **Uznanie inspekcji za test działania modelu.** Dopiero uruchomienie zadania to potwierdza.
10. **Pominięcie plików towarzyszących.** Tokenizer często wymaga `--sidecar`.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd uprawnień przy zapisie | docelowy katalog tylko do odczytu | zapisz w katalogu projektu lub `$TMPDIR` |
| komunikat o braku specyfikacji rodziny | rodzina bez pliku w `model_specs` | wskaż istniejącą rodzinę albo dostarcz specyfikację |
| zabicie procesu przy konwersji | brak pamięci | zwolnij pamięć lub użyj maszyny z większą pamięcią |
| plik wynikowy za duży | zbyt wysoka precyzja | niższy typ po porównaniu jakości |
| model po konwersji brzmi gorzej | zbyt niska precyzja | wyższy typ lub `--keep-type` dla wrażliwych warstw |
| brak tokenizera w pakiecie | nie dołączono plików towarzyszących | `--sidecar` |
| inspekcja bez rodziny | plik bez wbudowanej specyfikacji | podaj specyfikację przy uruchomieniu modelu |

## Weryfikacja wyniku

1. Plik wynikowy istnieje i ma oczekiwany rozmiar dla wybranego typu.
2. `--inspect` pliku wynikowego zwraca kod 0, liczbę tensorów i rodzinę zgodne z oczekiwaniem.
3. Krótkie zadanie modelem (`audiocpp-audiocpp_cli`) kończy się powodzeniem.
4. Jakość porównana odsłuchem z wersją odniesienia.
5. W raporcie: typ, rozmiar, rodzina, liczba tensorów, miejsce zapisu i wynik porównania.

## Łączenie z innymi programami

1. `audiocpp-audiocpp_cli` uruchamia modele i opisuje komplet pakietu (`--inspect`).
2. `audiocpp-audiocpp_server` ładuje modele z jednym plikiem GGUF z konfiguracji.
3. `ffmpeg` i `sox` służą do obróbki i porównań dźwięku po kwantyzacji.
4. `du` i `df` sprawdzają rozmiar plików i miejsce.
5. Narzędzia llama.cpp obsługują modele językowe GGUF.

## Listy kontrolne

### Przed konwersją

- [ ] Rodzina ma specyfikację w `src/model_specs`.
- [ ] Wagi źródłowe są dostępne.
- [ ] Pamięć i miejsce na dysku sprawdzone.
- [ ] Miejsce zapisu poza katalogiem programu.

### Po konwersji

- [ ] Inspekcja pliku wynikowego zgodna z oczekiwaniem.
- [ ] Krótki test modelem wykonany.
- [ ] Jakość porównana z wersją odniesienia.
- [ ] Licencja wag sprawdzona.

## Wzór raportu

| Pole | Treść |
|---|---|
| Plik | ścieżka i rozmiar |
| Rodzina | rodzina specyfikacji |
| Typ | kwantyzacja |
| Tensory | liczba tensorów |
| Weryfikacja | wynik inspekcji i testu modelem |
| Uwagi | ograniczenia, licencja |

## Rozstrzyganie niejasności w zleceniu

- „Zajrzyj do modelu”: wykonaj inspekcję pliku; dla pakietu użyj skryptu z paczki.
- „Zmniejsz model”: ustal, czy są wagi źródłowe i jaka jakość jest akceptowalna.
- „Zrób GGUF z modelu”: ustal rodzinę i dostępność specyfikacji.
- „Sprawdź model językowy”: wskaż narzędzia llama.cpp.
- „Czy pakiet jest kompletny”: skrypt opisujący pliki i `audiocpp-audiocpp_cli --inspect`.

## Najczęstsze pytania

**Czy inspekcja ładuje model do pamięci?**
Nie; czyta nagłówek i metadane.

**Jaki typ kwantyzacji wybrać?**
Zacznij od `q8_0`; `q4_k` daje model około 3,5 razy mniejszy od f16 z zauważalną, zwykle akceptowalną stratą.

**Gdzie zapisać wynik?**
W katalogu projektu lub `$TMPDIR`.

**Czy mogę kwantyzować model językowy?**
Nie tym programem; użyj narzędzi llama.cpp.

**Czy na serwerze są wagi do konwersji?**
Nie, poza pakietami już w GGUF; wagi źródłowe trzeba dostarczyć.

## Słownik pojęć

- **GGUF:** format pliku wag używany przez ggml.
- **Tensor:** tablica wag w pliku.
- **Rodzina modelu:** typ architektury opisany specyfikacją.
- **Kwantyzacja:** zmniejszenie precyzji wag dla mniejszego pliku.
- **Plik towarzyszący (sidecar):** plik pomocniczy, na przykład tokenizer.
- **Specyfikacja rodziny:** plik JSON opisujący układ modelu w audio.cpp.

## Kolejność działań przy zleceniu

1. Ustal, czy zadanie to inspekcja czy konwersja.
2. Sprawdź, czy plik lub wagi istnieją i czy są czytelne.
3. Dla inspekcji uruchom `--inspect` albo skrypt opisujący pakiet.
4. Dla konwersji sprawdź specyfikację rodziny, pamięć i miejsce.
5. Wykonaj konwersję do `q8_0` poza katalogiem programu.
6. Opisz plik wynikowy i uruchom krótki test modelem.
7. Porównaj jakość i dopiero wtedy rozważ niższy typ.
8. Zapisz wynik i opisz go w raporcie.

## Dane i prywatność

- Wagi modeli mogą podlegać licencji ograniczającej dystrybucję; sprawdź ją przed udostępnieniem wyniku konwersji.
- Pliki GGUF nie zawierają danych użytkowników, ale tokenizer i metadane mogą zawierać nazwy i opisy twórców modelu.
- Nie przekazuj wag na zewnątrz serwera bez polecenia właściciela.

## Granice zastosowania

Program potwierdza strukturę pliku GGUF, ale nie dowodzi poprawności ani jakości modelu. Ostateczną ocenę wykonuje uruchomienie modelu i odsłuch. Zlecenia dotyczące
rodzin bez specyfikacji w `src/model_specs` wymagają osobnej pracy nad specyfikacją i zgłoś je jako osobne zadanie.

## Dobór typu kwantyzacji

| Cel | Typ | Uzasadnienie |
|---|---|---|
| punkt odniesienia jakości | `f16` lub `bf16` | połowa precyzji, mała strata |
| bezpieczna oszczędność miejsca | `q8_0` | niemal bez straty jakości |
| mały model do pracy na CPU | `q4_k` | około 3,5 razy mniejszy od f16, strata zwykle akceptowalna |
| próba minimalnego rozmiaru | `q2_k` | największa strata jakości, tylko po odsłuchu |
| zachowanie typu źródłowego | `orig` | bez zmiany precyzji |

Pakiet MiniMax Music 3 na dysku jest w `q4_k` (model językowy 7,2 GB, transformer 1,4 GB, dekoder RVQ 406 MB), a wokoder i koder warunków nie mają przyrostka
typu w nazwie. Wybór typu zależy od tego, czy ważniejsza jest jakość, czy rozmiar i czas ładowania.

## Procedura porównania jakości po kwantyzacji

1. Wygeneruj ten sam wynik modelem w wersji odniesienia i w wersji skwantyzowanej, z tym samym opisem i seedem.
2. Porównaj długość, głośność i brak przesterowania (`sox --i`, `volumedetect`).
3. Porównaj widmo (`sox -n spectrogram`), szukając pasm i artefaktów.
4. Przekaż oba pliki do odsłuchu; ocena artystyczna należy do człowieka.
5. Zapisz wynik porównania obok parametrów konwersji.
6. Jeśli strata jest słyszalna, wróć do wyższego typu lub zachowaj wrażliwe warstwy w `f16` opcją `--keep-type`.

## Plan zasobów przed konwersją

| Zasób | Jak sprawdzić | Uwaga |
|---|---|---|
| pamięć | `free -g` | rzędu rozmiaru wag w pełnej precyzji |
| miejsce na dysku | `df -h` w miejscu zapisu | źródło i wynik jednocześnie |
| obciążenie | `uptime` | konwersja zajmuje procesor i pamięć |
| uprawnienia zapisu | próba `touch` w katalogu docelowym | katalog projektu lub `$TMPDIR` |

Konwersję dużego modelu uruchamiaj w tle z niskim priorytetem (`nice -n 10`) i z dziennikiem, a nie w trakcie dużego obciążenia serwera.

## Praca z plikami towarzyszącymi

Pakiet modelu składa się zwykle z kilku plików: wag w GGUF, konfiguracji i tokenizera. Opcja `--sidecar` dołącza pliki towarzyszące do pakietu wynikowego, a
`--exclude-prefix` pomija tensory o wskazanym prefiksie. Po konwersji zawsze porównaj zawartość pakietu wynikowego z układem opisanym w `src/docs/models/RODZINA.md`:
brakujący plik pakietu kończy się dopiero błędem ładowania w `audiocpp-audiocpp_cli`, a nie przy konwersji.

## Odczyt wyniku inspekcji w raporcie

| Wiersz wyniku | Jak opisać w raporcie |
|---|---|
| `tensors=N` | liczba tensorów w pliku |
| `model_spec_family=RODZINA` | rodzina modelu z metadanych |
| brak rodziny | plik bez wbudowanej specyfikacji; wymaga `--model-spec-override` przy uruchomieniu |
| osadzone pliki | pliki towarzyszące zapisane w GGUF |

Nie przepisuj do raportu całego wyniku inspekcji: wybierz wskaźniki istotne dla zlecenia i wskaż polecenie, którym można go odtworzyć.

## Przykładowy przebieg zlecenia: kontrola pakietu przed uruchomieniem modelu

1. Zlecenie: "sprawdź, czy pakiet MiniMax Music 3 jest kompletny".
2. Uruchomienie `scripts/opisz-pakiet-gguf.sh` na katalogu pakietu.
3. Porównanie listy plików z tabelą w `references/inspekcja-pakietow.md`: pięć plików GGUF.
4. Opis całego pakietu poleceniem `audiocpp-audiocpp_cli --task gen --family minimax_music3 --model KATALOG --backend cpu --inspect`.
5. Raport: pliki, rozmiary, liczba tensorów, rodzina, kod wyjścia inspekcji; informacja, że ładowania modelu nie wykonywano.

## Przykładowy przebieg zlecenia: zmniejszenie modelu

1. Zlecenie: "zmniejsz model dźwięku X, żeby szybciej się ładował".
2. Sprawdzenie, że wagi źródłowe są dostępne i że rodzina ma specyfikację.
3. Sprawdzenie pamięci i miejsca; wybór miejsca zapisu w katalogu projektu.
4. Konwersja do `q8_0`, inspekcja wyniku, krótki test modelem.
5. Porównanie jakości; ewentualnie `q4_k` po odsłuchu.
6. Raport: typy, rozmiary, czas ładowania przed i po, wynik porównania, licencja.

## Zasady oddawania wyniku

1. Podaj ścieżkę pliku wynikowego, jego rozmiar, typ i rodzinę.
2. Podaj wynik inspekcji oraz wynik krótkiego testu modelem.
3. Zaznacz, że ocena jakości dźwięku należy do człowieka.
4. Wskaż licencję wag i ograniczenia dystrybucji.
5. Nie zostawiaj plików pośrednich ani kopii zapasowych bez zlecenia.

## Granice odpowiedzialności wykonawcy

- Wykonawca opisuje pliki i wykonuje konwersję zgodnie ze specyfikacją rodziny.
- Wykonawca nie ocenia artystycznie wyniku modelu po kwantyzacji.
- Wykonawca nie dystrybuuje skonwertowanych wag poza serwer bez polecenia właściciela.
- Wykonawca zgłasza brak specyfikacji rodziny jako blokadę zlecenia, a nie omija jej na własną rękę.

## Pytania do zamawiającego przed konwersją

1. Jaki model i jakiej rodziny ma zostać przekonwertowany?
2. Skąd pochodzą wagi źródłowe i jaką mają licencję?
3. Jaki jest cel: mniejszy rozmiar, szybsze ładowanie czy zgodność z audio.cpp?
4. Jaka utrata jakości jest akceptowalna i kto oceni wynik odsłuchem?
5. Gdzie ma trafić wynik i czy wolno go udostępniać innym?

Bez odpowiedzi na pierwsze dwa pytania nie rozpoczynaj konwersji: nie ma na czym pracować albo nie wiadomo, czy wolno.

## Częste komunikaty i ich znaczenie

| Komunikat lub objaw | Znaczenie | Działanie |
|---|---|---|
| brak specyfikacji rodziny | rodzina nie ma pliku w `model_specs` | wskaż istniejącą rodzinę lub zgłoś blokadę |
| błąd zapisu | docelowy katalog tylko do odczytu | zmień miejsce zapisu |
| plik wynikowy już istnieje | zabezpieczenie przed nadpisaniem | inna nazwa albo `--overwrite` na polecenie |
| proces zakończony bez komunikatu | brak pamięci | zwolnij pamięć i powtórz |
| liczba tensorów inna niż oczekiwana | pominięte prefiksy lub inna rodzina | sprawdź `--exclude-prefix` i `--family` |

## Wskazówki praktyczne

1. Przed każdą konwersją opisz plik źródłowy, jeśli jest w GGUF, aby znać punkt wyjścia.
2. Nazwę pliku wynikowego buduj z nazwy modelu i typu, na przykład `model-q8_0.gguf`.
3. Konwersje wykonuj pojedynczo; równoległe zajmują pamięć i dysk.
4. Dziennik konwersji trzymaj w `$TMPDIR` i usuń po zakończeniu pracy.
5. Wynik przenoś do docelowego katalogu dopiero po pozytywnej weryfikacji.
6. Nie zostawiaj wyników pośrednich w katalogu programu ani w katalogu domowym konta.

## Pliki paczki

- `references/konwersja-i-kwantyzacja.md`: sięgnij po nią, gdy konwertujesz wagi na GGUF, dobierasz typ kwantyzacji, `--keep-type` i `--sidecar` albo planujesz pamięć i miejsce zapisu.
- `references/inspekcja-pakietow.md`: sięgnij po nią, gdy sprawdzasz plik GGUF lub komplet pakietu MiniMax Music 3 albo odróżniasz audio.cpp od narzędzi llama.cpp.
- `scripts/opisz-pakiet-gguf.sh`: uruchom go z katalogiem plików GGUF, żeby dostać wiersz z rozmiarem, liczbą tensorów i rodziną dla każdego pliku.

## Licencja programu

audio.cpp jest wydawany na licencji projektu (plik `src/LICENSE`, zgodna z MIT), ggml na licencji MIT. Każdy model ma własną licencję w `src/docs/model_licenses.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiocpp-audiocpp-gguf` · danaco-id-0485 · plik `SKILL.md`
