---
name: gpg
description: "GnuPG 2.4.8 (OpenPGP) na serwerze Danaco — szyfrowanie plików hasłem (-c) albo kluczem publicznym odbiorcy, podpisy odłączone i jawne (clearsign), weryfikacja podpisów (gpg --verify, gpgv, --status-fd), generowanie kluczy bez interakcji (ed25519/cv25519), eksport i import kluczy, szyfrowanie katalogów przez tar. Na koncie agenta domyślne ~/.gnupg nie powstanie (dom zamknięty do zapisu) — zawsze GNUPGHOME w /danaco-nexus/danaco-cache/konta/$USER/gnupg albo w $TMPDIR, w trybie wsadowym --batch --pinentry-mode loopback --passphrase-file. Sięgaj po ten skill przy „zaszyfruj ten plik hasłem przed wysyłką”, „podpisz cyfrowo dokument albo manifest sum kontrolnych”, „zweryfikuj podpis paczki”, „wygeneruj parę kluczy do podpisywania wydań”, „zaszyfruj dane dla konkretnego odbiorcy”, „gpg: Fatal: nie można utworzyć katalogu ~/.gnupg”."
license: GnuPG — GNU GPL v3. Standard OpenPGP — otwarta specyfikacja (RFC 4880), bez opłat licencyjnych.
---

# GnuPG 2.4.8 — szyfrowanie i podpisy OpenPGP

`gpg` (z bibliotekami libgcrypt 1.12.0) szyfruje i podpisuje pliki w standardzie OpenPGP. Na serwerze
Danaco to pakiet systemowy; z kont agentów działa po wskazaniu katalogu kluczy zmienną `GNUPGHOME`.

## 1. Do czego służy i kiedy go używać

- **Plik zaszyfrowany hasłem** (umowa, eksport bazy) do wysłania mailem lub na nośnik — `gpg -c`, AES256
  (przepisy 2–3).
- **Szyfrowanie dla konkretnej osoby** jej kluczem publicznym — odszyfruje tylko ona (przepisy 9–10).
- **Podpisy wydań i manifestów** (`SHA256SUMS.asc`) oraz ich weryfikacja w skryptach — `gpgv` z plikiem
  zaufanych kluczy albo `--status-fd` z porównaniem odcisku (przepisy 6–8).
- **Pary kluczy do automatyzacji** (np. podpisywanie paczek przez CI) bez interakcji (przepis 5).

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Proste szyfrowanie plików kluczem publicznym lub hasłem, bez sieci zaufania | `age` (X25519) — krótsze klucze i polecenia |
| Sekrety w YAML/JSON/ENV w repozytorium | `sops` (z kluczami age) |
| Certyfikaty X.509, TLS, CSR | `openssl` 3.5.5 |
| Tylko integralność plików (bez autorstwa) | `sha256sum`, `b3sum` |
| Archiwum z hasłem dla odbiorcy bez GnuPG | `7z -p` (AES-256) |
| Podpisywanie commitów git | gpg działa, ale wymaga `GNUPGHOME` także w procesie git (przepis 14) |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenia | `/usr/bin/gpg`, `gpgv`, `gpgconf`, `gpg-agent` (pakiety systemowe) |
| Wersja | `gpg --version` → `gpg (GnuPG) 2.4.8`, `libgcrypt 1.12.0` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/bezpieczenstwo.json`, wpis `gpg` (`status: nie-dziala` — bo bez `GNUPGHOME` każda operacja kończy się błędem); wywołanie: `export GNUPGHOME=/danaco-nexus/danaco-cache/konta/$(id -un)/gnupg; mkdir -p -m 700 "$GNUPGHOME"; gpg --batch --pinentry-mode loopback --passphrase-file haslo.txt -c -o umowa.pdf.gpg umowa.pdf` |
| Katalog kluczy | brak `~/.gnupg`; `GNUPGHOME` nie jest ustawiany przez `/etc/profile.d/51-danaco-cache.sh` ani `pam_env.conf` — ustaw go sam |
| Gniazdo agenta | przy niestandardowym `GNUPGHOME`: `/run/user/UID/gnupg/d.<skrót>/S.gpg-agent` (`gpgconf --list-dirs agent-socket`) |
| Komunikaty | po polsku (`LANG=pl_PL.UTF-8`), np. `Poprawny podpis złożony przez …`, `Błędny klucz sesji` |

## 3. Pliki tymczasowe i pamięć podręczna

- **Bez `GNUPGHOME` nic nie działa**: `gpg: Fatal: nie można utworzyć katalogu „/danaco-nexus/danaco-user/admin/.gnupg”:
  Brak dostępu`, kod 2 (dom zamknięty do zapisu). Katalog kluczy konta: `/danaco-nexus/danaco-cache/konta/$USER/gnupg`
  (prawa 700); na próby — osobny katalog w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), usuwany po teście.
- W `GNUPGHOME` powstają: `pubring.kbx`, `private-keys-v1.d/` (klucze prywatne), `trustdb.gpg`, `tofu.db`,
  `random_seed` i `openpgp-revocs.d/ODCISK.rev` (certyfikat unieważnienia generowany automatycznie przy
  tworzeniu klucza — zachowaj go poza serwerem).
- `gpg-agent` startuje sam i zostaje w tle; po pracy: `GNUPGHOME=… gpgconf --kill gpg-agent`.
- Hasła tylko w plikach z prawami 600 (`--passphrase-file`), nigdy w argumentach (`--passphrase` widać w `ps`).
- Nie zapisuj odszyfrowanych danych obok zaszyfrowanych w katalogach współdzielonych; wyniki pośrednie w `$TMPDIR`.

## 4. Przegląd opcji i podkomend

| Opcja | Działanie |
|---|---|
| `-c`, `--symmetric` | szyfrowanie hasłem (domyślnie AES256, S2K SHA512) |
| `-e -r ODBIORCA`, `-f PLIK.asc` (`--recipient-file`) | szyfrowanie kluczem publicznym (z bazy albo prosto z pliku klucza) |
| `-d`, `--decrypt` | odszyfrowanie (hasłem lub kluczem prywatnym) |
| `-s`, `--detach-sign` (`-b`), `--clearsign` | podpis włączony, odłączony, jawny tekstowy |
| `--verify PODPIS [PLIK]` | weryfikacja; `gpgv --keyring PLIK` — weryfikacja tylko wskazanymi kluczami |
| `-a`, `--armor` | wynik tekstowy (ASCII, `-----BEGIN PGP …`) |
| `-o PLIK`, `--yes` | plik wyjściowy, nadpisywanie bez pytania |
| `--batch`, `--pinentry-mode loopback`, `--passphrase-file PLIK` | praca bez terminala i okien pinentry |
| `--quick-gen-key UID ALGO UŻYCIE WAŻNOŚĆ`, `--quick-add-key ODCISK ALGO UŻYCIE WAŻNOŚĆ` | klucze bez dialogu |
| `--list-keys`, `--list-secret-keys`, `--with-colons`, `--fingerprint` | lista kluczy (`--with-colons` do skryptów) |
| `--export`, `--export-secret-keys`, `--import` | przenoszenie kluczy |
| `--local-user ODCISK` (`-u`) | którym kluczem podpisać |
| `--trust-model always` | pomiń sieć zaufania (tylko gdy odcisk zweryfikowany inaczej) |
| `--status-fd 1` | komunikaty maszynowe (`GOODSIG`, `VALIDSIG`, `BADSIG`…) |
| `--compress-algo none` | bez kompresji (pliki już skompresowane) |
| `--no-symkey-cache` | nie zapamiętuj hasła symetrycznego w agencie |

Kody wyjścia: `0` — sukces (także dobry podpis z ostrzeżeniem o zaufaniu), `1` — zły podpis (`gpgv`),
`2` — błąd (złe hasło, brak katalogu, bezużyteczny klucz).

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 w `$TMPDIR/gpg` z trzema katalogami kluczy: `gnupg` (nadawca, właściciel klucza),
`odbiorca` (tylko klucz publiczny) i `pusty`. W przepisach `export GNUPGHOME=…/gnupg` i plik hasła `haslo.txt`
z prawami 600.

### Przepis 1. Katalog kluczy konta

```bash
gpg --batch --list-keys          # gpg: Fatal: nie można utworzyć katalogu „…/.gnupg”: Brak dostępu (kod 2)
export GNUPGHOME=/danaco-nexus/danaco-cache/konta/$USER/gnupg
mkdir -p -m 700 "$GNUPGHOME"
gpgconf --list-dirs agent-socket  # /run/user/1001/gnupg/d.…/S.gpg-agent
```

Zmienną ustaw w każdym skrypcie (sesje agentów nie mają jej w środowisku). Na próby używaj osobnego katalogu
w `$TMPDIR`, żeby nie mieszać kluczy testowych z kluczami konta.

### Przepis 2. Szyfrowanie hasłem

```bash
printf 'Haslo-Proby-2026\n' > haslo.txt && chmod 600 haslo.txt
gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt -c -o umowa.txt.gpg umowa.txt
file umowa.txt.gpg
```

Wynik: kod 0, `PGP symmetric key encrypted data - AES with 256-bit key salted & iterated - SHA512`. Hasło
przekaż odbiorcy innym kanałem niż plik (np. SMS, telefon).

### Przepis 3. Odszyfrowanie i złe hasło

```bash
gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt -d -o odszyfr.txt umowa.txt.gpg
cmp umowa.txt odszyfr.txt && echo IDENTYCZNE
gpg --batch --yes --pinentry-mode loopback --passphrase-file zle.txt -d -o x.txt umowa.txt.gpg; echo $?
```

Wynik: `dane zaszyfrowano za pomocą AES256.CFB`, `zaszyfrowane jednym hasłem`, pliki identyczne (polskie znaki
zachowane). Złe hasło: `błąd odszyfrowywania: Błędny klucz sesji`, kod 2 — także zaraz po udanym odszyfrowaniu
(podane w pliku hasło ma pierwszeństwo przed pamięcią agenta).

### Przepis 4. Wersja tekstowa (ASCII)

```bash
gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt -c -a -o umowa.txt.asc umowa.txt
head -1 umowa.txt.asc          # -----BEGIN PGP MESSAGE-----
```

Armor to base64 z nagłówkami: duże pliki rosną o ok. jedną trzecią, małe bardziej (próba: 127 B binarnie →
236 B jako tekst). Za to przechodzi przez czat, formularz i treść maila.

### Przepis 5. Para kluczy bez interakcji

```bash
gpg --batch --pinentry-mode loopback --passphrase-file haslo.txt \
  --quick-gen-key 'Wydania Danaco (proba) <wydania@danaco.test>' ed25519 sign,cert 1y
FPR=$(gpg --list-keys --with-colons wydania@danaco.test | awk -F: '/^fpr/{print $10; exit}')
gpg --batch --pinentry-mode loopback --passphrase-file haslo.txt --quick-add-key "$FPR" cv25519 encr 1y
gpg --list-keys wydania@danaco.test
```

Wynik (1,9 s): `pub ed25519 2026-09-29 [SC] [wygasa: 2027-09-29]`, odcisk `1395A26B…1F29`,
`uid [absolutne] Wydania Danaco (proba) …`, `sub cv25519 2026-09-29 [E]`. Klucz podpisujący i podklucz szyfrujący
z datą ważności; certyfikat unieważnienia powstał w `openpgp-revocs.d/`. Hasło klucza prywatnego — w pliku 600
albo menedżerze sekretów CI.

### Przepis 6. Klucz publiczny dla odbiorcy

```bash
gpg --armor --export "$FPR" > wydania.asc                  # -----BEGIN PGP PUBLIC KEY BLOCK-----
GNUPGHOME=$TMPDIR/gpg/odbiorca gpg --batch --import wydania.asc   # Ogółem przetworzonych kluczy: 1
gpg --fingerprint "$FPR"                                   # odcisk do porównania innym kanałem
```

Odbiorca porównuje odcisk (np. przez telefon) — dopiero to potwierdza, że klucz należy do nadawcy.

### Przepis 7. Podpis manifestu sum kontrolnych

```bash
sha256sum umowa.txt > SHA256SUMS
gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt --local-user "$FPR" \
  --armor --detach-sign -o SHA256SUMS.asc SHA256SUMS
GNUPGHOME=$TMPDIR/gpg/odbiorca gpg --batch --verify SHA256SUMS.asc SHA256SUMS; echo $?
```

Wynik u odbiorcy: `Poprawny podpis złożony przez „Wydania Danaco (proba) <wydania@danaco.test>” [nieznany]`,
`OSTRZEŻENIE: Ten klucz nie jest poświadczony zaufanym podpisem!`, odcisk klucza, kod 0. Ostrzeżenie mówi
tylko, że odbiorca nie poświadczył klucza — sam podpis jest poprawny.

### Przepis 8. Weryfikacja w skryptach: gpgv i status-fd

```bash
gpg --export "$FPR" > wydania.gpg                            # zaufany klucz w pliku (binarnie)
gpgv --keyring ./wydania.gpg SHA256SUMS.asc SHA256SUMS; echo $?       # Poprawny podpis, 0
gpgv --keyring ./wydania.gpg SHA256SUMS.asc zmieniony; echo $?        # NIEPOPRAWNY podpis, 1
gpg --batch --status-fd 1 --verify SHA256SUMS.asc SHA256SUMS 2>/dev/null | grep -E 'GOODSIG|VALIDSIG'
```

`gpgv` ufa wyłącznie kluczom z `--keyring` i daje czysty kod 0/1 — najlepszy do CI i instalatorów. W `gpg
--status-fd` sprawdzaj linię `VALIDSIG ODCISK …` i porównuj odcisk z oczekiwanym (sam `GOODSIG` przyjmie
podpis dowolnym kluczem z bazy).

### Przepis 9. Szyfrowanie dla odbiorcy — zaufanie klucza

```bash
GNUPGHOME=$TMPDIR/gpg/odbiorca gpg --batch --yes -r wydania@danaco.test -e -o x.gpg umowa.txt
# 8B546B5D804C1488: Nie ma żadnej pewności, czy ten klucz należy do tej osoby
# umowa.txt: encryption failed: Bezużyteczny klucz publiczny   (kod 2)
GNUPGHOME=$TMPDIR/gpg/odbiorca gpg --batch --yes --trust-model always -r wydania@danaco.test -e -o dla-wydan.gpg umowa.txt
gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt -d -o z-klucza.txt dla-wydan.gpg
```

W trybie wsadowym gpg odmawia szyfrowania do niepoświadczonego klucza. `--trust-model always` stosuj tylko po
sprawdzeniu odcisku (przepis 6). Odszyfrowanie: `zaszyfrowano kluczem cv25519 o identyfikatorze 8B546B5D804C1488`,
pliki identyczne.

### Przepis 10. Szyfrowanie prosto z pliku klucza

```bash
GNUPGHOME=$TMPDIR/gpg/pusty gpg --batch --yes -f wydania.asc -e -o z-pliku.gpg umowa.txt
```

`-f/--recipient-file` szyfruje kluczem z pliku bez importu do bazy i bez pytania o zaufanie (kod 0) — wygodne
w skryptach, które dostają klucz odbiorcy razem z zadaniem. Plik odszyfrował się kluczem prywatnym z przepisu 5.

### Przepis 11. Podpis jawny w treści

```bash
gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt --clearsign -o umowa.txt.asc umowa.txt
head -3 umowa.txt.asc        # -----BEGIN PGP SIGNED MESSAGE----- / Hash: SHA512
```

Tekst pozostaje czytelny, podpis jest dołączony na końcu; odbiorca weryfikował go `gpg --verify umowa.txt.asc`
(„Poprawny podpis”). Nadaje się do komunikatów i ogłoszeń; do plików binarnych — podpis odłączony (przepis 7).

### Przepis 12. Katalog: tar i gpg w potoku

```bash
tar -C "$TMPDIR/gpg" -cf - katalog | gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt -c -o katalog.tar.gpg
mkdir -p rozp && gpg --batch --pinentry-mode loopback --passphrase-file haslo.txt -d katalog.tar.gpg | tar -C rozp -xf -
```

Wynik: `rozp/katalog/a.txt`, `rozp/katalog/pod/b.txt` — struktura odtworzona, bez niezaszyfrowanego archiwum
na dysku.

### Przepis 13. Duże pliki i kompresja

```bash
gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt -c -o out.gpg losowe.bin
gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt --compress-algo none -c -o out.gpg losowe.bin
```

| Plik | Domyślnie (z kompresją) | `--compress-algo none` |
|---|---|---|
| 200 MB danych losowych | 3,91 s, 210,3 MB | 0,56 s, 209,7 MB |
| 47 MB tekstu (liczby) | 1,39 s, 11,0 MB | 0,23 s, 46,9 MB |

Dla danych już skompresowanych (zip, jpg, mp4, `.gz`) wyłącz kompresję — 7× szybciej, rozmiar bez zmian.
Odszyfrowanie 47 MB bez kompresji: 0,17 s.

### Przepis 14. Kopia klucza prywatnego i porządki

```bash
gpg --batch --pinentry-mode loopback --passphrase-file haslo.txt --armor --export-secret-keys "$FPR" > klucz-prywatny.asc
chmod 600 klucz-prywatny.asc          # -----BEGIN PGP PRIVATE KEY BLOCK-----
GNUPGHOME=… gpgconf --kill gpg-agent
git -c gpg.program=gpg commit -S …    # w procesie git też musi być ustawione GNUPGHOME (niesprawdzone)
```

Kopię klucza prywatnego i certyfikat unieważnienia (`openpgp-revocs.d/ODCISK.rev`) przechowuj poza serwerem
(sejf, menedżer haseł). Po pracy zatrzymaj agenta każdego używanego `GNUPGHOME`; testowe katalogi usuń.

### Przepis 15. Szyfrowanie z podpisem w jednym kroku

```bash
gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt -u "$FPR" -r ODBIORCA -se -o sp.gpg umowa.txt
gpg --batch --pinentry-mode loopback --passphrase-file haslo.txt -d -o /dev/null sp.gpg     # u odbiorcy
```

Przy odszyfrowaniu gpg wypisał `zaszyfrowano kluczem cv25519 o identyfikatorze AFFA5FB75962FD15` i `Poprawny podpis
złożony przez „Test Danaco <test@danaco.test>” [absolutne]` — odbiorca wie, kto przysłał plik i że nikt go nie zmienił.

### Przepis 16. Daty ważności kluczy: kontrola i przedłużenie

```bash
gpg --list-keys --with-colons | awk -F: '$1=="pub"||$1=="sub"{printf "%s %s wygasa=%s\n", $1, $5, ($7==""?"nigdy":strftime("%Y-%m-%d", $7))}'
gpg --batch --pinentry-mode loopback --passphrase-file haslo.txt --quick-set-expire "$FPR" 1y         # klucz główny
gpg --batch --pinentry-mode loopback --passphrase-file haslo.txt --quick-set-expire "$FPR" 1y '*'     # wszystkie podklucze
```

Wynik: klucz z ważnością 30 dni (`wygasa=2026-10-29` dla `pub` i `sub`) po przedłużeniu ma `wygasa=2027-09-29`
na obu poziomach. Pole 7 formatu `--with-colons` to data wygaśnięcia w sekundach epoki — prosty monitor
„kluczy wygasających w ciągu 30 dni” dla CI. Po przedłużeniu wyeksportuj klucz publiczny ponownie i przekaż
odbiorcom.

### Przepis 17. Unieważnienie klucza

```bash
R=$GNUPGHOME/openpgp-revocs.d/$FPR.rev
sed 's/^:-----BEGIN/-----BEGIN/' "$R" > rev.asc              # zdjęcie zabezpieczającego dwukropka
GNUPGHOME=$TMPDIR/gpg/odb2 gpg --batch --import rev.asc
GNUPGHOME=$TMPDIR/gpg/odb2 gpg --list-keys "$FPR" | head -1    # pub ed25519 2026-09-29 [SC] [unieważniono: 2026-09-29]
GNUPGHOME=$TMPDIR/gpg/odb2 gpg --batch --status-fd 1 --verify stary.sig umowa.txt | grep -E 'REVKEYSIG|KEYREVOKED'
```

Certyfikat unieważnienia z `openpgp-revocs.d` ma w pierwszej linii dopisany dwukropek (przed przypadkowym
użyciem) — usuń go przed importem. U odbiorcy klucz pokazuje `[unieważniono: …]`, a stary podpis dalej weryfikuje
się z kodem **0** i komunikatami `Poprawny podpis …` oraz `OSTRZEŻENIE: Ten klucz został unieważniony przez
właściciela!` (`REVKEYSIG`, `KEYREVOKED` w `--status-fd`). Skrypty weryfikujące muszą więc odrzucać `REVKEYSIG`
same — kod wyjścia tego nie zrobi.

## 6. Integracja z innymi programami serwera

- **`sha256sum`** (uutils 0.10) / **`b3sum`**: manifest sum kontrolnych podpisywany gpg (przepis 7); odbiorca:
  `gpgv …` i `sha256sum -c SHA256SUMS`.
- **`tar`**, **`7z`**: archiwa katalogów przed szyfrowaniem (przepis 12); `7z -p` dla odbiorców bez GnuPG.
- **`age`** i **`sops`**: prostsze szyfrowanie i sekrety w repozytoriach.
- **`gh release`** (skill `gh`): publikacja plików z `SHA256SUMS.asc` obok paczek (zapis tylko na zlecenie).
- **`git`**: podpisy commitów i tagów z `GNUPGHOME` ustawionym dla procesu git.
- `bramka` nie uruchamia gpg (brak odwołań w module) — podpisy to etap wydania, nie testów.

## 7. Wydajność

| Pomiar (29.09.2026) | Wynik |
|---|---|
| szyfrowanie/odszyfrowanie małego pliku hasłem | 0,15–1,4 s (pierwsze wywołanie uruchamia agenta) |
| generowanie ed25519 + cv25519 | 1,9 s |
| podpis / weryfikacja manifestu | 0,3 s / 0,02 s (`gpgv`) |
| 200 MB losowych: z kompresją / bez | 3,91 s / 0,56 s |

- Kosztem jest kompresja, nie szyfrowanie — `--compress-algo none` dla danych nieściśliwych.
- Klucze ed25519/cv25519 są szybkie i krótkie; RSA 4096 generuje się wielokrotnie dłużej (niesprawdzone).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `gpg: Fatal: nie można utworzyć katalogu „…/.gnupg”: Brak dostępu`, kod 2 | brak `GNUPGHOME`, dom tylko do odczytu | `export GNUPGHOME=/danaco-nexus/danaco-cache/konta/$USER/gnupg` + `mkdir -m 700` |
| Proces czeka na hasło / błąd pinentry bez terminala | brak trybu wsadowego | `--batch --pinentry-mode loopback --passphrase-file PLIK` |
| `błąd odszyfrowywania: Błędny klucz sesji`, kod 2 | złe hasło | sprawdź plik hasła (końcowa nowa linia jest obcinana) |
| `Nie ma żadnej pewności, czy ten klucz należy do tej osoby` + `Bezużyteczny klucz publiczny` | klucz odbiorcy niepoświadczony | weryfikacja odcisku, potem `--trust-model always` albo `-f plik.asc` |
| `OSTRZEŻENIE: Ten klucz nie jest poświadczony zaufanym podpisem!` przy `--verify` | brak sieci zaufania | informacyjne; w skryptach `gpgv --keyring` albo porównanie `VALIDSIG` |
| `NIEPOPRAWNY podpis`, kod 1 | plik zmieniony po podpisaniu | nie używaj pliku; pobierz ponownie |
| Szyfrowanie dużego pliku trwa długo | kompresja nieściśliwych danych | `--compress-algo none` |
| Po pracy działa `gpg-agent` | agent startuje automatycznie | `gpgconf --kill gpg-agent` z tym samym `GNUPGHOME` |
| Hasło widoczne w `ps` | `--passphrase` w argumentach | `--passphrase-file` z prawami 600 |

## 9. Checklista

- [ ] `GNUPGHOME` ustawione na katalog 700 poza `~` (konto albo `$TMPDIR` dla prób).
- [ ] Tryb wsadowy: `--batch --pinentry-mode loopback --passphrase-file` (plik 600).
- [ ] Odciski kluczy porównane innym kanałem przed zaufaniem.
- [ ] Weryfikacja w skryptach przez `gpgv --keyring` albo `VALIDSIG` z oczekiwanym odciskiem.
- [ ] Kompresja wyłączona dla danych nieściśliwych.
- [ ] Kopia klucza prywatnego i certyfikatu unieważnienia poza serwerem.
- [ ] Agent zatrzymany, katalogi testowe usunięte, odszyfrowane dane nie zostają w katalogach współdzielonych.

## 10. Ścieżka nauki

1. **Środowisko.** Przepis 1: zobacz błąd bez `GNUPGHOME`, ustaw katalog, sprawdź gniazdo agenta.
2. **Hasło.** Przepisy 2–4: szyfrowanie, odszyfrowanie, złe hasło, armor.
3. **Klucze.** Przepisy 5–6: para ed25519/cv25519, eksport, import u odbiorcy, porównanie odcisku.
4. **Podpisy.** Przepisy 7–8 i 11: manifest, `gpgv`, `--status-fd`, clearsign; podrób plik i zobacz kod 1.
5. **Szyfrowanie do odbiorców.** Przepisy 9–10: sieć zaufania, `--trust-model always`, `--recipient-file`.
6. **Produkcja.** Przepisy 12–14: katalogi przez tar, duże pliki, kopie kluczy, sprzątanie; skrypt wydania:
   paczka → `SHA256SUMS` → podpis → publikacja.

## 11. Licencja

GnuPG — GNU GPL v3 (pakiet systemowy); libgcrypt — LGPL. Standard OpenPGP (RFC 4880 i następcy) — otwarta
specyfikacja, bez opłat licencyjnych.
