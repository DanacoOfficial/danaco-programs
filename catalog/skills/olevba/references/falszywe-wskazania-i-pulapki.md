---
skill: olevba
danaco-id: danaco-id-0079
program: olevba
plik: references/falszywe-wskazania-i-pulapki.md
temat: "Fałszywe wskazania olevba na plikach niebędących dokumentami Office i katalog pułapek"
---

# Fałszywe wskazania i pułapki olevba

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `olevba` zgłasza makro w pliku, który wygląda na pusty lub tekstowy, gdy
badany plik pochodzi z pobrania, które mogło się nie udać, gdy skrypt działa na wielu plikach i
trzeba odróżnić prawdziwe wykrycie od artefaktu albo gdy wynik jest niejednoznaczny.

## Zasada: najpierw typ pliku

Przed zaufaniem jakiemukolwiek wynikowi `olevba` sprawdź, czym plik naprawdę jest:

```bash
file zalacznik.xls
```

Dla pustego pliku `file` wypisuje `empty`. Dla pliku z treścią tekstową wypisze typ tekstowy. Dopiero
typ zgodny z rozszerzeniem (dokument Office OLE2 albo OOXML) uzasadnia analizę. Plik, który nie jest
prawdziwym dokumentem Office, może dać niereprezentatywny, mylący wynik zamiast czytelnego błędu.

## Fałszywe wskazanie makra na pustym pliku

Próba: plik zero bajtów o nazwie `naprawde-pusty.xls`.

```bash
truncate -s 0 naprawde-pusty.xls
olevba naprawde-pusty.xls
```

Potwierdzony wynik: `olevba` rozpoznaje `Type: Text`, a mimo to wypisuje sekcję `VBA MACRO
naprawde-pusty.xls` z treścią `(empty macro)`. Kończy poprawnie komunikatem `No suspicious keyword
or IOC found`, ale sugeruje obecność makra tam, gdzie nie ma żadnej zawartości VBA.

Wniosek dla agenta: dla pliku o rozpoznanym typie `Text` albo `Unknown` traktuj sekcję `VBA MACRO`
z pustą lub nic nieznaczącą treścią jako artefakt trybu awaryjnego skanowania tekstu, nie jako
realne wykrycie makra. Decyzję o ryzyku opieraj na polu `Type` razem z treścią kodu (czy faktycznie
zawiera instrukcje), nie na samej obecności sekcji `VBA MACRO`.

## Strona błędu zapisana jako dokument

W trakcie budowy dokumentacji oletools pobranie nieistniejącej ścieżki z GitHub zwróciło stronę
błędu 404 zapisaną jako plik `.xls`. Zarówno `oleid`, jak i `olevba` błędnie zgłosiły na niej
`VBA Macros: Yes`: treść tekstowa „404: Not Found” została potraktowana jako potencjalny surowy kod
VBA w trybie awaryjnym. Ten sam błąd wystąpił dla 14-bajtowego pliku tekstowego z komunikatem
błędu HTTP: dwa testy niezależnie potwierdziły usterkę.

Zasada: pobieraj pliki z sprawdzeniem kodu odpowiedzi (`curl -f`), a po pobraniu uruchom
`file` i sprawdź rozmiar. Pobranie, które się nie powiodło, bywa zapisane jako tekst z
rozszerzeniem dokumentu.

## Wartość pola VBA Macros dla plików o formacie Unknown

Pole `VBA Macros` w `oleid` jest niewiarygodne dla każdego pliku o formacie `Unknown`
(ani OLE, ani OOXML): program zgłasza `Yes` odruchowo, gdy nie potrafi rozpoznać kontenera.
Dlatego zawsze zacznij od pól `File format` i `Container format`; jeśli brzmią `Unknown`, nie ufaj
wskazaniu `VBA Macros` dla tego pliku.

## Katalog pułapek

| Pułapka | Objaw | Co zrobić |
|---|---|---|
| plik nie jest dokumentem Office | sekcja `VBA MACRO` z `(empty macro)`, `Type: Text` | `file plik`, sprawdź rozmiar, nie traktuj jako wykrycia |
| pobranie zwróciło stronę błędu | `VBA Macros: Yes` na treści „404: Not Found” | pobieraj z `curl -f`, sprawdź typ |
| plik nie istnieje | `FileNotFoundError` albo `ERROR Given path ... does not exist` | czytelny błąd, nie „czysty” |
| makro silnie zaciemnione | brak wskazań mimo podejrzanego pliku | wynik „nierozstrzygnięte”, dalsza analiza w izolacji |
| plik RTF | `olevba` nie jest właściwym narzędziem | `rtfobj` |
| wynik wygląda na czysty, a plik pochodzi z niepewnego źródła | brak wskazań | analiza statyczna to pierwszy sygnał, nie werdykt |
| kontrola zbudowana na tekście konsolowym | zmiana formatu między wersjami psuje kontrolę | kontrola na JSON (`-j`) |
| kod wyjścia > 0 w skrypcie z `set -e` | skrypt przerywa się przy wykryciu makr | `olevba plik > wynik.txt || true` |
| adresy w wyniku (IOC) | pokusa weryfikacji w przeglądarce | nie odwiedzaj, zapisz do raportu |

## Analiza statyczna a uruchomieniowa

`olevba` analizuje statycznie kod makra i niczego nie wykonuje. Nie zastępuje piaskownicy
uruchomieniowej. Dla plików wysokiego ryzyka od nieznanego nadawcy traktuj wynik jako pierwszy
sygnał. Plik z jakimikolwiek makrami `AutoExec` razem z `Suspicious` nie powinien być otwierany w
prawdziwym Office bez dalszej kwarantanny i izolacji.

## Wydajność

Narzędzie jest szybkie na pojedynczych plikach: ułamki sekundy. Przy wsadowej kontroli wielu plików
rozważ równoległość (`parallel`), ale zapisuj wynik każdego pliku osobno (na przykład `-j` do pliku
o nazwie wynikającej z nazwy dokumentu), żeby dało się odtworzyć decyzję dla każdego z nich.

## Lista kontrolna przed raportem

1. Czy `file` potwierdza typ dokumentu Office?
2. Czy nie ma wskazań, które wynikają z trybu awaryjnego (`Type: Text`, `(empty macro)`)?
3. Czy użyto `--decode`, gdy makro wygląda na zaciemnione?
4. Czy wynik JSON jest zapisany jako dowód decyzji?
5. Czy adresy z wyniku zapisano, a nie odwiedzono?
6. Czy plik z `AutoExec` razem z `Suspicious` trafił do kwarantanny?

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `olevba` · danaco-id-0079 · plik `references/falszywe-wskazania-i-pulapki.md`
