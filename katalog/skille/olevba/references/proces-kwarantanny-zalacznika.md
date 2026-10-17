---
skill: olevba
danaco-id: danaco-id-0079
program: olevba
plik: references/proces-kwarantanny-zalacznika.md
temat: "Proces kontroli załącznika Office od typu pliku do decyzji, z narzędziami oletools"
---

# Proces kontroli załącznika Office

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dostajesz podejrzany dokument od klienta lub z poczty i masz przejść od
pierwszego wglądu do decyzji: dopuścić, poddać kwarantannie albo odrzucić. Opisuje kolejność
narzędzi pakietu oletools (`oleid`, `olevba`, `mraptor`, `msodde`, `oleobj`, `rtfobj`) i miejsce
`olevba` w tym procesie.

## Zasady wspólne dla oletools

Sześć poleceń pochodzi z pakietu oletools 0.60 i korzysta z jednego środowiska:
`/danaco-nexus/danaco-programs/bezpieczenstwo/oletools/srodowisko`. Nakładki leżą w `/danaco-nexus/danaco-programs/bin/`.
Każde polecenie przyjmuje jeden lub kilka plików i tylko je czyta: nic nie uruchamia.
Podejrzane dokumenty analizuj wyłącznie w katalogu tymczasowym, nie w katalogu domowym.

| Polecenie | Do czego | Najczęstsze opcje |
|---|---|---|
| `oleid` | tabela wskaźników ryzyka pliku Office lub RTF | `oleid PLIK...` |
| `olevba` | wyciąganie i dekodowanie makr VBA | `-j`, `-a`, `-c`, `--decode`, `-r` |
| `mraptor` | ocena, czy makra VBA są złośliwe (flagi A, W, X) | `-r`, `-z HASŁO`, `-m` |
| `msodde` | łącza DDE i DDEAUTO bez makr | `-j`, `-d`, `-f`, `-a`, `-p HASŁO` |
| `oleobj` | osadzone obiekty OLE (Package) w OLE2 i OOXML | `-d KATALOG`, `-r`, `-z HASŁO`, `-l` |
| `rtfobj` | obiekty OLE i pakiety w plikach RTF, także zaciemnione | `-s NUMER`, `-d KATALOG`, `-r` |

Kody wyjścia `mraptor`: 0 brak makr, 1 plik nie jest dokumentem Office, 2 makro nieszkodliwe,
10 błąd, 20 podejrzane.

## Proces: od załącznika do decyzji

1. **Typ pliku.** `file zalacznik`. Potwierdź rzeczywisty format i rozmiar. Plik zero bajtów albo
   tekstowy z rozszerzeniem dokumentu to nie dokument Office; analiza dałaby fałszywe wskazania.
2. **Szybka ocena.** `oleid zalacznik`. Tabela wskaźników pokazuje format, szyfrowanie, makra VBA i
   XLM, relacje zewnętrzne, ObjectPool i Flash wraz z oceną ryzyka. Jeśli `File format` to
   `Unknown`, nie ufaj polu `VBA Macros`.
3. **Makra.** Gdy `oleid` pokazuje `VBA Macros: Yes`, uruchom `olevba -j zalacznik > zalacznik.json`
   (pełna analiza i dowód decyzji). `--decode` dodawaj, gdy kod wygląda na zaciemniony.
4. **Kontrola.** `python3 "$SKILL_DIR/scripts/kontrola-json.py" zalacznik.json`: kod 1 oznacza
   znalezienie `AutoExec`, `Suspicious` lub `IOC`.
5. **Ocena złośliwości.** `mraptor zalacznik`: flagi A (automatyczne uruchomienie), W (zapis),
   X (wykonanie) i kod wyjścia 20 dla makr podejrzanych.
6. **Makra to nie wszystko.** `msodde zalacznik`: łącza DDE uruchamiają polecenia bez makr.
   `oleobj -d katalog zalacznik`: osadzone pliki wykonywalne i skrypty, a dla RTF `rtfobj`.
7. **Decyzja.**

| Sytuacja | Decyzja |
|---|---|
| brak makr, DDE i osadzonych obiektów, typ pliku zgodny | dopuścić |
| makra bez `AutoExec` i `Suspicious`, kod nieszkodliwy po przeglądzie | dopuścić warunkowo, powiadomić odbiorcę |
| `AutoExec` razem z `Suspicious`, `mraptor` kod 20, IOC, osadzony plik wykonywalny | kwarantanna, nie otwierać w Office |
| plik nie jest dokumentem Office | odrzucić lub odesłać nadawcy z prośbą o ponowne wysłanie |

## Narzędzia: kolejność wyboru według formatu

| Format | Narzędzia |
|---|---|
| `.doc`, `.xls`, `.ppt` (OLE2) | `oleid`, `olevba`, `mraptor`, `msodde`, `oleobj` |
| `.docm`, `.xlsm`, `.pptm` (OOXML) | jak wyżej |
| `.rtf` | `rtfobj`, `msodde`; `oleobj` nie obsługuje RTF; `mraptor` kończy się wyjątkiem `AttributeError` z `global_result` (usterka pakietu 0.60) |
| plik z hasłem | `-p` albo `-z` przy `olevba`, `mraptor`, `oleobj`, `msodde` |

Próby na pliku RTF bez obiektów: `rtfobj` wypisuje pustą tabelę obiektów, `msodde` pustą listę
„DDE Links:”, `oleobj` ostrzeżenie „neither zip nor OLE”, co dla RTF jest normalne (do RTF służy
`rtfobj`). Wynik `msodde` bez linii pod „DDE Links:” znaczy brak łączy, nie błąd.

Zwykły plik tekstowy daje w `mraptor` „Macro OK” (kod 2), więc ten wynik nie dowodzi, że plik jest
dokumentem Office; typ najpierw rozpoznaj przez `file` albo `oleid`.

## Obchodzenie się z wyciągniętymi obiektami

Pliki wyciągnięte przez `oleobj` albo `rtfobj` mogą być złośliwe. Zapisuj je w izolowanym
katalogu tymczasowym, nie uruchamiaj ich i nie otwieraj w aplikacjach graficznych. Adresy z wyniku
`olevba` (IOC) zapisz w raporcie i nie odwiedzaj.

## Archiwizacja decyzji

Dla każdego załącznika zachowaj: wynik `olevba -j` (plik JSON), wynik `oleid` i krótką notatkę
z decyzją i jej powodem. JSON jest stabilnym kontraktem, więc można go przeanalizować ponownie po
aktualizacji programu bez ponownego otwierania dokumentu.

## Łączenie z innymi kontrolami bezpieczeństwa

- Dokumenty biurowe: oletools (ta rodzina poleceń).
- Konfiguracja poczty domeny: `checkdmarc`.
- Kod źródłowy projektu klienta: `gitleaks`, `trivy`, `osv-scanner`.

Razem pokrywają trzy różne powierzchnie ataku, które warto sprawdzić przy jednym, całościowym
audycie bezpieczeństwa klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `olevba` · danaco-id-0079 · plik `references/proces-kwarantanny-zalacznika.md`
