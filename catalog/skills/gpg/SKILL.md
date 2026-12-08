---
name: gpg
description: "Szyfruje pliki hasłem albo kluczem publicznym odbiorcy, podpisuje i weryfikuje podpisy (odłączone, jawne, manifest SHA256SUMS), generuje i przenosi klucze OpenPGP bez interakcji (GnuPG 2.4.8, ed25519 i cv25519). Używaj zawsze, gdy trzeba zaszyfrować plik przed wysyłką klientowi, zaszyfrować dane dla konkretnej osoby, podpisać wydanie lub manifest sum kontrolnych, zweryfikować podpis pobranej paczki w skrypcie (gpgv), wygenerować parę kluczy do CI albo przedłużyć lub unieważnić klucz. Prostsze szyfrowanie bez sieci zaufania to age, sekrety w repozytorium to sops, certyfikaty X.509 to openssl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie gpg (nakładka ustawia GNUPGHOME); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0064
  program: gpg
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "2.4.8"
---

# gpg — szyfrowanie i podpisy OpenPGP

GnuPG 2.4.8 z pakietu systemowego (libgcrypt 1.12.0). Najczęstsze potknięcia na serwerze to katalog
kluczy i praca bez terminala; obie sprawy rozwiązuje nakładka i stały zestaw opcji wsadowych.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gpg` → nakładka `/danaco-nexus/danaco-programs/bin/gpg` → `/usr/bin/gpg` |
| katalog kluczy | nakładka ustawia `GNUPGHOME=~/.gnupg`, gdy zmienna jest pusta; `~/.gnupg` to dowiązanie do katalogu w `/etc/danaco/secrets` (konto `danaco-official`: `servers/danaco-official-danaco-<serwer>-gnupg`, 700). Klucze leżą wyłącznie w `/etc/danaco/secrets`, nigdy w `/danaco-nexus/danaco-cache`; konto bez `~/.gnupg` dostaje katalog tymczasowy procesu (sprawdzone 08.12.2026) |
| `gpgv`, `gpgconf`, `gpg-agent` | `/usr/bin`, **bez nakładki** — przy nich ustaw `GNUPGHOME` sam |
| komunikaty | po polsku przy `LANG=pl_PL.UTF-8` („Poprawny podpis…”, „Błędny klucz sesji”); w skryptach czytaj kody i `--status-fd` |
| kody wyjścia | 0 sukces (także poprawny podpis z ostrzeżeniem o zaufaniu); 1 zły podpis (`gpgv`); 2 błąd: złe hasło, bezużyteczny klucz |

Kiedy co innego: proste szyfrowanie kluczem X25519 albo hasłem, bez sieci zaufania — `age`;
sekrety w YAML, JSON i ENV w repozytorium — `sops`; certyfikaty TLS i CSR — `openssl`; sama
integralność bez autorstwa — `sha256sum`; archiwum z hasłem dla odbiorcy bez GnuPG — `7z -p`.

## Zasady pracy wsadowej

- Zawsze `--batch --pinentry-mode loopback --passphrase-file PLIK` (plik z prawami 600). Hasło
  w `--passphrase` widać w `ps`. Bez loopback gpg czeka na okno pinentry, którego nie ma.
- Próby i klucze testowe trzymaj w osobnym `GNUPGHOME` (w `$TMPDIR`), nie w katalogu kluczy konta.
- Po pracy: `GNUPGHOME=… gpgconf --kill gpg-agent` — agent startuje sam i zostaje w tle.
- Certyfikat unieważnienia (`$GNUPGHOME/openpgp-revocs.d/ODCISK.rev`) i kopię klucza prywatnego
  przechowuj poza serwerem.

## Przepisy

Przepisy tworzą własny `GNUPGHOME` w katalogu roboczym i na końcu zatrzymują jego agenta.

### Szyfrowanie hasłem, odszyfrowanie, złe hasło

```bash przepis
export GNUPGHOME=$PWD/klucze && mkdir -m 700 klucze
printf 'Haslo-Proby-2026\n' > haslo.txt && printf 'zle\n' > zle.txt && chmod 600 haslo.txt zle.txt
printf 'Umowa zażółć\n' > umowa.txt
G="gpg --batch --yes --pinentry-mode loopback"
$G --passphrase-file haslo.txt -c -o umowa.txt.gpg umowa.txt
$G --passphrase-file haslo.txt -d -o odszyfr.txt umowa.txt.gpg 2>/dev/null
cmp umowa.txt odszyfr.txt && echo IDENTYCZNE
$G --passphrase-file zle.txt -d -o x.txt umowa.txt.gpg 2>/dev/null || echo "zle-haslo kod=$?"
gpgconf --kill gpg-agent
# oczekiwane: IDENTYCZNE
# oczekiwane: zle-haslo kod=2
```

Domyślnie AES256 z S2K SHA512. `-a` daje wersję tekstową (`-----BEGIN PGP MESSAGE-----`) do maila
lub czatu, większą o około jedną trzecią. Hasło przekaż odbiorcy innym kanałem niż plik.

### Para kluczy bez dialogu, podpis manifestu, weryfikacja gpgv

```bash przepis
export GNUPGHOME=$PWD/klucze && mkdir -m 700 klucze
printf 'Haslo-Proby-2026\n' > haslo.txt && chmod 600 haslo.txt
G="gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt"
$G --quick-gen-key 'Wydania (proba) <wydania@example.test>' ed25519 sign,cert 1y 2>/dev/null
FPR=$(gpg --list-keys --with-colons wydania@example.test | awk -F: '/^fpr/{print $10; exit}')
$G --quick-add-key "$FPR" cv25519 encr 1y 2>/dev/null
echo paczka > paczka.tar && sha256sum paczka.tar > SHA256SUMS
$G -u "$FPR" --armor --detach-sign -o SHA256SUMS.asc SHA256SUMS
gpg --export "$FPR" > zaufane.gpg
gpgv --keyring ./zaufane.gpg SHA256SUMS.asc SHA256SUMS 2>/dev/null && echo "podpis kod=0"
echo dopisek >> SHA256SUMS
gpgv --keyring ./zaufane.gpg SHA256SUMS.asc SHA256SUMS 2>/dev/null || echo "podrobiony kod=$?"
gpgconf --kill gpg-agent
# oczekiwane: podpis kod=0
# oczekiwane: podrobiony kod=1
```

`gpgv` ufa wyłącznie kluczom z `--keyring` i oddaje czysty kod 0/1 — to właściwa weryfikacja dla CI
i instalatorów. Odbiorca sprawdza potem sumy: `sha256sum -c SHA256SUMS`. Klucz główny ed25519
tylko podpisuje (`sign,cert`), podklucz cv25519 szyfruje; oba z datą ważności.

### Szyfrowanie dla odbiorcy prosto z pliku klucza

```bash przepis
export GNUPGHOME=$PWD/nadawca && mkdir -m 700 nadawca odbiorca
printf 'Haslo-Proby-2026\n' > haslo.txt && chmod 600 haslo.txt
G="gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt"
GNUPGHOME=$PWD/odbiorca $G --quick-gen-key 'Odbiorca <odbiorca@example.test>' ed25519 sign,cert 1y 2>/dev/null
FPR=$(GNUPGHOME=$PWD/odbiorca gpg --list-keys --with-colons | awk -F: '/^fpr/{print $10; exit}')
GNUPGHOME=$PWD/odbiorca $G --quick-add-key "$FPR" cv25519 encr 1y 2>/dev/null
GNUPGHOME=$PWD/odbiorca gpg --armor --export "$FPR" > odbiorca.asc
printf 'Raport poufny\n' > raport.txt
gpg --batch --yes -f odbiorca.asc -e -o raport.txt.gpg raport.txt && echo zaszyfrowane
GNUPGHOME=$PWD/odbiorca $G -d raport.txt.gpg 2>/dev/null
gpgconf --kill gpg-agent; GNUPGHOME=$PWD/odbiorca gpgconf --kill gpg-agent
# oczekiwane: zaszyfrowane
# oczekiwane: Raport poufny
```

`-f/--recipient-file` szyfruje kluczem z pliku bez importu i bez pytania o zaufanie. Klucz
zaimportowany do bazy i niepoświadczony daje w trybie wsadowym „Bezużyteczny klucz publiczny”
(kod 2) — wtedy po porównaniu odcisku innym kanałem (`gpg --fingerprint`) dodaj
`--trust-model always`. Szyfrowanie z podpisem w jednym kroku: `-u NADAWCA -r ODBIORCA -se`.

### Weryfikacja maszynowa: status-fd i odcisk

```bash przepis
export GNUPGHOME=$PWD/klucze && mkdir -m 700 klucze
printf 'Haslo-Proby-2026\n' > haslo.txt && chmod 600 haslo.txt
G="gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt"
$G --quick-gen-key 'Wydania <wydania@example.test>' ed25519 sign 1y 2>/dev/null
FPR=$(gpg --list-keys --with-colons | awk -F: '/^fpr/{print $10; exit}')
echo tekst > plik.txt && $G -b -o plik.txt.sig plik.txt
gpg --batch --status-fd 1 --verify plik.txt.sig plik.txt 2>/dev/null | awk '$2=="VALIDSIG"{print $3}' > odcisk
[ "$(cat odcisk)" = "$FPR" ] && echo "odcisk zgodny"
gpgconf --kill gpg-agent
# oczekiwane: odcisk zgodny
```

W `--status-fd` sam `GOODSIG` przyjmie podpis dowolnym kluczem z bazy — porównuj odcisk z wiersza
`VALIDSIG`. Podpis kluczem unieważnionym nadal ma kod 0 i `GOODSIG`, dochodzi `REVKEYSIG` i
`KEYREVOKED` — skrypt musi te wiersze odrzucać sam.

### Katalog przez tar bez niezaszyfrowanego archiwum na dysku

```bash przepis
export GNUPGHOME=$PWD/klucze && mkdir -m 700 klucze
printf 'Haslo-Proby-2026\n' > haslo.txt && chmod 600 haslo.txt
mkdir -p dane/pod && echo a > dane/a.txt && echo b > dane/pod/b.txt
G="gpg --batch --yes --pinentry-mode loopback --passphrase-file haslo.txt"
tar -cf - dane | $G --compress-algo none -c -o dane.tar.gpg
mkdir rozp && $G -d dane.tar.gpg 2>/dev/null | tar -C rozp -xf -
cat rozp/dane/pod/b.txt
gpgconf --kill gpg-agent
# oczekiwane: b
```

Kompresja, nie szyfrowanie, jest kosztem: 200 MB danych losowych szyfruje się 3,9 s z kompresją
i 0,6 s z `--compress-algo none`. Dla zip, jpg, mp4 i `.gz` wyłączaj kompresję.

## Zarządzanie kluczami

| Zadanie | Polecenie |
|---|---|
| lista do skryptów | `gpg --list-keys --with-colons` (pole 10 wiersza `fpr` — odcisk, pole 7 wiersza `pub`/`sub` — wygaśnięcie w sekundach epoki) |
| przedłużenie | `gpg … --quick-set-expire ODCISK 1y` (klucz główny), `… ODCISK 1y '*'` (wszystkie podklucze); potem ponowny eksport publicznego |
| eksport | `gpg --armor --export ODCISK > pub.asc`; prywatny: `--export-secret-keys` do pliku 600 |
| import | `gpg --batch --import plik.asc` |
| unieważnienie | z `openpgp-revocs.d/ODCISK.rev` usuń dwukropek przed `-----BEGIN` w pierwszym wierszu i zaimportuj u odbiorców |
| podpis jawny | `--clearsign` — tekst czytelny, podpis na końcu; do plików binarnych podpis odłączony `-b` |
| podpis commitów | `git commit -S` działa, gdy proces git widzi ten sam `GNUPGHOME` |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces wisi albo błąd pinentry | brak trybu wsadowego | `--batch --pinentry-mode loopback --passphrase-file` |
| `Błędny klucz sesji`, kod 2 | złe hasło | sprawdź plik hasła; końcowa nowa linia jest obcinana |
| `Bezużyteczny klucz publiczny` | klucz odbiorcy niepoświadczony | porównaj odcisk, potem `--trust-model always` albo `-f plik.asc` |
| `gpgv` lub `gpgconf` nie widzą kluczy | brak nakładki, inny `GNUPGHOME` | ustaw `GNUPGHOME` jawnie |
| „Ten klucz nie jest poświadczony zaufanym podpisem” | brak sieci zaufania u odbiorcy | informacyjne; w skryptach `gpgv` albo `VALIDSIG` |
| podpis unieważnionym kluczem przechodzi z kodem 0 | gpg tylko ostrzega | odrzucaj `REVKEYSIG`, `KEYREVOKED` |
| `gpg-agent` działa po skrypcie | agent startuje automatycznie | `gpgconf --kill gpg-agent` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gpg` · danaco-id-0064 · plik `SKILL.md`
