---
skill: msodde
danaco-id: danaco-id-0075
program: msodde
plik: references/lacza-dde-i-formaty.md
temat: "Łącza DDE i DDEAUTO w dokumentach: obsługiwane formaty, opcje -j -d -f -a -p, odczyt wyniku tekstowego i JSON"
---

# Łącza DDE i formaty obsługiwane przez msodde

## Kiedy czytać ten plik

Czytaj go, gdy trzeba dobrać opcję `msodde` do formatu pliku, odczytać wynik tekstowy lub JSON, rozstrzygnąć,
czym DDE różni się od makra, albo wyjaśnić zamawiającemu, co oznacza wynik programu. Przepisy i scenariusze
zleceń są w `SKILL.md`, a postępowanie z dużą liczbą podejrzanych dokumentów w
`references/postepowanie-z-dokumentami.md`.

## Czym jest DDE w dokumencie

DDE (Dynamic Data Exchange) to dawny mechanizm wymiany danych między programami. W dokumencie Office
pole DDE lub DDEAUTO może wskazać polecenie, które aplikacja wykona po otwarciu pliku i zatwierdzeniu
ostrzeżeń. Dla obrońcy ważne są trzy fakty:

1. Łącze DDE nie jest makrem VBA. Narzędzia do makr (`mraptor`, `olevba`) go nie wykrywają, dlatego
   dokument bez makr może mimo to uruchamiać polecenia.
2. Pole DDEAUTO uruchamia się automatycznie przy otwarciu (po zatwierdzeniu komunikatów), a pole DDE
   wymaga dodatkowej akcji.
3. Atak nie wymaga włączenia makr, więc ostrzeżenie o makrach go nie obejmuje.

`msodde` wyszukuje takie pola i wypisuje je, nie wykonując ich.

## Obsługiwane formaty

| Format | Uwagi |
|---|---|
| Word (`.doc`, `.docx`, `.docm`) | pola DDE i DDEAUTO w treści dokumentu |
| Excel (`.xls`, `.xlsx`, `.xlsm`) | łącza w komórkach i arkuszach |
| Excel binarny (`.xlsb`) | obsługiwany |
| CSV | formuły w komórkach, które otwarcie w arkuszu może potraktować jako polecenia |
| RTF | pola w pliku RTF |
| OpenXML | pozostałe pakiety OOXML |

Typ pliku program rozpoznaje po zawartości. Mimo to ustal format przed analizą (`oleid`), bo rozszerzenie
bywa fałszywe.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-j` | wynik w formacie JSON, wygodniejszy do raportu i przetwarzania niż tekst |
| `-d` | tylko pola DDE i DDEAUTO |
| `-f` | wszystkie pola poza nieszkodliwymi |
| `-a` | wszystkie pola, także nieszkodliwe |
| `-p HASŁO` | hasło do zaszyfrowanego pliku |

Domyślny poziom raportowania pokazuje pola istotne dla bezpieczeństwa. Szerszy zakres (`-f`, `-a`) wybierz,
gdy tekst `DDE Links:` jest pusty, a dokument nadal budzi podejrzenia. Dokładny opis wszystkich opcji
sprawdź w pomocy programu (`msodde --help`).

## Odczyt wyniku tekstowego

Wynik tekstowy ma nagłówek `DDE Links:`. Pod nagłówkiem program wypisuje kolejne znalezione łącza.

- Brak wierszy pod nagłówkiem oznacza brak łączy DDE. To nie jest błąd.
- Każdy wiersz pod nagłówkiem to znalezione łącze. Zapisz je w raporcie i potraktuj plik jako
  podejrzany.

Skrypt `scripts/przesiew-dde.sh` automatyzuje ten odczyt: wypisuje `LACZA-DDE` albo `BRAK-LACZ-DDE` na plik
i kończy się kodem 20, gdy którykolwiek plik ma łącza.

## Odczyt wyniku JSON

Opcja `-j` zwraca strukturę, którą łatwo przetworzyć programowo (`jq`). Kształt JSON może się zmieniać
między wersjami, dlatego przed napisaniem filtru obejrzyj wynik na własnym pliku poleceniem
`jq 'keys'`. Zapisz plik JSON obok dokumentu jako dowód analizy.

## Pliki zaszyfrowane

Dokument zaszyfrowany hasłem wymaga opcji `-p HASŁO`. Hasło przekaż ze zmiennej środowiskowej i nie
zapisuj go w skrypcie ani w raporcie. Bez hasła program nie odczyta zawartości i nie może wykluczyć DDE.
W takim przypadku wynik „brak łączy” nie ma wartości dowodowej.

## Pułapki

1. **Pusty wynik nie jest błędem.** Brak wierszy pod `DDE Links:` znaczy brak łączy.
2. **Brak makr nie oznacza bezpieczeństwa.** `mraptor` z kodem 0 nie wyklucza DDE.
3. **Szyfrowanie.** Bez `-p` zaszyfrowany plik nie jest sprawdzony.
4. **CSV.** Plik CSV nie ma makr, a mimo to formuły w komórkach mogą być groźne po otwarciu w arkuszu.
5. **Różnice formatów.** `msodde` nie zastępuje `oleobj` (osadzone obiekty) ani `rtfobj` (obiekty RTF).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `msodde` · danaco-id-0075 · plik `references/lacza-dde-i-formaty.md`
