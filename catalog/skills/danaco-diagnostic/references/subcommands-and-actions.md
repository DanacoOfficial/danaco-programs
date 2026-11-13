---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/subcommands-and-actions.md
temat: "Co danaco-diagnostic robi poza odczytem: podpolecenia zmieniające stan, pola akcji w JSON i uprawnienia, z powodem niewykonywania w diagnozie"
---

# Podpolecenia i akcje

## Kiedy czytać ten plik

Gdy `danaco-diagnostic stan` nie działa na koncie, gdy w JSON widzisz `akcje`, `zakoncz-proces`,
`uruchom-usluge`, albo gdy ktoś każe „naprawić to, co pokazuje diagnostyka”.

## Podpolecenia (odczyt z `danaco-diagnostic --help`, wersja 992e18e)

| Podpolecenie | Co robi | W diagnozie |
|---|---|---|
| `stan [--zbiorczy]` | jednorazowo zbiera stan bieżącego serwera (z `--zbiorczy` także drugiego) | odczyt, ale wymaga uprawnień roota (niżej) |
| `sprawdz` | samokontrola instalacji: ustawienia, katalogi, klucz serwerów, nasłuch, odświeżenie `index.html` | odczyt, ta sama zależność od roota |
| `zadania-szczegoly '{"zadanie":"nazwa.timer"}'` | historia przebiegów i dziennik jednego zadania | odczyt, ale czyta ustawienia usługi (te same uprawnienia) |
| `zarzadzanie-odczyt -` | odczyt obszaru zarządzania; zlecenie JSON (pola `odczyt`, `parametry`) na stdin | odczyt; jako `danaco-official` ten sam błąd ustawień |
| `odwiedziny {witryny,przeglad,wizyty,wizyta,teraz} -` | zestawienie z bazy odwiedzin serwera | odczyt statystyk, nie diagnoza |
| `usluga`, `strona` | uruchamia usługę zbierania i API; generuje `index.html` | zmienia stan: nie uruchamiaj |
| `wykonaj-podpisane` | wykonuje polecenie podpisane przez serwer naprawczy | zmienia stan serwera: nie uruchamiaj |
| `pliki`, `poczta` | operacje eksploratora plików i zarządzania pocztą | zmieniają stan: nie uruchamiaj |
| `aktualizuj` | zadanie aktualizacji pakietów (sprawdzenie albo instalacja) | zmienia stan: nie uruchamiaj |
| `asystent` | proces asystenta AI; uruchamia go usługa przez systemd-run | uruchamia proces, bez polecenia właściciela nie |

## Uprawnienia: `stan` jako `danaco-official` zawodzi

Konto `danaco-official`: `danaco-diagnostic stan` kończy się komunikatem „Ustawienia: nie można odczytać
pliku /etc/danaco/secrets/danaco-diagnostic/settings.json (Permission denied)” i, uwaga,
przy `stan > plik.json` zostawia **pusty plik** (komunikat idzie na stderr). Katalog sekretów usługi ma prawa 0711
(właściciel root): konto `danaco-official` wejdzie do niego, ale pliku ustawień nie odczyta. Przez `sudo danaco-diagnostic stan` ten sam odczyt
działa: 24,7 s, 520 KB, 27 kluczy, `serwer: danaco-nexus`.

Dlatego domyślna droga to API (`curl http://127.0.0.1:9180/api/stan`), dostępne dla każdego konta i gotowe
(odpowiedź z pamięci usługi w 0,03 s, 888 KB). `stan` zbiera od zera i sięga po ustawienia; używaj go tylko wtedy, gdy potrzebujesz
odczytu świeższego niż 20-60 s, i tylko przez `sudo` (konto `danaco-official` ma `sudo` bez hasła).
Sprawdzenie, że wynik nie jest pusty: `test -s plik.json`.

## Przepisy bez uruchomienia w paczce

Poniższe przepisy mają w `SKILL.md` znacznik bez uruchomienia z powodem, bo `danaco-skill-test` zabrania `sudo`:
`sudo danaco-diagnostic stan` oraz `sudo danaco-diagnostic sprawdz`.

## Pola `akcje` w JSON

Procesy, usługi, zadania, sesje i maszyny mają pola `akcje`, `akcje_mozliwe`, `blokada`, `ryzyko`, `skutek`.
Na przykład proces `sd-cpp` w usłudze `danaco-vm-broker.service` ma `krytyczny: true`, `blokada_rodzaj:
usluga-chroniona`, `akcje: []`; sesja bezczynna 6 godzin ma `akcje: ["zakoncz-proces","zakoncz-sesje-claude"]`.
Czytaj je jako informację interfejsu zarządzania, co mogłoby zostać zrobione, nie jako rekomendację.
Diagnoza kończy się zaleceniem z nazwą PID, grupą i skutkiem; wykonanie (zatrzymanie procesu, restart usługi,
usunięcie plików) należy do właściciela albo do osobnego zadania. Zatrzymanie procesu, jeśli właściciel
je poleci, tylko po PID zapisanym przy starcie albo z `ps`, nigdy po nazwie (`pkill`, `killall`).

## `akcje_mozliwe: false`

Na poziomie głównym `akcje_mozliwe` mówi, czy API przyjmie polecenia naprawcze; 13.11.2026 `false` z powodem
„Ten serwer nie przyjmuje hasła — naprawy wykonuje się z serwera danaco-nexus”. To nie jest błąd odczytu: odczyt działa bez zmian.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/subcommands-and-actions.md`
