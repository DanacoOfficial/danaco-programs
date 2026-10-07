---
skill: copy-sprawdz
danaco-id: danaco-id-0383
program: copy-sprawdz
plik: references/languagetool-i-kody-wyjscia.md
temat: "Usługa LanguageTool na porcie 8010, kody wyjścia 0 1 3, adres usługi, wejście i wyjście, przetwarzanie hurtem, zamienniki"
---

# Usługa LanguageTool i kody wyjścia

## Kiedy czytać ten plik

Czytaj go, gdy `copy-sprawdz` kończy się kodem 3, gdy skrypt z `set -e` przerywa po kodzie 1, gdy chcesz sprawdzić wiele plików hurtem,
zmienić adres usługi albo użyć zamiennika, gdy usługi nie ma. Listę typowych błędów językowych opisuje `references/bledy-jezykowe.md`.

## Jak działa copy-sprawdz

`copy-sprawdz` wysyła tekst do lokalnej usługi LanguageTool (wersja 6.6, język pl-PL) i wypisuje uwagi z propozycjami poprawek. Usługa
działa na serwerze jako `danaco-nexus-languagetool` pod adresem `127.0.0.1:8010`. Tekst nie wychodzi poza serwer. Program napisany jest w Pythonie
i korzysta wyłącznie z biblioteki standardowej.

Wejście to plik UTF-8 albo `-` (standardowe wejście). Wyjście to lista uwag (z opcją `--json` obiekt JSON). Pomiar z 01.10.2026:
`echo 'Poszłem do sklepu wczoraj.' | copy-sprawdz -` zgłosił jedną uwagę `PL_SIMPLE_REPLACE` z poprawką "Poszedłem" i zakończył się kodem 1.

## Kody wyjścia

| Kod | Znaczenie | Postępowanie |
|---|---|---|
| 0 | brak uwag | tekst poprawny wedle usługi |
| 1 | usługa zgłosiła uwagi | przeczytaj listę i popraw; to nie awaria |
| 3 | usługa nie odpowiada | sprawdź usługę (`systemctl status danaco-nexus-languagetool`) |

W skryptach z `set -e` przechwyć kod zamiast traktować go jako awarię, na przykład:

```bash
copy-sprawdz tekst.txt || kod=$?
```

## Adres usługi

Domyślny adres to `127.0.0.1:8010`. Adres zmienisz opcją `--adres` albo zmienną środowiskową `COPY_LT_ADRES`. Język wskazuje opcja
`--jezyk` (domyślnie pl-PL). Opcji spoza tej listy nie dopisuj z pamięci; sprawdź je w pomocy polecenia.

## Brak usługi

Gdy usługa nie odpowiada, program kończy się kodem 3. Postępowanie:

1. Sprawdź stan usługi: `systemctl status danaco-nexus-languagetool` (odczyt stanu).
2. Zgłoś awarię właścicielowi serwera; nie restartuj usług bez polecenia.
3. Jako zamiennik użyj `languagetool -l pl-PL` (osobna JVM, wolniej) albo `hunspell -d pl_PL` do samej pisowni.
4. W raporcie zaznacz, którym narzędziem wykonano korektę.

## Hurtowe sprawdzanie

Przy wielu plikach skrypt `scripts/sprawdz-katalog.sh KATALOG` sprawdza wszystkie pliki `.txt` i wypisuje wiersz na plik: `OK`, `UWAGI`,
`USLUGA-NIEDOSTEPNA` albo `BLAD`. Kod wyjścia skryptu to 3 przy braku usługi, 1 przy plikach z uwagami, w pozostałych przypadkach 0. Przy
setkach opisów produktów jest to szybsze niż start JVM `languagetool` dla każdego pliku.

## Wyniki w formacie JSON

Opcja `--json` zwraca wynik maszynowy do przetwarzania i porównywania wersji. Przed napisaniem filtru obejrzyj kształt wyniku poleceniem
`jq 'keys'` na własnym pliku, bo nazwy pól mogą się zmieniać między wersjami.

## Praca z uwagami

1. Popraw błędy pisowni i gramatyki zgłoszone z propozycjami.
2. Uwagi o nazwach własnych (marka, model) pomiń, jeśli zapis jest zgodny z oficjalną nazwą.
3. Po poprawkach uruchom korektę ponownie, aż uwag nie będzie albo zostaną tylko uzasadnione wyjątki.
4. Zapisz w raporcie liczbę uwag przed i po oraz listę pominiętych.

## Dane i prywatność

Tekst nie wychodzi poza serwer, co pozwala sprawdzać teksty klientów bez udostępniania ich zewnętrznym usługom. Pliki z tekstami przechowuj
w katalogu projektu klienta lub w `$TMPDIR` i usuń je poleceniem `rm`, gdy przestaną być potrzebne.

## Zamienniki

| Narzędzie | Zastosowanie |
|---|---|
| `languagetool -l pl-PL` | osobna JVM, gdy usługa nie działa; wolniej |
| `hunspell -d pl_PL` | sama pisownia ze słownikiem polskim |
| `aspell` | sama pisownia |
| `typos` | literówki w kodzie, a nie w polskiej prozie |
| `vale` | przewodnik stylu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-sprawdz` · danaco-id-0383 · plik `references/languagetool-i-kody-wyjscia.md`
