---
name: lp
description: "lp (klient CUPS 2.4.16) wysyła PDF, tekst i obrazy do kolejki drukarki na serwerze CUPS: -h serwer:631 i -d kolejka, kopie -n, dwustronność i papier przez -o sides= i -o media=, zakres stron -P, wstrzymanie -H, tytuł -t; zwraca identyfikator zadania. Używaj, gdy pada: wydrukuj PDF przez serwer wydruku, wydruk dwustronny albo kilka kopii, druk wybranych stron, polecenie druku dla klienta z CUPS, błąd No default destination albo The printer or class does not exist. Na danaco-nexus nie ma lokalnego cupsd; drukarka sieciowa bez CUPS to ipptool, skanowanie scanimage."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wyłącznie ze zdalnym serwerem CUPS (-h); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0414
  program: lp
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "2.4.16 (cups-client)"
---

# lp

`lp` nie rozmawia z drukarką, tylko z serwerem CUPS, który prowadzi kolejki, konwertuje plik do
formatu drukarki i ponawia zadania. Dlatego wymaga działającego `cupsd` — u klienta albo na
serwerze wydruku — i nazwy kolejki.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lp` → `/usr/bin/lp` (pakiet `cups-client` 2.4.16) |
| lokalny CUPS | brak (`lpstat -r` → `scheduler is not running`); brak `/etc/cups/client.conf` |
| serwer CUPS | podawany `-h serwer:631` albo zmienną `CUPS_SERVER` |
| kody wyjścia | 0 zadanie przyjęte (wypisuje `request id is Kolejka-12`), 1 każdy błąd |

Kiedy co innego: drukarka sieciowa IPP Everywhere bez serwera CUPS i diagnoza jej atrybutów —
`ipptool`; skanowanie — `scanimage`; przygotowanie PDF do druku — `gs`, `danaco-preflight`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-h serwer[:port]` | serwer CUPS (domyślnie port 631) |
| `-d KOLEJKA` | kolejka; bez niej domyślna kolejka serwera |
| `-n N` | liczba kopii (1 lub więcej) |
| `-o media=A4` | papier (`A4`, `iso_a4_210x297mm`, `Letter`) |
| `-o sides=two-sided-long-edge` | dwustronnie jak książka; `two-sided-short-edge` jak notes; `one-sided` |
| `-o fit-to-page`, `-o number-up=2` | dopasowanie do strony, kilka stron na arkuszu |
| `-o print-quality=3\|4\|5` | szkic, normalna, najlepsza |
| `-P 1-3,7` | zakres stron |
| `-t TYTUŁ` | nazwa zadania w kolejce |
| `-H hold`, `-H 22:00` | wstrzymanie, druk o godzinie UTC |
| `-q 1..100` | priorytet |
| `-E`, `-U konto` | szyfrowanie połączenia, konto do uwierzytelnienia |
| `-i ID` | zmiana opcji istniejącego zadania |

Opcje obsługiwane przez konkretną kolejkę: `lpoptions -h serwer:631 -d Kolejka -l`.
Stan kolejek i zadań: `lpstat -h serwer:631 -p` i `lpstat -h serwer:631 -o`.

## Przepisy

### Brak kolejki i brak serwera: dwa różne komunikaty

```bash przepis
printf 'tekst\n' > t.txt
lp t.txt 2>&1 && k=0 || k=$?; echo "kod=$k"
lp -h 127.0.0.1:1 -d Biuro t.txt 2>&1 || true
# oczekiwane: No default destination.
# oczekiwane: kod=1
# oczekiwane: The printer or class does not exist.
```

`No default destination` — nie podano `-d`, a serwer nie ma domyślnej kolejki (albo serwera brak).
`The printer or class does not exist` — zła nazwa kolejki, serwer nieosiągalny albo adres wskazuje
drukarkę zamiast serwera CUPS. Komunikat nie rozróżnia tych przyczyn — sprawdź
`lpstat -h serwer:631 -p`.

### Walidacja opcji przed połączeniem

```bash przepis
printf 'tekst\n' > t.txt
lp -n 0 t.txt 2>&1 || true
lp -q 200 t.txt 2>&1 || true
lp -X t.txt 2>&1 | head -1 || true
# oczekiwane: copies must be 1 or more.
# oczekiwane: priority must be between 1 and 100.
# oczekiwane: unknown option "X".
```

Liczbę kopii, priorytet i znane opcje `lp` sprawdza sam; wartości `-o` (papier, dupleks) ocenia
dopiero serwer CUPS i drukarka.

### Lokalny scheduler nie działa — serwer zawsze jawnie

```bash przepis
lpstat -r
CUPS_SERVER=127.0.0.1:1 lp -d Biuro /etc/hostname 2>&1 || true
# oczekiwane: scheduler is not running
# oczekiwane: The printer or class does not exist.
```

`CUPS_SERVER` działa jak `-h` dla wszystkich poleceń CUPS w danej powłoce (`lp`, `lpstat`, `lpoptions`).

### Wydruk przez serwer CUPS klienta

```bash przepis-bez-uruchomienia
# powód: na danaco-nexus nie ma serwera CUPS ani drukarek; adres i kolejka pochodzą od klienta
lpstat -h druk.biuro.lan:631 -p                       # nazwy kolejek i ich stan
lpoptions -h druk.biuro.lan:631 -d Biuro -l           # papier, dupleks, jakość tej kolejki
lp -h druk.biuro.lan:631 -d Biuro -n 2 -o media=A4 -o sides=two-sided-long-edge -t "Umowa 12/2026" umowa.pdf
lpstat -h druk.biuro.lan:631 -o                       # zadanie w kolejce; zniknięcie = wydrukowane albo anulowane
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No default destination.` | brak `-d` i domyślnej kolejki | `-d Kolejka` |
| `The printer or class does not exist.` | zła kolejka, brak serwera albo cel to drukarka, nie CUPS | `lpstat -h … -p`; drukarka bez CUPS — `ipptool` |
| `request id is …`, a nic nie wychodzi | zadanie przyjęte, drukarka stoi | `lpstat -h … -p -o`, stan w panelu drukarki |
| wydruk jednostronny | kolejka bez dupleksu albo inna nazwa opcji | `lpoptions -l`, opcja `Duplex=DuplexNoTumble` w kolejkach PPD |
| polecenie wisi | serwer nieosiągalny (zapora, VPN) | `timeout 30 lp …`, sprawdź port 631 |
| tekst drukowany czcionką o stałej szerokości bez polskich znaków | serwer CUPS bez filtra tekstu UTF-8 | najpierw PDF (`pandoc`, `typst`), potem `lp` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lp` · danaco-id-0414 · plik `SKILL.md`
