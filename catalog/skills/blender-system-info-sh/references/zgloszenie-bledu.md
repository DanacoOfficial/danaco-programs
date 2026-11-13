---
skill: blender-system-info-sh
danaco-id: danaco-id-0009
program: blender-system-info.sh
plik: references/zgloszenie-bledu.md
temat: "Przebieg zgłoszenia błędu Blendera 5.2.1: dane środowiska, opis, załączniki, kontrola przed wysłaniem"
---

# Zgłoszenie błędu Blendera

**Kiedy czytać ten plik.** Gdy po wykluczeniu znanych pułapek nadal podejrzewasz usterkę
Blendera i chcesz przygotować zgłoszenie do twórców. Opisuje, co zbiera
`blender-system-info.sh`, czego nie zbiera i jak uzupełnić raport, żeby dało się go odtworzyć.

## Co robi pomocnik krok po kroku

1. Pomocnik uruchamia Pythona Blendera
   (`/danaco-nexus/danaco-programs/3d/blender/program/5.2/python/bin/python3.13`).
2. Wczytuje moduł `url_prefill_startup.py` z katalogu
   `scripts/modules/_bpy_internal/system_info/` paczki Blendera.
3. Moduł zbiera wersję Blendera (z `blender --version`) i opis systemu.
4. Z tych danych powstaje adres formularza zgłoszenia błędu na blender.org z wypełnionymi polami.
5. Pomocnik próbuje otworzyć adres w przeglądarce.

Na serwerze danaco-nexus nie ma przeglądarki, więc krok 5 nie ma skutku, a samo polecenie
wypisuje tylko „Collecting system information...”. Adres z danymi dostajesz, podając jako
przeglądarkę `echo`: `BROWSER=echo blender-system-info.sh`. Pomocnik niczego nie wysyła: zgłoszenie składa człowiek w
formularzu, korzystając z adresu.

## Czego pomocnik nie zbiera

| Informacja | Skąd ją wziąć |
|---|---|
| lista dostępnych silników renderu | `scripts/dane-srodowiska.py` albo przepis „Nazwy silników renderu” w `SKILL.md` |
| silnik i urządzenie Cycles w scenie | `scripts/dane-srodowiska.py` |
| liczba wątków procesora | `scripts/dane-srodowiska.py` |
| polecenie, którym uruchomiono Blendera | Twój zapis wiersza poleceń z opcjami |
| kroki odtworzenia błędu | najmniejsza scena z `references/minimalne-odtworzenie.md` |
| wynik oczekiwany i rzeczywisty | Twój opis, z plikiem lub zrzutem obrazu |
| czas i obciążenie serwera przy długim renderze | pomiar z uruchomienia |

## Przebieg zgłoszenia

1. **Wyklucz znane pułapki.** Przejdź `references/znane-pulapki.md`. Cichy zły silnik po `-E`,
   błąd skryptu z kodem wyjścia 0, brak `Action.fcurves`, nieistniejący `BLENDER_EEVEE_NEXT` to
   zachowania wersji 5.2.1, nie usterki.
2. **Zbierz dane środowiska.** Uruchom `blender-system-info.sh` i `dane-srodowiska.py`;
   zapisz wyjście obu.
3. **Odtwórz błąd najmniejszą sceną** na ustawieniach fabrycznych (`--factory-startup`),
   bez plików klienta i bez dodatków.
4. **Zapisz dokładny wiersz poleceń**, którym błąd się ujawnia, razem z opcjami `-b`, `-E`, `-t`,
   `--python-exit-code`.
5. **Opisz różnicę** między wynikiem oczekiwanym a rzeczywistym: komunikat błędu w całości,
   ślad stosu Pythona, zrzut obrazu lub wynik pomiaru.
6. **Sprawdź powtarzalność:** uruchom ten sam wiersz co najmniej dwa razy; zapisz, czy błąd
   pojawia się za każdym razem.
7. **Złóż zgłoszenie** w formularzu pod adresem z wyjścia pomocnika i dołącz materiały.

## Szkielet opisu zgłoszenia

| Sekcja | Zawartość |
|---|---|
| tytuł | jedno zdanie: co się dzieje i w jakiej operacji |
| środowisko | wersja Blendera, system, wersja Pythona (z `dane-srodowiska.py`), silnik, urządzenie |
| kroki odtworzenia | numerowana lista, od uruchomienia `blender` do objawu |
| wynik oczekiwany | co powinno się stać |
| wynik rzeczywisty | co się stało; pełny komunikat, ślad stosu, kod wyjścia |
| materiały | skrypt odtwarzający albo mały plik `.blend` zbudowany od zera |
| uwagi | obserwacje: zależność od silnika, od liczby wątków, od rozdzielczości |

## Zasady materiałów

- Dołączaj skrypt Pythona, który buduje scenę od zera; działa on bez plików klienta.
- Jeśli potrzebny jest plik `.blend`, zbuduj go z elementów wbudowanych (kula, sześcian, małpa).
- Nie dołączaj plików klienta, tekstur klienta ani danych osobowych.
- Nie wklejaj tokenów, kluczy i haseł: wyjście poleceń przejrzyj przed wysłaniem.
- Ścieżki serwera w wyjściu (`/danaco-nexus/...`) nie są sekretem, ale nie wnoszą nic do zgłoszenia;
  zostaw je tylko tam, gdzie wskazują miejsce błędu.

## Gdy objaw zależy od silnika

Uruchom tę samą minimalną scenę trzema silnikami i porównaj wyniki:

```bash
blender -b --factory-startup --python-exit-code 1 -P "$SKILL_DIR/scripts/minimalny-render.py" -- BLENDER_WORKBENCH "$PWD/w.png"
blender -b --factory-startup --python-exit-code 1 -P "$SKILL_DIR/scripts/minimalny-render.py" -- BLENDER_EEVEE "$PWD/e.png"
blender -b --factory-startup --python-exit-code 1 -t 4 -P "$SKILL_DIR/scripts/minimalny-render.py" -- CYCLES "$PWD/c.png"
```

Uwagi do porównania:

- EEVEE działa przez llvmpipe (programowy OpenGL) i wypisuje `EGL Error 0x3009`; ten komunikat
  jest nieszkodliwy i nie jest podstawą zgłoszenia.
- Cycles bez wskazania urządzenia szuka GPU; ustaw CPU.
- Jeśli błąd występuje tylko w jednym silniku, zapisz to w uwagach zgłoszenia.

## Gdy objaw zależy od wątków lub rozdzielczości

1. Uruchom z `-t 1`, `-t 4` i `-t 8` i zapisz, przy których wartościach błąd się pojawia.
2. Zmniejsz rozdzielczość o połowę i sprawdź, czy błąd znika; zapisz wynik.
3. Zmniejsz liczbę próbek do 8; jeśli błąd znika, zależy od próbkowania lub odszumiania.
4. Zapisz wynik każdej próby w tabeli (opcje, wynik); tabelę dołącz do zgłoszenia.

## Kontrola przed wysłaniem

- [ ] Znane pułapki wykluczone.
- [ ] Wersja Blendera, system i Python z pomocnika wklejone.
- [ ] Błąd odtworzony na ustawieniach fabrycznych, co najmniej dwa razy.
- [ ] Skrypt odtwarzający buduje scenę od zera i jest krótki.
- [ ] Wynik oczekiwany i rzeczywisty opisane osobno.
- [ ] W materiałach brak plików klienta i sekretów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-system-info-sh` · danaco-id-0009 · plik `references/zgloszenie-bledu.md`
