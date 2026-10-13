---
name: imapsync
description: "imapsync 2.314 przenosi i synchronizuje pocztę między dwoma serwerami IMAP, folder po folderze, bez duplikatów przy ponownym przebiegu: migracja skrzynki klienta na nowy serwer, druga synchronizacja po przełączeniu MX, inwentaryzacja folderów (--justfoldersizes), próba bez zmian (--dry), sprawdzenie logowania (--justlogin), hasła z plików (--passfile1/2), mapowanie folderów, Gmail i Microsoft 365. Używaj zawsze, gdy pada „przenieś pocztę”, „migracja skrzynek”, „zmiana serwera poczty”, „skopiuj skrzynkę IMAP”, „ile wiadomości jest w folderach”. Kopia skrzynki do lokalnego Maildir to mbsync, pojedyncze listy himalaya, plik PST readpst."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0285
  program: imapsync
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "2.314"
---

# imapsync

imapsync loguje się do dwóch serwerów IMAP (`host1` — źródło, `host2` — cel) i kopiuje
wiadomości folder po folderze. Ponowny przebieg dociąga tylko brakujące wiadomości (porównuje
nagłówki `Message-Id` i `Received`), więc migrację robi się w dwóch przebiegach: przed i po
przełączeniu MX.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `imapsync` → wersja 2.314 |
| dziennik | `LOG_imapsync/<data>_<user1>_<user2>.txt` w bieżącym katalogu — uruchamiaj z katalogu zadania |
| pliki tymczasowe | nakładka dodaje `--tmpdir "$TMPDIR/imapsync"` (domyślne `~/tmp` w zamkniętym katalogu domowym daje kod 13); własne `--tmpdir` ma pierwszeństwo |
| serwer próbny | `--testslive` łączy z publicznymi kontami testowymi autora (`test1.lamiral.info:993`) |
| wynik | ostatni wiersz dziennika: `Exiting with return value N (NAZWA)`; 0 sukces, 101 brak połączenia z host1 |
| serwer poczty Nexusa | port 993 tego serwera to produkcyjna poczta — nie używaj jej kont do prób |

Kiedy co innego: kopia skrzynki do plików Maildir — `mbsync`; odczyt i wysyłka listów —
`himalaya`; poczta z pliku PST — `readpst`; testowa skrzynka SMTP — `mailpit`.

## Przepisy

### Wersja

```bash przepis
imapsync --version
# oczekiwane: 2.314
```

### Przebieg próbny na publicznych kontach testowych

```bash przepis
# limit: 300
timeout 250 imapsync --testslive > live.log 2>&1
grep -E 'Detected 0 errors|Exiting with return value 0' live.log
ls LOG_imapsync | grep -c 'test1_test2'
# oczekiwane: Detected 0 errors
# oczekiwane: Exiting with return value 0 (EX_OK: successful termination)
# oczekiwane: 1
```

`--testslive` sprawdza, czy imapsync, TLS i sieć działają, zanim dotkniesz skrzynek klienta.

### Inwentaryzacja folderów

```bash przepis
# limit: 300
timeout 250 imapsync --testslive --justfoldersizes > rozmiary.log 2>&1
grep -E '^Host1 Nb messages|^Host1 Total size|Exiting because of --justfoldersizes' rozmiary.log | sed 's/ \{2,\}/ /g' | cut -c1-40
# oczekiwane: Host1 Nb messages:
# oczekiwane: Host1 Total size:
# oczekiwane: Exiting because of --justfoldersizes
```

Liczby i rozmiary per folder po obu stronach zapisz przed migracją i porównaj po niej.

### Błąd połączenia i hasło spoza dziennika

```bash przepis
umask 077 && echo 'tajne-haslo-proby' > haslo1 && echo 'tajne-haslo-proby' > haslo2
timeout 60 imapsync --host1 127.0.0.1 --port1 1 --user1 jan --passfile1 haslo1 --host2 127.0.0.1 --port2 1 --user2 jan --passfile2 haslo2 --justlogin > wynik.log 2>&1 || echo "kod=$?"
grep -o 'Exiting with return value 101 (EXIT_CONNECTION_FAILURE_HOST1)' wynik.log
cat wynik.log LOG_imapsync/*.txt | grep -c 'tajne-haslo-proby' || true
# oczekiwane: kod=101
# oczekiwane: Exiting with return value 101 (EXIT_CONNECTION_FAILURE_HOST1)
# oczekiwane: 0
```

Hasła z `--passfile1`/`--passfile2` (pliki 0600) nie trafiają do dziennika ani do listy procesów;
`--password1` w wierszu poleceń widać w `ps` i w logu.

## Plan migracji skrzynki

1. `--justlogin` po obu stronach — dane logowania i TLS działają.
2. `--justfoldersizes` — punkt odniesienia: liczba i rozmiar wiadomości per folder.
3. `--dry --justfolders --automap` — sprawdź mapowanie „Sent Items” → „Wysłane”, „Deleted Items” →
   „Kosz”; korekty `--f1f2 'Wysłane=Sent'` albo `--regextrans2`; pomijanie `--exclude '^Junk|^Spam'`.
4. Pierwsza synchronizacja (godziny przy dużych skrzynkach), bez `--delete2`, z `--errorsmax 50`;
   dziennik zachowaj.
5. Przełączenie MX w DNS, potem druga synchronizacja — dociąga pocztę z okresu przejścia.
6. `--justfoldersizes` ponownie — różnice tylko o wiadomości wypisane w dzienniku jako odrzucone.
7. `--delete2` (cel lustrem źródła) wyłącznie świadomie.

Szyfrowanie: `--ssl1 --ssl2` (port 993) albo `--tls1 --tls2` (STARTTLS na 143). Gmail i
Microsoft 365: `--gmail1`, `--office2` ustawiają hosty i opcje; wymagają haseł aplikacji albo
OAuth (`--oauthaccesstoken1`). Skrzynki hurtowo: pętla po pliku CSV `user;hasło_plik` z osobnym
dziennikiem na skrzynkę.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `LOG_imapsync` w dziwnym miejscu | dziennik powstaje w bieżącym katalogu | `cd` do katalogu zadania; `--logdir` |
| kod wyjścia „zgubiony” | `imapsync … | tail` podaje kod `tail` | `imapsync … > log 2>&1; echo $?` albo ostatni wiersz dziennika |
| `EXIT_CONNECTION_FAILURE_HOST1` (101) | zły host, port albo zapora | `--justlogin`, `openssl s_client -connect host:993` |
| kod 13, `Error creating tmpdir …/tmp : Permission denied` | program uruchomiony z pominięciem nakładki | polecenie `imapsync` z `bin/` albo `--tmpdir "$TMPDIR/imapsync"` |
| dodatkowe połączenie „Probing imap ssl” | imapsync sonduje SSL na tym samym porcie | `--nosslcheck`, gdy serwer nie ma SSL na tym porcie |
| wiadomości w złych folderach | różne nazwy folderów specjalnych | `--automap`, `--f1f2` |
| usunięte wiadomości w celu | `--delete2` | używaj dopiero po weryfikacji |
| hasło w dzienniku lub `ps` | `--password1` w wierszu | `--passfile1`, `--passfile2` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `imapsync` · danaco-id-0285 · plik `SKILL.md`
