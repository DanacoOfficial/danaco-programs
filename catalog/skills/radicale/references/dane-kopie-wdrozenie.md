---
skill: radicale
danaco-id: danaco-id-0330
program: radicale
plik: references/dane-kopie-wdrozenie.md
temat: "Układ danych Radicale, kontrola spójności, kopie, limity, wdrożenie u klienta i kontrole przed oddaniem"
---

# Dane, kopie i wdrożenie Radicale

## Kiedy czytać ten plik

Czytaj go, gdy trzeba zrobić albo przywrócić kopię danych kalendarza, sprawdzić spójność magazynu po imporcie, ustalić
limity rozmiarów, przygotować instalację u klienta za `caddy` z HTTPS, albo przejść kontrole przed oddaniem usługi.
Wartości pochodzą z prób na serwerze z 1 października 2026 (Radicale 3.8.1).

## Spis treści

1. Układ danych
2. Kontrola spójności
3. Kopia i przywracanie
4. Limity i czasy
5. Wdrożenie u klienta
6. Kontrole przed oddaniem

## 1. Układ danych

Dane to zwykłe pliki w katalogu magazynu (`--storage-filesystem-folder`), bez bazy danych:

| Element | Znaczenie |
|---|---|
| `dane/collection-root/<kolekcja>/<pozycja>.ics` | pozycje kalendarza (a w książce adresowej `.vcf`) |
| `.Radicale.props` | metadane kolekcji |
| `.Radicale.cache/` | pamięć podręczna pochodna, odtwarzalna |
| `.Radicale.lock` | blokada |

Zwykłe pliki ułatwiają kopię i migrację.

## 2. Kontrola spójności

```bash
radicale --storage-filesystem-folder ./dane --verify-storage
```

Polecenie wypisuje na przykład `Verified collect 'zespol/projekt' (items: 201)` i kończy się kodem 0. Uruchamiaj je
po imporcie danych i po przywróceniu kopii. Kod niezerowy oznacza uszkodzoną kolekcję.

## 3. Kopia i przywracanie

- Kopia: archiwum katalogu `dane/` bez `.Radicale.cache`, wykonane przy zatrzymanym serwerze albo z blokadą.
- Przywracanie: rozpakowanie archiwum do katalogu magazynu, a potem `--verify-storage`.
- Kopię zapasową przechowuj poza katalogiem projektu klienta, a hasła kont (plik `users`) osobno, z prawami 0600.

## 4. Limity i czasy

| Parametr | Wartość domyślna |
|---|---|
| `max_content_length` | 100 MB |
| `max_resource_size` | 10 MB |
| `max_vevent_rrule_occurrence` | 10 000 |

Czasy: zwykłe żądanie 0,2–0,25 s bez pamięci logowań (bcrypt sprawdza hasło przy każdym żądaniu); z opcją
`--auth-cache-logins True` kilka milisekund plus praca magazynu. Błędne hasło daje 401 po około 1,4 s: to celowe
opóźnienie (`auth.delay`) przeciw zgadywaniu haseł.

## 5. Wdrożenie u klienta

Instancja trwała wykracza poza pojedyncze zadanie i wymaga decyzji właściciela. Zasady:

- jednostka systemd z własnym użytkownikiem i `--server-hosts 127.0.0.1:PORT`;
- przed nią `caddy` z HTTPS: CalDAV z hasłem bez TLS oznacza hasło jawnym tekstem w sieci;
- gdy Radicale ma działać pod podścieżką (`https://firma.pl/dav/`), proxy musi przekazać nagłówek
  `X-Script-Name: /dav` (zgodnie z dokumentacją Radicale; niesprawdzone na tym serwerze);
- hasła użytkownikom przekazuj przez `keepassxc-cli` albo inny bezpieczny kanał;
- w instrukcji dla zespołu podaj adres serwera, adres wspólnych kalendarzy (`https://…/zespol/projekt/`) i konfigurację
  DAVx⁵ albo Thunderbirda.

## 6. Kontrole przed oddaniem

1. Odpowiedź 401 bez hasła i z błędnym hasłem.
2. Macierz uprawnień: dla każdego konta i każdej kolekcji `GET` i `PUT` z kodami 200, 201 albo 403 zapisanymi w tabeli.
3. `REPORT` z `time-range` zwraca oczekiwaną liczbę pozycji.
4. `--verify-storage` kończy się kodem 0.
5. Synchronizacja klientem (`vdirsyncer`, skill `kalendarz-i-kontakty-caldav`) w obie strony.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `radicale` · danaco-id-0330 · plik `references/dane-kopie-wdrozenie.md`
