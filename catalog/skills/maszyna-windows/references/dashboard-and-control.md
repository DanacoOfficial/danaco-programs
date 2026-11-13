---
skill: maszyna-windows
danaco-id: danaco-id-1038
program: maszyna-windows
plik: references/dashboard-and-control.md
temat: "Okno na pulpicie, zrzuty ekranu, mysz i klawiatura, polskie znaki i kodowanie wyjścia"
---

# Pulpit, zrzuty i sterowanie

Kiedy czytać ten plik: testujesz program z oknem, robisz zrzut ekranu aplikacji albo wpisujesz tekst do pól w oknach.

## Dwa światy: ssh i pulpit

Polecenie z `maszyna-windows ssh` działa w sesji 0, bez pulpitu. Procesy bez okna (budowa, testy, konsola) działają tak poprawnie. Program z oknem uruchamiasz z `--pulpit`, co tworzy zadanie harmonogramu w sesji konsoli:

```bash
maszyna-windows ssh --pulpit '& .\out\Okno.exe'
sleep 5
maszyna-windows ekran przed.png
```

Polecenie wraca od razu, a standardowe wyjście programu trafia do `C:\praca\.srodowisko\okno-*.log` (pobierz go `pobierz`). `Get-Process` z `ssh` pokazuje `MainWindowHandle 0` także dla widocznego okna: o tym, czy okno jest, decyduje zrzut.

## Zrzuty i sterowanie

- `maszyna-windows ekran plik.png` daje 1280×800. Współrzędne do kliknięć bierz ze zrzutu, nie z pamięci o układzie okna.
- `maszyna-windows vnc move X Y click 1 pause 1` przesuwa i klika; łańcuch poleceń `vnc` wykonuje się po kolei w jednym wywołaniu.
- Skróty: `vnc key ctrl-a`, `vnc key enter`. Okno musi mieć fokus: najpierw kliknij w nie.
- Przed oceną wyniku zrób zrzut po akcji i porównaj z zrzutem przed; opóźnienie rysowania WPF i WinUI wymaga `pause 1` albo `sleep`.

## Polskie znaki

`vnc type` gubi znaki spoza ASCII i `@`. Do pól tekstowych używaj `vnc paste 'Zażółć gęślą jaźń'`, które wkleja przez schowek.

## Kodowanie wyjścia i plików

Usługa ustawia `[Console]::OutputEncoding` na UTF-8, więc polskie znaki w wyjściu polecenia są poprawne. `Out-File -Encoding utf8` w PowerShell 5.1 dodaje BOM, który psuje pliki JSON i skrypty powłoki; pisz `[IO.File]::WriteAllText(ścieżka, tekst)`.

## Kolejka i zasoby

Sesja pulpitu zużywa tyle samo gniazda co zwykła. Zamykaj aplikacje po teście (`Stop-Process -Name Okno`), by następny krok zaczynał od czystego pulpitu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-windows` · danaco-id-1038 · plik `references/dashboard-and-control.md`
