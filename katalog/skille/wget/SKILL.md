---
name: wget
description: "Pobiera pliki przez HTTP(S) i FTP bez interakcji (GNU Wget 1.25): -O plik albo -P katalog docelowy, -c wznawianie przerwanego pobrania, --tries i --timeout ponawianie, --spider sprawdzenie bez pobierania, -i lista adresów, -m -np -k -p lustro strony lub dokumentacji; czytelne kody wyjścia (4 sieć, 8 błąd serwera). Używaj przy pobieraniu dużego pliku ze wznawianiem, kopii lokalnej strony albo katalogu dokumentacji, pobraniu listy adresów i sprawdzeniu, czy adres istnieje. Żądania API z nagłówkami i JSON wykonuje curl, wiele dużych plików równolegle aria2c, synchronizację FTP lftp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0364
  program: wget
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.25.0"
---

# wget

GNU Wget 1.25.0 pobiera pliki i całe drzewa stron. Komunikaty są po polsku (`LANG=pl_PL.UTF-8`).

## Kiedy użyć, a kiedy innego programu

- Pobranie pliku ze wznawianiem i ponawianiem, lustro strony, lista adresów: `wget`.
- API (nagłówki, POST, JSON, kody HTTP w skrypcie): `curl`.
- Wiele dużych plików naraz, kilka połączeń na plik, torrent: `aria2c`.
- Lustro katalogu FTP/SFTP w obie strony: `lftp mirror`; chmury: `rclone`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-O PLIK` / `-P KATALOG` | nazwa pliku wyniku / katalog docelowy |
| `-q`, `-nv` | cicho / zwięźle |
| `-c` | wznów przerwane pobranie (pełny plik — kod 0 bez pobierania) |
| `--tries=3 --timeout=30` | ponawianie i limit czasu |
| `--spider` | sprawdź adres bez pobierania |
| `-i LISTA` | adresy z pliku |
| `-m -np -k -p -l 3 --wait=1` | lustro: rekursja bez wyjścia wyżej, linki lokalne, zasoby strony, głębokość, odstęp |
| `-S` | nagłówki odpowiedzi (na stderr) |

## Kody wyjścia

0 sukces, 4 błąd sieci lub DNS, 5 błąd TLS, 6 uwierzytelnienie, 8 odpowiedź błędu serwera (404, 500).

## Pułapki

- **Bez `-O`/`-P` zapis w bieżącym katalogu**, a powtórzenie tworzy `plik.1`, `plik.2` — podawaj cel.
- **`-m` bez `-np`, `-l` i `--wait`** potrafi pobrać pół serwisu i obciążyć cudzy serwer.
- **`-O` z wieloma adresami** skleja wszystko w jeden plik.
- **Weryfikuj pobrane wydania** sumą od wydawcy: `sha256sum -c --ignore-missing SHA256SUMS`.
- W piaskownicy agenta Nexusa sieć idzie przez pośrednika HTTP(S) — FTP tam nie działa.

## Przepisy

Przepisy uruchamiają własny serwer testowy na `127.0.0.1` i zatrzymują go po PID.

### Pobranie do wskazanego pliku i katalogu

```bash przepis
mkdir www && seq 1 1000 > www/plik.txt
python3 -m http.server 18741 --bind 127.0.0.1 --directory www >/dev/null 2>&1 & S=$!
for i in $(seq 50); do wget -q --spider http://127.0.0.1:18741/plik.txt && break; sleep 0.1; done
wget -q -O w.txt http://127.0.0.1:18741/plik.txt && wc -l < w.txt
wget -q -P pobrane http://127.0.0.1:18741/plik.txt && ls pobrane
kill "$S"
# oczekiwane: 1000
# oczekiwane: plik.txt
```

### Wznowienie przerwanego pobrania

```bash przepis
mkdir www && seq 1 5000 > www/duzy.txt && head -c 300 www/duzy.txt > duzy.txt
python3 -m http.server 18742 --bind 127.0.0.1 --directory www >/dev/null 2>&1 & S=$!
for i in $(seq 50); do wget -q --spider http://127.0.0.1:18742/duzy.txt && break; sleep 0.1; done
wget -q -c -O duzy.txt http://127.0.0.1:18742/duzy.txt
cmp duzy.txt www/duzy.txt && echo wznowione-kompletne
kill "$S"
# oczekiwane: wznowione-kompletne
```

### Kody wyjścia: brak strony i brak domeny

```bash przepis
mkdir www
python3 -m http.server 18749 --bind 127.0.0.1 --directory www >/dev/null 2>&1 & S=$!
trap 'kill "$S" 2>/dev/null || true' EXIT
for i in $(seq 50); do wget -q -O /dev/null http://127.0.0.1:18749/ && break; sleep 0.1; done
wget -q --spider http://127.0.0.1:18749/brak || echo "brak-strony=$?"
wget -q --tries=1 -O x http://nieistnieje.invalid/ || echo "brak-domeny=$?"
# oczekiwane: brak-strony=8
# oczekiwane: brak-domeny=4
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wget` · danaco-id-0364 · plik `SKILL.md`
