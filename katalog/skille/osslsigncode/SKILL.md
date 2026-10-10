---
name: osslsigncode
description: "Podpisuje z Linuksa pliki Windows podpisem Authenticode (EXE, DLL, SYS, MSI, CAB, CAT, APPX, skrypty .ps1 i .js) certyfikatem PKCS#12 albo kluczem z tokena PKCS#11, ze znacznikiem czasu RFC 3161, podpisem zagnieżdżonym (-nest); weryfikuje, usuwa i wyciąga podpis. Używaj zawsze, gdy pada „podpisz instalator .exe albo .msi certyfikatem firmy”, „code signing”, „Windows ostrzega o nieznanym wydawcy”, „SmartScreen”, „sprawdź podpis pliku Windows”, „podpisz skrypt PowerShell”, także przy wydaniach z makensis, wixl, Tauri i Electron. Paczki Linuksa podpisuje rpm (rpmsign) albo gpg, sam instalator budują makensis i wixl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/kod/osslsigncode/program/usr/bin/osslsigncode); znacznik czasu wymaga sieci do serwera TSA; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0810
  program: osslsigncode
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.13"
---

# osslsigncode

Odpowiednik `signtool.exe` dla Linuksa: osadza w pliku podpis PKCS#7 (Authenticode) ze skrótem
treści, certyfikatem wydawcy i opcjonalnym znacznikiem czasu. Windows pokazuje wtedy nazwę
wydawcy zamiast „nieznany wydawca”, a SmartScreen buduje reputację certyfikatu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | `osslsigncode 2.13`, OpenSSL 3.5 |
| domyślny `-CAfile` | `/etc/ssl/certs/ca-certificates.crt` (urzędy publiczne) |
| polecenia | `sign`, `verify`, `add`, `attach-signature`, `extract-signature`, `remove-signature` |
| kody wyjścia | 0 sukces; 1 błąd albo nieudana weryfikacja (także plik bez podpisu) |

Kiedy co innego: budowa instalatora — `makensis` (NSIS) albo `wixl` (MSI), potem podpis tym
programem; podpis paczek `.rpm` — `rpm` (`rpmsign`); podpis dowolnego pliku dla Linuksa — `gpg`;
podpis aplikacji macOS — narzędzia Apple, nie ten program.

## Zasady podpisu wydania

- Hasło do `.p12` podawaj `-readpass plik` (plik 600) — `-pass` widać na liście procesów.
- Skrót `-h sha256` (domyślny w 2.13); SHA-1 tylko jako dodatkowy podpis `-nest` dla bardzo
  starych systemów.
- Zawsze znacznik czasu (`-ts http://…`) w wydaniu: bez niego podpis przestaje być ważny razem
  z certyfikatem.
- `-n` (nazwa) i `-i` (adres) widzi użytkownik w oknie UAC i właściwościach pliku.
- Podpisuj plik ostateczny: każda zmiana po podpisie (także `strip`, `upx`, ponowne spakowanie)
  unieważnia podpis.

## Przepisy

Plik PE do prób: `cli-64.exe` z setuptools środowiska Pythona na serwerze (14 KB, konsolowy
program Windows), zawsze kopiowany. Certyfikat próbny tworzy `scripts/certyfikat-testowy.sh`.

### Podpis EXE i weryfikacja z łańcuchem

```bash przepis
cp /danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/lib/python3.13/site-packages/setuptools/cli-64.exe app.exe
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh" >/dev/null
osslsigncode sign -pkcs12 cert.p12 -readpass haslo.txt -n "Aplikacja Demo" -i https://example.com -h sha256 -in app.exe -out app-podpisany.exe
osslsigncode verify -in app-podpisany.exe 2>&1 | grep -m1 'Signature verification' || true
osslsigncode verify -CAfile cert.pem -in app-podpisany.exe 2>&1 | grep -E 'Signature verification|Text description'
osslsigncode verify -in app.exe >/dev/null 2>&1 || echo "bez podpisu kod=$?"
# oczekiwane: Succeeded
# oczekiwane: Signature verification: failed
# oczekiwane: Signature verification: ok
# oczekiwane: Text description: Aplikacja Demo
# oczekiwane: bez podpisu kod=1
```

`verify` bez `-CAfile` sprawdza łańcuch względem urzędów publicznych — certyfikat samopodpisany
albo z własnego CA zawsze da tam `failed`, choć skróty się zgadzają (`Current message digest` =
`Calculated message digest`). Z `-CAfile` wynik jest wiarygodny.

### Skrypt PowerShell

```bash przepis
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh" >/dev/null
printf 'Write-Output "czesc"\r\n' > skrypt.ps1
osslsigncode sign -pkcs12 cert.p12 -readpass haslo.txt -in skrypt.ps1 -out skrypt-podpisany.ps1 >/dev/null
tail -n 1 skrypt-podpisany.ps1
osslsigncode verify -CAfile cert.pem -in skrypt-podpisany.ps1 2>&1 | grep -E 'Script file format|Signature verification'
# oczekiwane: # SIG # End signature block
# oczekiwane: Script file format: .ps1
# oczekiwane: Signature verification: ok
```

Podpis skryptu to blok komentarzy `# SIG # Begin signature block … End signature block` na końcu
pliku; zasady wykonywania PowerShell `AllSigned` i `RemoteSigned` go sprawdzają. Plik zapisuj
z końcami wierszy CRLF, tak jak zobaczy go Windows.

### Podpis zagnieżdżony, wyciągnięcie i usunięcie podpisu

```bash przepis
cp /danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/lib/python3.13/site-packages/setuptools/cli-64.exe app.exe
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh" >/dev/null
osslsigncode sign -pkcs12 cert.p12 -readpass haslo.txt -h sha256 -in app.exe -out p1.exe >/dev/null
osslsigncode sign -nest -pkcs12 cert.p12 -readpass haslo.txt -h sha512 -in p1.exe -out p2.exe >/dev/null
osslsigncode verify -CAfile cert.pem -in p2.exe 2>&1 | grep 'Number of verified signatures'
osslsigncode extract-signature -in p1.exe -out podpis.der >/dev/null && test -s podpis.der && echo podpis-wyciagniety
osslsigncode remove-signature -in p1.exe -out bez.exe >/dev/null
osslsigncode verify -in bez.exe >/dev/null 2>&1 || echo "po usunieciu kod=$?"
# oczekiwane: Number of verified signatures: 2
# oczekiwane: podpis-wyciagniety
# oczekiwane: po usunieciu kod=1
```

`-nest` dokłada podpis obok istniejącego zamiast go zastąpić. `extract-signature` i
`attach-signature` pozwalają podpisać plik w innym miejscu (np. na maszynie z tokenem) i dołączyć
gotowy podpis. Plik po `remove-signature` nie jest identyczny z oryginałem bajt w bajt — zmienia
się suma kontrolna PE.

### Podpis produkcyjny ze znacznikiem czasu

```bash przepis-bez-uruchomienia
# powód: wymaga certyfikatu podpisu kodu firmy (plik .p12 z urzędu) i sieci do serwera TSA
osslsigncode sign -pkcs12 firma.p12 -readpass haslo.txt -n "Aplikacja" -i https://firma.pl \
  -h sha256 -ts http://timestamp.digicert.com -in instalator.exe -out instalator-podpisany.exe
osslsigncode verify -in instalator-podpisany.exe
```

Klucz w tokenie sprzętowym lub HSM: `-pkcs11module /ścieżka/modul.so -pkcs11cert 'pkcs11:…'
-key 'pkcs11:…'` zamiast `-pkcs12`. Certyfikaty EV i OV wydawane od 2023 r. są wyłącznie na
tokenach.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Signature verification: failed` dla własnego certyfikatu | łańcuch sprawdzany względem urzędów publicznych | `-CAfile ca.pem` z własnym CA |
| `No signature found`, kod 1 | plik bez podpisu albo podpis usunięty przez późniejszą obróbkę | podpisz plik ostateczny, po `strip` i `upx` |
| hasło certyfikatu w historii i `ps` | `-pass HASŁO` | `-readpass plik` (600) albo `-readpass -` ze stdin |
| podpis „wygasł” razem z certyfikatem | brak `-ts` | znacznik czasu z TSA |
| `Warning: invalid PE checksum` przy weryfikacji pliku bez podpisu | suma PE nieustawiona przez kompilator | ostrzeżenie; podpis ustawia poprawną sumę |
| SmartScreen dalej ostrzega | nowy certyfikat bez reputacji | certyfikat EV albo czas i liczba pobrań |

## Pliki paczki

- `scripts/certyfikat-testowy.sh` — uruchom w katalogu prób, gdy potrzebujesz samopodpisanego
  certyfikatu podpisu kodu (`cert.pem`, `cert.p12`) i pliku hasła do `-readpass`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `osslsigncode` · danaco-id-0810 · plik `SKILL.md`
