---
skill: olevba
danaco-id: danaco-id-0079
program: olevba
plik: references/zaciemnienie-i-slowa-kluczowe.md
temat: "Klasyfikacja słów kluczowych AutoExec, Suspicious, IOC i dekodowanie zaciemnionych makr"
---

# Klasyfikacja słów kluczowych i dekodowanie zaciemnienia

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy w wyniku `olevba` pojawiła się tabela analizy i trzeba ocenić, co
znaczą jej wiersze, gdy makro wygląda na zaciemnione (długie ciągi znaków, Base64, odwrócone
napisy) albo gdy decydujesz, jak postąpić z plikiem, w którym `olevba` wykryło `AutoExec` razem z
`Suspicious`.

## Trzy klasy wskazań

`olevba` klasyfikuje znalezione słowa kluczowe według typu zagrożenia.

### AutoExec

Makro uruchamia się samo, bez dodatkowej akcji ofiary poza otwarciem pliku i zaakceptowaniem monitu
o włączenie makr. Typowe nazwy to `AutoOpen`, `Document_Open` oraz procedury zdarzeń, jak
`Action_Click` w przykładzie z oficjalnej próbki `sample_with_vba.ppt`:

```text
Type      Keyword        Description
AutoExec  Action_Click   Runs when the file is opened and ActiveX objects trigger events
```

Ta próbka jest niegroźna (kod to pojedynczy `MsgBox`), ale pokazuje mechanizm: makro `Action_Click`
uruchamia się przy interakcji z obiektem ActiveX osadzonym w prezentacji i nie wymaga jawnego
wywołania. `AutoExec` jest jedną z najważniejszych kategorii ryzyka przy ocenie złośliwych
dokumentów.

### Suspicious

Podejrzana funkcja, na przykład `Shell` albo `CreateObject`. Sama w sobie nie dowodzi złośliwości
(legalne makra też ich używają), ale w połączeniu z `AutoExec` tworzy wzorzec typowy dla
złośliwego dokumentu: kod uruchamia się samodzielnie i wykonuje polecenia systemowe.

### IOC

Wskaźnik kompromitacji: adres URL lub IP znaleziony w kodzie. Wynik może zawierać adresy
złośliwych serwerów. Nie odwiedzaj ich i nie sprawdzaj w przeglądarce; zapisz je do raportu.

## Jak łączyć klasy w decyzję

| Wynik analizy | Postępowanie |
|---|---|
| brak wskazań, makro puste lub nieobecne | zweryfikuj typ pliku (`file`, `oleid`): może to fałszywe wskazanie |
| tylko `AutoExec` bez `Suspicious` | przejrzyj kod (`olevba -c`); makro uruchamia się samo, ale może być niegroźne |
| `Suspicious` bez `AutoExec` | przejrzyj kod; funkcja wymaga wywołania przez użytkownika |
| `AutoExec` razem z `Suspicious` | kwarantanna: nie otwieraj pliku w prawdziwym Office bez dalszej izolacji |
| `IOC` w kodzie | zapisz adresy do raportu, nie odwiedzaj ich |

Wynik `olevba` to pierwszy sygnał, nie werdykt. Plik od nieznanego nadawcy z jakimikolwiek
makrami `AutoExec` i `Suspicious` nie powinien być otwierany w Office bez kwarantanny. Szybszą
ocenę złośliwości daje `mraptor`.

## Zaciemnienie i dekodowanie

Autorzy złośliwych dokumentów ukrywają ciągi znaków przed analizą. `olevba` dekoduje automatycznie
popularne techniki: Hex, Base64, StrReverse (odwrócenie napisu) i Dridex.

- `--decode` dekoduje wykryte techniki zaciemniania i dołącza pod kodem sekcję z odszyfrowaną
  treścią. Jeśli plik nie używa zaciemniania, wynik jest taki sam jak bez opcji: na próbce
  `sample_with_vba.ppt` `--decode` dał ten sam kod `Sub Action_Click() ... End Sub`. Opcja nie
  wprowadza szumu ani fałszywych alarmów, więc jest bezpieczna do dodawania zawsze.
- `--deobf` uruchamia deobfuskację zaciemnionych ciągów.

Granice automatycznej deobfuskacji: makra zaciemnione wielopoziomowo albo budowane dynamicznie w
trakcie działania mogą częściowo umknąć klasyfikacji. Wówczas traktuj brak wskazań jako
„nierozstrzygnięte”, nie „czyste”, i przekaż plik do dalszej analizy w izolacji.

## Tryby wyjścia a klasyfikacja

- `-a` pokazuje tylko tabelę `Type / Keyword / Description`, bez kodu. To dobry wybór do kontroli i
  szybkiej oceny.
- `-c` pokazuje tylko kod, bez tabeli. Dobry wybór, gdy człowiek i tak przeczyta cały kod.
- `-j` daje obie rzeczy w strukturze: `analysis` (wskazania) i `macros` (kod), więc nadaje się do
  archiwizacji decyzji i do skryptu `kontrola-json.py`.

## Co olevba mówi o kontenerze

Sekcja nagłówka podaje `Type` pliku. Wartości, które spotkasz, to `OLE` dla starego formatu
OLE2, `OpenXML` dla `.docm` `.xlsm` `.pptm` i `Text` dla pliku, który nie jest dokumentem Office
(tryb awaryjny skanowania tekstu). Typ `Text` przy rozszerzeniu `.xls` to sygnał, że plik jest
fałszywy albo uszkodzony; patrz `references/falszywe-wskazania-i-pulapki.md`.

## Hasła i archiwa

- Dokument zaszyfrowany: `olevba -p HASŁO plik.docm`. Opcję można powtórzyć dla kilku haseł, a
  program wypróbuje każde.
- Archiwum ZIP z hasłem: `olevba -z HASŁO archiwum.zip`. OOXML jest w istocie archiwum ZIP, ale
  to opcja `-z` dotyczy zewnętrznego archiwum z hasłem, w którym leży dokument.
- Pole `Encrypted` w tabeli `oleid` mówi, czy dokument jest zaszyfrowany, więc sprawdź je przed
  analizą.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `olevba` · danaco-id-0079 · plik `references/zaciemnienie-i-slowa-kluczowe.md`
