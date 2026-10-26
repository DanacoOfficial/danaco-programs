---
skill: linkinator
danaco-id: danaco-id-1090
program: linkinator
plik: references/raport-i-ci.md
temat: "Raport zepsutych linków dla klienta, kontrola w CI i łańcuch kontroli przed publikacją"
---

# Raport i CI

## Kiedy czytać ten plik

Gdy wynik ma trafić do klienta, do potoku albo do dalszej analizy.

## Raport dla klienta

1. `scripts/raport-linkow.sh LOKALIZACJA` zapisuje `linkinator-wynik.json` i drukuje podział po stronach.
2. Do listy dla człowieka wybierz unikalne pary strona i adres z tekstem kotwicy: `jq -r '.links[]|select(.state=="BROKEN")|"\(.parent)\t\(.displayText // "-")\t\(.url)\t\(.status)"' linkinator-wynik.json | sort -u`. Tekst kotwicy mówi klientowi, który napis na stronie prowadzi donikąd.
3. W podsumowaniu rozdziel: zepsute własne linki (do naprawy), zewnętrzne odpowiedzi blokujące boty (do oceny), przekierowania (do uporządkowania).
4. Dla arkusza użyj `--format csv`; wczytanie do `duckdb` albo arkusza daje filtrowanie po statusie.

## Kontrola w CI

```bash
linkinator dist --recurse --skip "twitter.com|linkedin.com" --status-code "429:warn"
echo "kod=$?"   # 0 czysto, 1 są zepsute linki
```

Kod czytaj zaraz po poleceniu. W potoku `set -o pipefail`. Konfigurację stałą trzymaj w `linkinator.config.json` w repozytorium, a wyjątki (adresy celowo niedostępne) w `skip` z komentarzem w opisie zmiany.

## Interpretacja statusów

| Status | Znaczenie | Działanie |
|---|---|---|
| 404 | zasobu nie ma | napraw link albo dodaj stronę |
| 403, 429 | serwer blokuje bota albo ogranicza tempo | sprawdź ręcznie, `--status-code`, `--retry` |
| 5xx | błąd serwera docelowego | `--retry-errors`, powtórz później |
| 301, 302 | przekierowanie | zaktualizuj link do adresu docelowego |
| 0 | błąd DNS lub połączenia | domena nie istnieje albo brak sieci |
| 200 przy stanie `BROKEN` | nieistniejąca kotwica | popraw `#id` albo dodaj `id` w docelowej stronie |

## Łańcuch kontroli przed publikacją

Budowa strony → `vnu` (poprawność HTML) → `linkinator dist --recurse --check-fragments --check-css` (linki) → `pa11y` (dostępność) → `lighthouse` (wydajność i SEO) → publikacja. Linkinator jest tanią kontrolą i warto uruchamiać go po każdej zmianie struktury adresów.

## Sprzątanie

Pliki `linkinator-wynik.json` i `linkinator-bledy.txt` to wyniki robocze: w repozytorium dopisz do `.gitignore`, raport dla klienta zapisz osobno.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `linkinator` · danaco-id-1090 · plik `references/raport-i-ci.md`
