---
name: cbor2
description: "Dekoduje, waliduje i wypisuje jako JSON dane binarne CBOR (RFC 8949) poleceniem cbor2 z biblioteki cbor2 6.1.4: pliki, stdin, wejście w Base64 (-d), sekwencje sklejonych obiektów (-s), sortowanie kluczy, pomijanie znaczników; kodowanie do CBOR biblioteką Pythona tego samego środowiska. Używaj zawsze, gdy trzeba podejrzeć albo sprawdzić plik lub wiadomość CBOR (IoT, WebAuthn, COSE, CWT, pamięć podręczna), zdekodować CBOR zapisany w Base64 albo zapisać dane w CBOR z zachowaniem bajtów, Decimal i dat ze strefą. Dalsze przekształcanie wyniku JSON robi jq."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0110
  program: cbor2
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "6.1.4"
---

# cbor2

Polecenie `cbor2` to interfejs `cbor2.tool` biblioteki cbor2: tylko dekoduje i wypisuje JSON.
Kodowanie do CBOR wykonuje biblioteka w Pythonie tego samego środowiska.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cbor2` → `/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/cbor2` |
| biblioteka | cbor2 6.1.4, Python 3.13 środowiska `narzedzia` |
| Python z biblioteką | `/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python` (systemowy `python3` jej nie ma) |
| opcje | `-p` wcięcia, `-k` sortowanie kluczy, `-s` sekwencja, `-d` wejście Base64, `-i TAGI` pomiń znaczniki, `-o PLIK` zapis |
| kody wyjścia | 0 poprawne dane; 1 błąd dekodowania (ślad stosu `CBORDecodeEOF`, `CBORDecodeError`); 2 zła opcja |

Brak `--version`; wersję podaje `pip show` środowiska albo tabela wyżej.

Kiedy co innego: dalsza obróbka wyniku — `jq`; zwykły Base64 bez CBOR — `base64 -d`; nieznany format
binarny — najpierw `filetype` albo `file`.

## Przepisy

### Podgląd CBOR z Base64 i z pliku

```bash przepis
echo oWFhAQ== | cbor2 -d -
N=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python
$N -c 'import cbor2,sys; sys.stdout.buffer.write(cbor2.dumps({"b":[1,2],"a":"Łódź"}))' > d.cbor
cbor2 -k d.cbor
# oczekiwane: {"a": 1}
# oczekiwane: {"a": "Łódź", "b": [1, 2]}
```

`-` oznacza stdin. Wyjście jest w ASCII z sekwencjami `\u`; czytelny tekst daje `jq .`.

### Sekwencja obiektów: bez `-s` reszta pliku ginie bez błędu

```bash przepis
N=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python
$N -c 'import cbor2,sys; sys.stdout.buffer.write(cbor2.dumps(1)+cbor2.dumps(2)+cbor2.dumps(3))' > s.cbor
cbor2 s.cbor | wc -l
cbor2 -s s.cbor | tr '\n' ' '
# oczekiwane: 1
# oczekiwane: 1 2 3
```

Strumienie z kontroli IoT i logi CBOR to zwykle sekwencje — zawsze porównaj liczbę obiektów z `-s`.

### Walidacja: uszkodzone dane i znaczniki

```bash przepis
printf '\xa1\x61' > zly.cbor
cbor2 zly.cbor 2>/dev/null || echo "kod=$? — uszkodzony CBOR"
N=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python
$N -c 'import cbor2,sys; sys.stdout.buffer.write(cbor2.dumps(cbor2.CBORTag(1234,"x")))' > t.cbor
cbor2 t.cbor
cbor2 -i 1234 t.cbor
# oczekiwane: kod=1 — uszkodzony CBOR
# oczekiwane: {"CBORTag:1234": "x"}
# oczekiwane: "x"
```

### Zapis CBOR w Pythonie z kontrolą round-trip

```bash przepis
N=/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python
$N - <<'EOF'
import cbor2, datetime, decimal
x = {"kwota": decimal.Decimal("12.10"), "plik": b"\x00\x01", "czas": datetime.datetime(2026, 10, 10, tzinfo=datetime.timezone.utc)}
print("round-trip", cbor2.loads(cbor2.dumps(x)) == x)
try:
    cbor2.dumps(datetime.datetime(2026, 1, 1))
except cbor2.CBOREncodeError as e:
    print("błąd:", e)
print(len(cbor2.dumps(1.5)), len(cbor2.dumps(1.5, canonical=True)))
EOF
# oczekiwane: round-trip True
# oczekiwane: błąd: naive datetime encountered
# oczekiwane: 9 3
```

CBOR wybieraj dla typów (bajty, `Decimal` z zerem na końcu, `set`, daty ze strefą), nie dla rozmiaru:
po kompresji gzip różnica wobec JSON jest niewielka. Data bez strefy wymaga `timezone=` w `dumps`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wypisany jeden obiekt, plik jest dłuższy | sekwencja czytana bez `-s` | `cbor2 -s` |
| bajty w JSON jako `"\u0000\u0001"` | JSON nie ma typu bajtów, narzędzie zamienia je na napis | analizę bajtów rób w Pythonie (`cbor2.loads`) |
| `Decimal` i daty jako napisy | to samo — utrata typu w JSON | porównania typów tylko w Pythonie |
| `{"CBORTag:NNN": …}` | nieznany znacznik | `-i NNN`, gdy znacznik nie niesie znaczenia |
| ślad stosu `CBORDecodeEOF` | obcięte dane albo Base64 bez `-d` | sprawdź źródło, dodaj `-d` |
| `naive datetime encountered` | `datetime` bez strefy | `tzinfo=` albo `dumps(..., timezone=...)` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cbor2` · danaco-id-0110 · plik `SKILL.md`
