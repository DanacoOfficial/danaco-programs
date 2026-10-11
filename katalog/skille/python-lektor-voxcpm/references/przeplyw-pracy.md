---
skill: python-lektor-voxcpm
danaco-id: danaco-id-0526
program: python-lektor-voxcpm
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do dostarczonego lektora: kolejność kroków, decyzje na każdym etapie, budżet czasu"
---

# Przepływ pracy: od zlecenia do lektora w celu dostawy

## Kiedy czytać ten plik

Czytaj na początku zlecenia lektora i za każdym razem, gdy nie wiesz, co robić dalej. Kolejność ma znaczenie, bo
syntezy kosztują minuty procesora, a błąd wychwycony na etapie tekstu jest tańszy niż błąd wychwycony po całym nagraniu.

## Etapy

| Krok | Co robisz | Wynik | Zatrzymaj się, gdy |
|---|---|---|---|
| 1. Koncepcja | karta głosu: rdzeń, słuchacz, złoża, trzy kierunki, tempo, emocja (`koncepcja-glosu.md`) | wypełniona `karta-glosu.yaml` | kierunki różnią się tylko tempem |
| 2. Tekst | `przygotuj_tekst.py`, przegląd zamian, zapis fonetyczny nazw, podział na zdania (`przygotowanie-tekstu.md`) | `tekst-gotowy.txt` bez cyfr | skrypt zwraca kod 1 |
| 3. Warianty | `warianty.tsv`: po jednym wierszu na kierunek, zdanie próbne 15–25 s mowy; `seria_glosow.py --ziarna 7,11,23` | `w/NAZWA-sZIARNO.wav`, `czasy.tsv` | pamięć: sprawdź `free -g` przed startem |
| 4. Ocena | `ocena_wariantow.sh warianty.tsv w/` | `miary.tsv`: WER, CER, znaki_pl, tempo, pauzy, LUFS, CE, PQ, CU | wszystkie warianty poza progiem: popraw tekst lub opis, nie ziarno |
| 5. Wybór | progi z `kryteria-jakosci.md` odsiewają, o idei decydujesz Ty; wpis w karcie: wariant, ziarno, powód z liczbami | wybrany kierunek i ziarno | dwa warianty na remis: wybierz ten, który lepiej pasuje do idei, nie ten z wyższym CE |
| 6. Tekst długi | `lektor_voxcpm.py` z wybranym opisem lub próbką i ziarnem; cały tekst zdanie po zdaniu | `lektor.wav`, `lektor.segmenty.tsv`, katalog `lektor.segmenty/` | ostrzeżenie o poziomie segmentu (±3 dB od mediany) |
| 7. Ocena całości | `ocena_wariantow.sh` na segmentach lub kontrolnej transkrypcji całości; słuchowo początek, łączenia, koniec | lista zdań do poprawy | WER segmentu > próg, znaki_pl < próg |
| 8. Poprawki | `--napraw 3,5:11` zmienia tylko wskazane zdania (inne ziarno lub poprawiony tekst), reszta z zapisu | poprawiony `lektor.wav` | liczba segmentów zmienia się: pełna synteza |
| 9. Dostawa | `dostawa_mowy.sh lektor.wav siec wynik wav,mp3` (cel −16 LUFS) albo `nadawanie` (−23 LUFS) | pliki ze statusem ZGODNY | status NIEZGODNY |
| 10. Porządek | wynik i karta w katalogu projektu, pliki robocze usunięte | | |

## Decyzje na rozwidleniach

- **Opis czy klon.** Gdy nikt nie dostarczył próbki i głos nie musi być czyjś: opis. Gdy ma być czyjś albo ma się
  powtórzyć w serii: wybierz wariant z opisu, użyj go jako próbki własnej i klonuj (`klon-glosu.md`).
- **Ziarno czy opis.** Ziarno zmienia drobne cechy tej samej koncepcji (rytm, akcenty, barwę w granicach opisu),
  opis zmienia koncepcję. Gdy wszystkie ziarna kierunku mają ten sam błąd (np. przekręcona nazwa), zmień tekst, nie ziarno.
- **Cały tekst naraz czy po zdaniach.** Zawsze po zdaniach (`lektor_voxcpm.py`): kontrola i naprawa jednego zdania
  bez ponownej syntezy reszty; stałe ziarno daje spójność.
- **Kiedy zdanie poprawiać, a kiedy dopisać do słownika.** Raz przekręcone słowo to ziarno albo zapis; to samo słowo
  w wielu zdaniach to wpis do `wymowa.tsv`.

## Budżet czasu (obciążenie serwera zmienia go kilkukrotnie)

Czas generowania zależy od obciążenia procesora: zmierzony czas na obciążonym serwerze jest wielokrotnie dłuższy niż
na spokojnym. Liczby: `pomiary.md`. Planuj tak:

1. Zmierz pierwszą serię (czasy w `czasy.tsv`: audio_s, czas_s, rtf) i przelicz na długość całego tekstu:
   czas całości ≈ rtf × długość docelowa + wczytanie modelu.
2. Wersje próbne (krok 3) rób na krótkim zdaniu, nie na całym tekście.
3. Serię i długi tekst uruchamiaj w tle (`run_in_background`) i pracuj nad tekstem lub kartą; zadania ciężkie na tym
   serwerze przechodzą przez wspólną kolejkę miejsc (jedno z kilku miejsc naraz), więc start może czekać na zwolnienie.
4. Obciążenie powyżej ok. 100 (`cat /proc/loadavg`) zamienia sekundy w minuty na zdanie (`pomiary.md`): nie zaczynaj wtedy serii,
   poczekaj na spadek albo zlecaj najkrótsze zdania.
5. Jeden proces modelu naraz na zlecenie (ok. 11 GB pamięci), `OMP_NUM_THREADS` najwyżej 8, `nice -n 10`, `timeout`.

## Lista kontrolna zakończenia

- [ ] Karta głosu wypełniona, wybór uzasadniony liczbami z `miary.tsv`.
- [ ] Tekst bez cyfr, nazwy obce zapisane fonetycznie i sprawdzone transkrypcją.
- [ ] `lektor.segmenty.tsv` zachowany razem z ziarnem i opisem (przepis na powtórkę i poprawki).
- [ ] Odsłuch człowieka lub zgoda zlecającego dla początku, łączeń i końca; miary nie wykrywają złego słowa.
- [ ] `dostawa_mowy.sh` zwrócił ZGODNY dla celu przeznaczenia.
- [ ] Pliki robocze usunięte, wyniki w katalogu projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `references/przeplyw-pracy.md`
