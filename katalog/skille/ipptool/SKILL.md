---
name: ipptool
description: "ipptool (CUPS 2.4.16) rozmawia z drukarką sieciową protokołem IPP i IPP Everywhere bez serwera CUPS: odczyt atrybutów (stan, papier w podajniku, formaty, dwustronność), druk PDF z atrybutami zadania (Print-Job), lista i anulowanie zadań, kontrola zgodności ipp-everywhere.test; testy w plikach .test ze zmiennymi -d. Używaj zawsze, gdy pada: sprawdź, co obsługuje drukarka, wydrukuj PDF na drukarce sieciowej bez sterownika, drukarka nie drukuje A4 lub dwustronnie, diagnoza drukarki IPP, przygotuj polecenia druku dla klienta. Druk przez kolejkę serwera CUPS to lp, skanowanie scanimage."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0406
  program: ipptool
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "2.4.16 (cups-ipp-utils)"
---

# ipptool

`ipptool` wysyła do drukarki żądania IPP opisane w plikach `.test` i sprawdza odpowiedzi. Drukarki
z ostatniej dekady (IPP Everywhere, AirPrint) przyjmują PDF bezpośrednio po HTTP, więc do druku i
diagnozy nie trzeba ani sterownika, ani serwera CUPS.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ipptool` → `/usr/bin/ipptool` (pakiet `cups-ipp-utils` 2.4.16) |
| gotowe testy | `/usr/share/cups/ipptool/*.test` — podawane samą nazwą |
| drukarki | w centrum danych brak drukarek; próby na wirtualnej `ippeveprinter` (`scripts/drukarka-wirtualna.sh`) |
| czas | odczyt atrybutów 0,01 s; zadanie na drukarce wirtualnej trwa ok. 10 s |

Kiedy co innego: kolejka zdalnego serwera CUPS — `lp`; skanowanie — `scanimage`, `airscan-discover`;
przygotowanie PDF do druku (spady, CMYK, PDF/X) — `gs`, `danaco-preflight`, `verapdf`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-t` | raport testów `[PASS]`/`[FAIL]`; `-tv` dodaje wszystkie atrybuty odpowiedzi |
| `-q` | bez wyjścia, tylko kod (0 = wszystkie testy przeszły) |
| `-f PLIK` | plik dokumentu dla `$filename` |
| `-d nazwa=wartość` | zmienna w pliku testu (`$nazwa`) |
| `-R` | ponawia test po `server-error-busy` (drukarka zajęta) |
| `-T s` | limit czasu połączenia |
| `-E`, `-S` | TLS przez upgrade, HTTPS (`ipps://`) |
| `-4`, `-6` | wymuszenie IPv4, IPv6 |
| `-X`, `-P plik.plist` | wynik jako plist XML |

## Kolejność pracy z prawdziwą drukarką

1. Atrybuty: `ipptool -tv ipp://ADRES/ipp/print get-printer-attributes.test` — stan, `media-ready`,
   `document-format-supported`, `sides-supported` (`references/atrybuty-i-testy.md`).
2. Druk: `ipptool -tv -f plik.pdf -d …` z `assets/druk-a4-dwustronnie.test`.
3. Kontrola: `job-id` w odpowiedzi, `status-message` bez `Unsupported`, brak grupy
   `unsupported-attributes`; stan zadania — `get-jobs.test`.

## Przepisy

Każdy przepis uruchamia własną drukarkę wirtualną na wolnym porcie i zatrzymuje ją na końcu.

### Co drukarka obsługuje — papier w podajniku różni się od obsługiwanego

```bash przepis
U=$(sh "$SKILL_DIR/scripts/drukarka-wirtualna.sh" start drukarka)
trap 'sh "$SKILL_DIR/scripts/drukarka-wirtualna.sh" stop drukarka' EXIT
ipptool -tv "$U" get-printer-attributes.test | grep -E '^\s+(printer-state|media-ready|sides-supported) '
ipptool -t "$U" get-printer-attributes.test | tail -1
# oczekiwane: printer-state (enum) = idle
# oczekiwane: media-ready (1setOf keyword) = na_letter_8.5x11in
# oczekiwane: two-sided-long-edge
# oczekiwane: [PASS]
```

`media-ready` pokazuje Letter, choć drukarka zna A4 — polski dokument trzeba wtedy wysłać z
`media iso_a4_210x297mm` albo zmienić papier.

### Druk PDF A4 dwustronnie w dwóch kopiach

```bash przepis
printf '%%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj 3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]>>endobj\ntrailer<</Root 1 0 R>>\n%%%%EOF\n' > oferta.pdf
U=$(sh "$SKILL_DIR/scripts/drukarka-wirtualna.sh" start drukarka)
trap 'sh "$SKILL_DIR/scripts/drukarka-wirtualna.sh" stop drukarka' EXIT
ipptool -tv -f oferta.pdf -d job=oferta -d copies=2 -d sides=two-sided-long-edge \
  -d media=iso_a4_210x297mm "$U" "$SKILL_DIR/assets/druk-a4-dwustronnie.test" | grep -E 'PASS|FAIL|job-id '
ls drukarka/spool
# oczekiwane: [PASS]
# oczekiwane: job-id (integer) = 1
# oczekiwane: 1-oferta.pdf
```

### [PASS] mimo nieobsługiwanego papieru

```bash przepis
printf '%%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj 3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 842 1191]>>endobj\ntrailer<</Root 1 0 R>>\n%%%%EOF\n' > plakat.pdf
U=$(sh "$SKILL_DIR/scripts/drukarka-wirtualna.sh" start drukarka)
trap 'sh "$SKILL_DIR/scripts/drukarka-wirtualna.sh" stop drukarka' EXIT
ipptool -tv -f plakat.pdf -d job=plakat -d copies=1 -d sides=one-sided \
  -d media=iso_a3_297x420mm "$U" "$SKILL_DIR/assets/druk-a4-dwustronnie.test" | grep -E 'PASS|FAIL|status-message'
# oczekiwane: [PASS]
# oczekiwane: Unsupported media keyword value.
```

Zadanie przyjęto, ale wydruk pójdzie na papierze domyślnym. W kontroli automatycznej usuń z testu
wiersz `STATUS successful-ok-ignored-or-substituted-attributes` — wtedy taki przypadek da `[FAIL]`.

### Drukarka zajęta: server-error-busy i ponowienie -R

```bash przepis
printf '%%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj 3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]>>endobj\ntrailer<</Root 1 0 R>>\n%%%%EOF\n' > a.pdf
U=$(sh "$SKILL_DIR/scripts/drukarka-wirtualna.sh" start drukarka)
trap 'sh "$SKILL_DIR/scripts/drukarka-wirtualna.sh" stop drukarka' EXIT
T="$SKILL_DIR/assets/druk-a4-dwustronnie.test"; V="-d job=a -d copies=1 -d sides=one-sided -d media=iso_a4_210x297mm"
ipptool -q -f a.pdf $V "$U" "$T"
ipptool -tv -f a.pdf $V "$U" "$T" | grep -o 'Currently printing another job' | head -1 || true
ipptool -R -t -f a.pdf $V "$U" "$T" | tail -1
# oczekiwane: Currently printing another job
# oczekiwane: [PASS]
# limit: 120
```

Proste drukarki nie mają kolejki: drugie zadanie w trakcie pierwszego dostaje `server-error-busy`.
`-R` ponawia aż do przyjęcia; serwer CUPS (`lp`) kolejkuje zadania sam.

### Prawdziwa drukarka klienta

```bash przepis-bez-uruchomienia
# powód: w sieci serwera nie ma drukarek; adres pochodzi z panelu urządzenia klienta
URI=ipps://192.168.1.40/ipp/print
ipptool -tv "$URI" get-printer-attributes.test | grep -E '^\s+(printer-state|printer-state-reasons|media-ready|document-format-supported) '
ipptool -tv -f umowa.pdf -d job=umowa -d copies=1 -d sides=two-sided-long-edge -d media=iso_a4_210x297mm "$URI" druk-a4-dwustronnie.test
ipptool -tv -d which-jobs=completed "$URI" get-jobs.test
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `[PASS]`, a wydruk na Letter lub jednostronny | atrybut podstawiony | `status-message`, grupa `unsupported-attributes` |
| `Unable to connect to "…"` | adres nieosiągalny z serwera (brak VPN) albo drukarka wyłączona | ping i port 631 z sieci klienta |
| `client-error-not-found` | adres CUPS (`/printers/X`) zamiast `/ipp/print` albo odwrotnie | adres z panelu drukarki |
| `client-error-document-format-not-supported` | drukarka bez PDF | sprawdź `document-format-supported`; raster przez CUPS klienta |
| `server-error-busy` | drukarka bez kolejki drukuje | `-R` |
| `ippeveprinter` kończy się asercją Avahi | brak `-r off` | skrypt paczki ustawia `-r off -n localhost` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/drukarka-wirtualna.sh` | do każdej próby na serwerze: start i stop drukarki IPP Everywhere na wolnym porcie |
| `assets/druk-a4-dwustronnie.test` | do druku z atrybutami (`media`, `sides`, `copies`, `job`) przez zmienne `-d` |
| `references/atrybuty-i-testy.md` | przy interpretacji atrybutów, doborze gotowego testu CUPS i kodów statusu IPP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ipptool` · danaco-id-0406 · plik `SKILL.md`
