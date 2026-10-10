---
name: readpst
description: "Rozpakowuje archiwa poczty Microsoft Outlook PST i OST do plików EML, mbox, MH albo KMail z zachowaniem drzewa folderów, a kontakty do vCard, kalendarz do iCalendar i LDIF (libpst 0.6.76: readpst, lspst, pst2ldif). Używaj zawsze, gdy klient przysłał plik .pst lub .ost, trzeba przenieść pocztę z Outlooka do Thunderbirda albo innej skrzynki, przeszukać stare archiwum maili, wyciągnąć kontakty lub terminy z kopii Outlooka albo sprawdzić, co zawiera archiwum, zanim się je rozpakuje."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0334
  program: readpst
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.6.76"
---

# readpst

`readpst` z pakietu libpst czyta pliki osobistego magazynu Outlooka (PST 97–2003 i Unicode 2003+,
OST z trybu buforowanego Exchange) bez Outlooka i bez Windows. Pakiet daje też `lspst` (spis
elementów), `pst2ldif` (kontakty jako LDIF), `pst2dii` (eksport dla Summation DII, wymaga pliku TTF)
i `nick2ldif` — te polecenia są aliasami tego programu i opisuje je ten skill.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `readpst` → `/danaco-nexus/danaco-programs/bin/readpst` (pakiet w `dokumenty/readpst/program`) |
| wersja | ReadPST / LibPST v0.6.76 |
| kody wyjścia | 0 sukces; 1 brak pliku, plik nie jest PST albo brak katalogu `-o` |
| próbki | `assets/probka-kontakty-kalendarz.pst` (271 KB: 1 kontakt, 1 termin cykliczny, foldery Outlooka) |
| szybkość | OST 16 MB (4 wiadomości z załącznikami) rozpakowany do EML w 0,03 s |

Kiedy co innego: migracja między dwoma działającymi serwerami IMAP — `imapsync`; przeszukiwanie
rozpakowanej poczty w Maildir — `notmuch`; wysyłka i odczyt skrzynki IMAP — `himalaya`; duplikaty
w rozpakowanym drzewie — `czkawka_cli`.

## Tryby wyjścia (tylko jeden naraz)

| Opcja | Wynik | Zastosowanie |
|---|---|---|
| (brak) | jeden plik mbox na folder w katalogu `-o`, płasko | szybki podgląd |
| `-r` | drzewo folderów, w każdym mbox (`Inbox/mbox`), kontakty, kalendarz | import folderów do Thunderbirda |
| `-u` | jak `-r` plus pliki `.size` i `.type` | tryb Thunderbirda |
| `-S` | każdy element osobno, pliki `1`, `2`… | ręczny przegląd |
| `-e` | każdy mail jako `N.eml` w drzewie folderów | IMAP APPEND, e-discovery, `rg` |
| `-M` | jak `-e`, bez rozszerzeń (MH) | MH |
| `-m` | jak `-e` plus pliki `.msg` | archiwum zgodne z Outlookiem |
| `-k` | format KMail | KMail |

Pozostałe opcje: `-o KATALOG` (musi istnieć), `-8` (treść w UTF-8, gdy jest), `-C zestaw`
(kodowanie elementów bez deklaracji, np. `windows-1250`), `-cv` / `-cl` (kontakty jako vCard albo
lista adresów), `-t eajc` (tylko wybrane typy: e-mail, załączniki, dziennik, kontakty), `-D`
(z elementami usuniętymi), `-b` (bez załączników RTF-Body), `-a LISTA` (tylko załączniki z rozszerzeniami
rozszerzeniami z listy), `-j N` (wątki, na tym serwerze najwyżej 4), `-q` (cicho).

## Przepisy

### Rozpoznanie archiwum przed rozpakowaniem

```bash przepis
cp "$SKILL_DIR/assets/probka-kontakty-kalendarz.pst" archiwum.pst
file archiwum.pst | cut -d, -f1-2
lspst archiwum.pst 2>/dev/null | grep -E '^(Folder|Contact|Appointment)'
# oczekiwane: Microsoft Outlook Personal Storage (>=2003
# oczekiwane: Folder "Contacts"
# oczekiwane: SUMMARY: Test appointment
```

`file` odróżnia PST 97–2003 (ANSI) od Unicode; `lspst` pokazuje foldery i elementy bez zapisu
plików — wygodne do zliczenia, czego się spodziewać po rozpakowaniu.

### Drzewo folderów z kontaktami vCard i kalendarzem

```bash przepis
cp "$SKILL_DIR/assets/probka-kontakty-kalendarz.pst" archiwum.pst
mkdir -p poczta
readpst -r -8 -cv -j 4 -o poczta archiwum.pst > dziennik.txt
grep -c 'items done' dziennik.txt
grep -h '^EMAIL' "poczta/Personal Folders/Contacts/contacts"
grep -h '^RRULE' "poczta/Personal Folders/Calendar/calendar"
# oczekiwane: 3
# oczekiwane: EMAIL:contact1@rjohnson.id.au
# oczekiwane: RRULE:FREQ=WEEKLY;BYDAY=TU
```

Dziennik zawiera wiersze `"Folder" - N items done, M items skipped.` dla każdego folderu —
porównaj je z liczbami w Outlooku klienta. Pominięte elementy (`skipped`) to zwykle typy spoza `-t`
albo elementy, których libpst nie umie odczytać; przy rozbieżności powtórz z `-D` i `-d log.txt`.

### Kontakty jako LDIF do książki adresowej

```bash przepis
cp "$SKILL_DIR/assets/probka-kontakty-kalendarz.pst" archiwum.pst
pst2ldif -b 'o=firma' -c inetOrgPerson archiwum.pst 2>/dev/null > kontakty.ldif
grep -E '^(dn|mail):' kontakty.ldif
# oczekiwane: dn: cn=contact 1, o=firma
# oczekiwane: mail: contact1@rjohnson.id.au
```

### Typowe błędy: brak katalogu wyjścia i plik, który nie jest PST

```bash przepis
cp "$SKILL_DIR/assets/probka-kontakty-kalendarz.pst" archiwum.pst
readpst -q -o nie-ma-katalogu archiwum.pst 2>&1 || echo "kod=$?"
echo "to nie jest PST" > zly.pst
readpst -q -o . zly.pst 2>&1 || echo "kod=$?"
# oczekiwane: Cannot change to output dir nie-ma-katalogu
# oczekiwane: Error opening File
# oczekiwane: kod=1
```

## Poczta do pojedynczych plików EML

```bash
mkdir -p eml && readpst -e -8 -j 4 -q -o eml archiwum.ost
find eml -name '*.eml' | wc -l
```

Sprawdzone na OST Outlooka 2013 (16 MB): powstało drzewo `eml/<nazwa pliku>/Inbox/9.eml`,
`Sent Items/1.eml`; każdy plik ma pełne nagłówki (`Received:`, `From:`, `Subject:` w kodowaniu
RFC 2047) i załączniki w `multipart/mixed`. OST otwiera się tak samo jak PST, o ile nie jest
zaszyfrowany kluczem profilu Exchange.

## Kontrola jakości po rozpakowaniu archiwum klienta

1. **Kompletność** — sumy `items done` z dziennika kontra właściwości folderów w Outlooku;
   różnica powyżej 1% oznacza powtórkę z `-D` i `-d log.txt`.
2. **Polskie znaki** — `grep -rlE 'Ä…|Ĺ‚|Ã³' eml | head`: trafienia to złe kodowanie; ponów z `-8`
   albo `-C windows-1250` (archiwa z Outlooka 2003–2007).
3. **Nagłówki** — `find eml -name '*.eml' -exec grep -L '^From:' {} +` wskazuje pliki do ręcznej oceny.
4. **Załączniki** — kilka wiadomości z załącznikami otwórz modułem `email` Pythona i porównaj
   rozmiary.
5. **Miejsce** — wynik bywa większy niż PST (rozpakowane załączniki, base64 w mbox); sprawdź
   `df -h` i rozpakowuj na `/danaco-nexus`, nigdy do `~` ani `/tmp`.

Wybór formatu: Thunderbird — `-u` albo `-r`; nowa skrzynka IMAP — `-e` i skrypt IMAP APPEND
(`imapsync` przenosi tylko między serwerami); przeszukiwanie — `-e` i `rg` albo `notmuch`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot change to output dir` | katalog `-o` nie istnieje | `mkdir -p` przed uruchomieniem |
| `Error opening File`, kod 1 | plik uszkodzony, nie PST albo zaszyfrowany OST | `file`, kopia z Outlooka przez Eksport do PST |
| krzaki zamiast ogonków | brak deklaracji zestawu znaków | `-8` albo `-C windows-1250` |
| jeden wielki plik `mbox` | tryb domyślny | `-r` (drzewo) albo `-e` (osobne EML) |
| obok wyników pliki z dopiskiem `00000001` | ponowne uruchomienie do tego samego katalogu | zawsze nowy, pusty katalog `-o` |
| kontakty jako mail tekstowy | brak `-cv` | `-cv` |

## Pliki paczki

- `assets/probka-kontakty-kalendarz.pst` — sięgaj po nią do prób składni i kontroli, czy
  `readpst` działa, zanim dotkniesz archiwum klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `readpst` · danaco-id-0334 · plik `SKILL.md`
