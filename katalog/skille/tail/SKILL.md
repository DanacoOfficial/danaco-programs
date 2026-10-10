---
name: tail
description: "Wypisuje koniec pliku albo strumienia, wszystko od wiersza N (tail -n +2 zdejmuje nagłówek CSV) i śledzi dopisywane wiersze logu (-f, -F także po rotacji) — uutils coreutils 0.10 na danaco-nexus. Sięgaj po ten skill, gdy trzeba zobaczyć ostatnie wpisy logu aplikacji, pominąć nagłówek pliku w potoku, obserwować log na żywo podczas testu albo wdrożenia, czy wyciąć ostatnie bajty pliku. Pamiętaj o timeout przy -f, bo polecenie samo się nie kończy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0223
  program: tail
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# tail

`tail` wypisuje końcówkę plików (domyślnie 10 wierszy) albo śledzi ich przyrost. Na serwerze to
uutils coreutils 0.10.0 (`/usr/lib/cargo/bin/coreutils/tail`); wersja GNU: `gnutail`.

## Kiedy `tail`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| ostatnie wpisy logu, plik bez nagłówka | `tail` |
| początek pliku | `head` |
| najnowsze wpisy na górze | `tail -n 1000 log \| tac` |
| przegląd i filtrowanie dużego logu | `lnav`; dziennik systemd — `journalctl -n`, `-f` |

## Najczęstsze wywołania

```bash
tail -n 100 aplikacja.log            # ostatnie 100 wierszy
tail -n +2 dane.csv                  # od 2. wiersza do końca, czyli bez nagłówka
timeout 60 tail -F aplikacja.log     # śledzenie przez minutę, także po rotacji logu
tail -c 200 plik.bin | od -c         # ostatnie bajty (np. czy plik kończy się \n)
```

## Pułapki

- `-n +2` oznacza „od drugiego wiersza”, a `-n 2` — „dwa ostatnie”. Pomyłka znaku daje zupełnie
  inny wynik bez żadnego błędu.
- `-f` i `-F` nie kończą się same. W poleceniu agenta zawsze `timeout N tail -F …`; `timeout`
  kończy się kodem 124, więc w skrypcie z `set -e` dopisz `|| true`.
- `-f` śledzi deskryptor, czyli po rotacji logu (`log` → `log.1`) czyta stary plik. Przy logach
  rotowanych używaj `-F` (śledzi nazwę i otwiera nowy plik).
- Przy kilku plikach wypisuje nagłówki `==> plik <==`; dodaj `-q`, gdy wynik ma być czystymi danymi.

## Przepisy

```bash przepis
printf 'id;kwota\n1;10\n2;20\n' > dane.csv
tail -n +2 dane.csv | paste -sd' '
# oczekiwane: 1;10 2;20
```

```bash przepis
seq 1 100 > log.txt
tail -n 3 log.txt | paste -sd,
# oczekiwane: 98,99,100
```

```bash przepis
printf 'start\n' > app.log
( sleep 1; echo nowy-wpis >> app.log ) &
timeout 3 tail -F app.log > widok.txt || true
wait
cat widok.txt
# oczekiwane: nowy-wpis
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tail` · danaco-id-0223 · plik `SKILL.md`
