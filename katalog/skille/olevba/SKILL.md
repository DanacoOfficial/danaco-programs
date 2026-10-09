---
name: olevba
description: "Wykrywa, wyciąga i dekoduje makra VBA w dokumentach Office (Word, Excel, PowerPoint; formaty OLE2 .doc .xls .ppt oraz OOXML .docm .xlsm .pptm) bez uruchamiania Office, z automatyczną klasyfikacją słów kluczowych: AutoExec, Suspicious, IOC, oraz dekodowaniem zaciemnienia (Hex, Base64, StrReverse, Dridex). Wynik tekstowy albo JSON do bramek automatycznych. Program olevba z pakietu oletools 0.60.2. OBOWIĄZKOWO użyj, gdy zlecenie brzmi: czy załącznik ma makra, przeanalizuj podejrzany dokument Word lub Excel, wyciągnij kod makra z pliku, zbadaj złośliwy docm lub xlsm, sprawdź załącznik od klienta przed otwarciem. Pierwszy szybki przegląd robi oleid; ocenę złośliwości mraptor; pliki RTF obsługuje rtfobj."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program olevba (oletools): BSD-2-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie olevba; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0079
  program: olevba
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.60.2"
---

# olevba: makra VBA w dokumentach Office

Polecenie `olevba` analizuje statycznie pliki Office pod kątem makr VBA: wyciąga ich kod źródłowy,
dekoduje popularne techniki zaciemniania i klasyfikuje znalezione słowa kluczowe według typu
zagrożenia. Jest częścią pakietu `oletools` (autor Philippe Lagadec). Nie wymaga Worda ani Excela,
a więc plik można zbadać bez otwierania go w prawdziwej aplikacji biurowej, co samo mogłoby
uruchomić makro. Obsługuje stary format OLE2 (`.doc`, `.xls`, `.ppt`) i nowy OOXML (`.docm`,
`.xlsm`, `.pptm`).

Ten plik jest rdzeniem paczki. Pełna tabela opcji, opis klasyfikacji, katalog fałszywych
wskazań i proces kwarantanny załączników leżą w plikach z sekcji „Pliki paczki”.

## 1. Kiedy olevba, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| pierwszy szybki przegląd pliku: czy są makra, szyfrowanie, odnośniki zewnętrzne | `oleid` |
| wyciągnięcie i analiza kodu makra VBA | `olevba` |
| szybka ocena, czy makra są złośliwe (flagi A, W, X, kody wyjścia) | `mraptor` |
| łącza DDE i DDEAUTO uruchamiające polecenia bez makr | `msodde` |
| osadzone obiekty OLE (Package: pliki wykonywalne, skrypty) | `oleobj` |
| obiekty OLE w plikach RTF | `rtfobj` |
| skan sekretów i podatności w kodzie źródłowym projektu | `gitleaks`, `opengrep`, `bandit` (to nie jest zadanie dla `olevba`) |
| konfiguracja poczty domeny (SPF, DMARC) | `checkdmarc` |

`olevba` czyta plik i niczego nie wykonuje. Mimo to wynik analizy jest pierwszym sygnałem, nie
ostatecznym werdyktem: analiza statyczna nie zastępuje piaskownicy uruchomieniowej, a makra
zaciemnione wielopoziomowo mogą częściowo umknąć klasyfikacji.

## 2. Uruchamianie na serwerze

`olevba` to skrypt powłoki `/danaco-nexus/danaco-programs/bin/olevba`, który wywołuje dedykowane środowisko Python
pakietu oletools w `/danaco-nexus/danaco-programs/bezpieczenstwo/oletools/srodowisko/`. Środowisko jest
niezależne od systemowego `python3`. Nie instaluj `oletools` przez `pip` w innym miejscu: wszystko
jest gotowe pod poleceniami `olevba`, `oleid`, `oleobj`, `mraptor`, `msodde` i `rtfobj`. Praca jest
bezokienna, tylko na CPU, bez modeli AI.

Wersja pojawia się w wyniku uruchomienia na pliku (na przykład „olevba 0.60.2 on Python 3.13.15”);
wynik `olevba --help` nie zawiera wiersza z wersją.

Podejrzane dokumenty analizuj wyłącznie w katalogu tymczasowym (`$TMPDIR`), nie w katalogu
domowym.

## 3. Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `olevba PLIK...` | analiza jednego lub wielu plików |
| `-r` | szukaj plików rekurencyjnie w podkatalogach |
| `-a`, `--analysis` | tylko wynik analizy (tabela słów kluczowych), bez pełnego kodu |
| `-c`, `--code` | tylko kod źródłowy makra, bez analizy |
| `-j` | wynik jako JSON, do przetwarzania programowego i bramek CI |
| `--decode` | automatyczne dekodowanie wykrytych technik zaciemniania (Hex, Base64, StrReverse, Dridex, VBA) |
| `--deobf` | deobfuskacja zaciemnionych ciągów |
| `--attr` | linie atrybutów VBA na początku kodu (metadane modułu) |
| `-z HASŁO`, `--zip HASŁO` | plik jest archiwum ZIP chronionym hasłem |
| `-p HASŁO`, `--password HASŁO` | hasło do zaszyfrowanego dokumentu Office (można podać wielokrotnie) |

Pełny opis opcji i budowy wyniku: `references/opcje-i-wynik.md`.

## 4. Kody wyjścia

`olevba` kończy się kodem większym od zera, gdy wykryje makra. W skryptach zawsze sprawdzaj kod
wyjścia, a w potokach z `set -e` ujmij wywołanie tak, by wykrycie makr nie przerywało całego skryptu
(`olevba plik > wynik.txt || true`).

## 5. Przepisy

Przepisy tworzą dane wejściowe same i opierają się na zachowaniu `olevba` na plikach, które nie są
dokumentami Office. Takie pliki są dobrym testem środowiska, a jednocześnie ilustrują opisane niżej
fałszywe wskazania.

**Pusty plik: potwierdzone zachowanie i czystość wyniku**

```bash przepis
truncate -s 0 pusty.xls
olevba pusty.xls > wynik.txt 2>&1 || true
/usr/bin/grep -o "No suspicious keyword or IOC found" wynik.txt
# oczekiwane: No suspicious keyword or IOC found
```

**Wynik JSON zapisany do pliku**

```bash przepis
truncate -s 0 pusty.xls
olevba -j pusty.xls > wynik.json 2>/dev/null || true
test -s wynik.json && echo json-zapisany
# oczekiwane: json-zapisany
```

**Bramka automatyczna na wyniku JSON**

```bash przepis
truncate -s 0 pusty.xls
olevba -j pusty.xls 2>/dev/null | python3 "$SKILL_DIR/scripts/bramka-json.py"
echo bramka=$?
# oczekiwane: bramka=0
```

**Tryb tylko analiza (krótszy raport)**

```bash przepis
truncate -s 0 pusty.xls
olevba -a pusty.xls > analiza.txt 2>&1 || true
test -s analiza.txt && echo analiza-zapisana
# oczekiwane: analiza-zapisana
```

**Tryb tylko kod, bez tabeli analizy**

```bash przepis
truncate -s 0 pusty.xls
olevba -c pusty.xls > kod.txt 2>&1 || true
test -s kod.txt && echo kod-zapisany
# oczekiwane: kod-zapisany
```

**Dekodowanie zaciemnienia zawsze bezpieczne do dodania**

```bash przepis
truncate -s 0 pusty.xls
olevba --decode pusty.xls > decode.txt 2>&1 || true
test -s decode.txt && echo decode-zapisany
# oczekiwane: decode-zapisany
```

**Rekurencyjne przeszukanie katalogu**

```bash przepis
mkdir -p zalaczniki/podkatalog
truncate -s 0 zalaczniki/podkatalog/pusty.xls
olevba -r zalaczniki > rekurencja.txt 2>&1 || true
test -s rekurencja.txt && echo rekurencja-zapisana
# oczekiwane: rekurencja-zapisana
```

**Pierwsza kontrola: typ pliku przed analizą**

```bash przepis
truncate -s 0 pusty.xls
file pusty.xls
# oczekiwane: empty
```

**Realny dokument z makrem z oficjalnego zestawu testowego oletools**

```bash przepis-bez-uruchomienia
# powód: wymaga pobrania pliku z sieci (repozytorium decalage2/oletools na GitHub)
curl -sSL -o sample_with_vba.ppt \
  "https://raw.githubusercontent.com/decalage2/oletools/master/tests/test-data/olevba/sample_with_vba.ppt"
olevba sample_with_vba.ppt
```

Wynik na tej próbce: kod `Sub Action_Click()` z komunikatem, a w tabeli analizy wiersz
`AutoExec  Action_Click  Runs when the file is opened and ActiveX objects trigger events`. Makro
uruchamia się przy interakcji z osadzonym obiektem ActiveX, bez jawnego wywołania przez użytkownika.

## 6. Najczęstsze pułapki

1. Pliki, które nie są dokumentami Office (pusty plik, strona błędu HTTP zapisana jako `.xls`),
   dają fałszywe wskazanie makra. `olevba` rozpoznaje `Type: Text`, a mimo to wypisuje sekcję
   `VBA MACRO` z treścią `(empty macro)`. Zawsze zacznij od `file plik` i potwierdź format oraz
   rozmiar.
2. Decyzję o ryzyku opieraj na polu `Type` razem z treścią kodu makra, nie na samej obecności
   sekcji `VBA MACRO`.
3. Zaciemnione makra dekoduj opcją `--decode` albo `--deobf`. Wynik może zawierać adresy
   złośliwych serwerów: nie odwiedzaj ich.
4. Do bramek automatycznych używaj JSON (`-j`), nie wyniku tekstowego. Pola `type` w `analysis`
   (`AutoExec`, `Suspicious`, `IOC`) są stabilnym kontraktem między wersjami, format konsolowy nie.
5. Makra `AutoExec` razem z `Suspicious` w pliku od nieznanego nadawcy oznaczają kwarantannę:
   nie otwieraj pliku w prawdziwym Office.
6. Plik RTF to zadanie dla `rtfobj`, nie dla `olevba`.

Szczegółowy katalog pułapek: `references/falszywe-wskazania-i-pulapki.md`.

## 7. Weryfikacja wyniku

- `olevba -j` daje strukturę z sekcjami `MetaInformation`, `msg` (ostrzeżenia) oraz obiektem z
  listą `analysis` (pola `type`, `keyword`, `description`) i listą `macros` (pola `vba_filename`,
  `ole_stream`, `code`).
- Skrypt `$SKILL_DIR/scripts/bramka-json.py` czyta ten JSON ze standardowego wejścia, wypisuje
  wskazania i kończy się kodem 1, gdy znajdzie którekolwiek z typów `AutoExec`, `Suspicious` lub
  `IOC`, a kodem 0, gdy nie ma żadnego.
- Błędy (`FileNotFoundError`, `ERROR Given path ... does not exist`) są czytelne i nie oznaczają
  „plik przeanalizowany, czysty”.

## 8. Łączenie z innymi programami

Kolejność przy załączniku od klienta: `file` (typ), `oleid` (szybka ocena), `olevba -j` (pełna
analiza i archiwum decyzji), a dalej `mraptor` (ocena złośliwości), `msodde` (DDE), `oleobj`
(osadzone obiekty), `rtfobj` (RTF). Całość procesu opisuje `references/proces-kwarantanny-zalacznika.md`.

## 9. Licencja programu

`oletools`, w tym `olevba` i `oleid`: BSD-2-Clause, w pełni wolne, użycie komercyjne bez
ograniczeń. Projekt rozwija Philippe Lagadec (decalage.info); baner z napisem „WORK IN PROGRESS”
oznacza ciągły rozwój nowych detekcji, nie niestabilność narzędzia.

## Pliki paczki

- [references/opcje-i-wynik.md](references/opcje-i-wynik.md): sięgnij po pełną tabelę opcji, budowę
  wyniku tekstowego i JSON oraz kody wyjścia.
- [references/zaciemnienie-i-slowa-kluczowe.md](references/zaciemnienie-i-slowa-kluczowe.md): sięgnij,
  gdy interpretujesz klasyfikację AutoExec, Suspicious i IOC albo dekodujesz zaciemnione makro.
- [references/falszywe-wskazania-i-pulapki.md](references/falszywe-wskazania-i-pulapki.md): sięgnij,
  gdy wynik wygląda podejrzanie na pliku, który nie jest dokumentem Office, albo przed zaufaniem
  wynikowi.
- [references/proces-kwarantanny-zalacznika.md](references/proces-kwarantanny-zalacznika.md): sięgnij,
  gdy badasz załącznik od klienta od początku do decyzji o dopuszczeniu.
- [scripts/bramka-json.py](scripts/bramka-json.py): bramka automatyczna na wyniku `olevba -j`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `olevba` · danaco-id-0079 · plik `SKILL.md`
