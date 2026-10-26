---
skill: olevba
danaco-id: danaco-id-0079
program: olevba
plik: references/opcje-i-wynik.md
temat: "Opcje olevba, budowa wyniku tekstowego i JSON, kody wyjścia"
---

# Opcje olevba, budowa wyniku i kody wyjścia

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dobierasz opcje `olevba` do zadania (krótki raport, sam kod, JSON dla
kontroli, archiwum z hasłem, zaszyfrowany dokument), gdy musisz odczytać wynik tekstowy albo JSON
albo gdy piszesz skrypt zależny od kodu wyjścia.

## Pełna tabela opcji

| Opcja | Znaczenie | Kiedy użyć |
|---|---|---|
| `olevba PLIK...` | analiza jednego lub wielu plików na raz | zawsze jako punkt wyjścia |
| `-r` | szukaj plików rekurencyjnie w podkatalogach | cały katalog załączników |
| `-a`, `--analysis` | pokaż tylko wynik analizy (tabela słów kluczowych), bez pełnego kodu makra | szybka klasyfikacja ryzyka, kontrola |
| `-c`, `--code` | pokaż tylko kod źródłowy makra, bez analizy | przegląd kodu przez człowieka |
| `-j` | wynik jako JSON | przetwarzanie programowe, kontrole w CI, archiwum decyzji |
| `--decode` | dekoduj automatycznie wykryte techniki zaciemniania (Hex, Base64, StrReverse, Dridex, VBA) | zawsze bezpieczne do dodania |
| `--deobf` | deobfuskacja zaciemnionych ciągów | makro z zaciemnieniem |
| `--attr` | pokaż linie atrybutów VBA na początku kodu (metadane modułu) | analiza struktury modułów |
| `-z HASŁO`, `--zip HASŁO` | plik jest archiwum ZIP chronionym hasłem | OOXML to w istocie ZIP; załączniki w archiwach z hasłem |
| `-p HASŁO`, `--password HASŁO` | hasło do odszyfrowania zaszyfrowanego dokumentu Office; może być podane wielokrotnie, program próbuje każde | dokument z polem `Encrypted: True` w `oleid` |

Opcje `-a` i `-c` wykluczają się wzajemnie w sensie treści: pierwsza zostawia analizę, druga kod.
Bez żadnej z nich wynik zawiera jedno i drugie.

## Budowa wyniku tekstowego

Wynik dla jednego pliku składa się z trzech części:

1. Nagłówek: wiersz z wersją (`olevba 0.60.2 on Python 3.13.15`), nazwa pliku i jego typ (`Type:
   OLE`, `OpenXML`, `Text` i inne).
2. Kod makra: sekcja `VBA MACRO nazwa-modułu` z pełnym kodem źródłowym.
3. Tabela analizy z kolumnami `Type`, `Keyword`, `Description`.

Przykład analizy z oficjalnej próbki `sample_with_vba.ppt`:

```text
Sub Action_Click()
  MsgBox "The action button clicked!"
End Sub

Type      Keyword        Description
AutoExec  Action_Click   Runs when the file is opened and ActiveX objects trigger events
```

Kolumna `Type` przyjmuje trzy wartości:

| Typ | Znaczenie |
|---|---|
| `AutoExec` | kod uruchamia się automatycznie przy otwarciu albo zdarzeniu |
| `Suspicious` | podejrzana funkcja, na przykład `Shell` albo `CreateObject` |
| `IOC` | wskaźnik kompromitacji, na przykład adres URL lub IP w kodzie |

Szczegóły interpretacji: `references/zaciemnienie-i-slowa-kluczowe.md`.

## Budowa wyniku JSON

Opcja `-j` zwraca poprawną strukturę JSON z sekcjami:

- `MetaInformation`: informacje o programie i jego wersji;
- `msg`: ostrzeżenia i komunikaty analizy;
- właściwy obiekt wyniku, zawierający:
  - `analysis`: lista wykrytych wzorców, każdy z polami `type`, `keyword`, `description`;
  - `macros`: lista makr, każde z polami `vba_filename`, `ole_stream`, `code`.

Pola `type` w `analysis` (`AutoExec`, `Suspicious`, `IOC`) są stabilnym kontraktem między wersjami
programu. Format konsolowy nie jest takim kontraktem, więc kontroli automatycznych nie buduj na
wyniku tekstowym.

### Kontrola na wyniku JSON

Skrypt `$SKILL_DIR/scripts/kontrola-json.py` czyta JSON z standardowego wejścia albo z pliku podanego
jako argument, wypisuje wskazania (typ, słowo kluczowe, opis rozdzielone tabulatorem) i kończy się
kodem:

| Kod | Znaczenie |
|---|---|
| 0 | w analizie nie ma żadnego z typów `AutoExec`, `Suspicious`, `IOC` |
| 1 | znaleziono co najmniej jedno wskazanie |
| 2 | wejście nie jest poprawnym JSON albo błędne użycie skryptu |

```bash
olevba -j zalacznik.docm 2>/dev/null | python3 "$SKILL_DIR/scripts/kontrola-json.py"
echo "kod kontroli: $?"
```

Zapisz wynik `-j` do pliku, jeśli chcesz zachować dowód decyzji: ten sam plik można potem podać
skryptowi jako argument, bez ponownej analizy dokumentu.

## Kody wyjścia olevba

Program kończy się kodem większym od zera, gdy wykryje makra. W praktyce:

- W skryptach sprawdzaj kod i nie traktuj kodu niezerowego jako awarii programu: oznacza on, że w
  pliku są makra (albo, w przypadku plików niebędących dokumentami Office, że wystąpiło
  fałszywe wskazanie opisane w `references/falszywe-wskazania-i-pulapki.md`).
- Pod `set -e` ujmij wywołanie tak, by kod niezerowy nie przerywał skryptu:
  `olevba plik > wynik.txt || true`.
- Brak pliku daje czytelny błąd (`FileNotFoundError` albo `ERROR Given path ... does not exist`),
  łatwy do odróżnienia od wyniku „plik przeanalizowany, czysty”.

## Dobór opcji do zadania

| Zadanie | Polecenie |
|---|---|
| obejrzeć wszystko | `olevba plik.docm` |
| tylko klasyfikacja ryzyka | `olevba -a plik.docm` |
| tylko kod do przeglądu | `olevba -c plik.docm` |
| dowód do archiwum i kontrola | `olevba -j plik.docm > plik.json` |
| makro zaciemnione | `olevba --decode plik.docm` |
| cały katalog załączników | `olevba -r katalog/` |
| archiwum ZIP z hasłem | `olevba -z HASŁO archiwum.zip` |
| dokument zaszyfrowany | `olevba -p HASŁO plik.docm` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `olevba` · danaco-id-0079 · plik `references/opcje-i-wynik.md`
