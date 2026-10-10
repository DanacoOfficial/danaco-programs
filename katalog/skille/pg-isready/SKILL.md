---
name: pg-isready
description: "Sprawdza bez logowania, czy serwer PostgreSQL 18.6 przyjmuje połączenia, i zwraca wynik w kodzie wyjścia: 0 przyjmuje, 1 odrzuca (np. trwa start albo odtwarzanie), 2 brak odpowiedzi, 3 błędne parametry. Używaj zawsze, gdy zlecenie brzmi: czy baza PostgreSQL działa, poczekaj w skrypcie, aż serwer wstanie, sonda dostępności dla monitoringu lub kontenera, sprawdź gniazdo i port klastra projektu. Czy zapytanie faktycznie się wykona (hasło, istnienie bazy), sprawdza psql -c 'SELECT 1', start i stop serwera robi pg_ctl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0173
  program: pg_isready
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_isready

`pg_isready` (PostgreSQL 18.6) nawiązuje połączenie z serwerem tylko na tyle, by poznać jego stan, i od razu
je kończy. Nie wysyła hasła i nie wykonuje zapytań, więc działa także bez poprawnych danych logowania.

## Kiedy pg_isready, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| czy serwer przyjmuje połączenia, pętla oczekiwania w skrypcie, sonda monitoringu | `pg_isready` |
| czy rola, hasło i baza są poprawne | `psql -X -c 'SELECT 1'` |
| czy proces serwera działa dla danego katalogu danych | `pg_ctl status` |
| stan zatrzymanego klastra (czyste zamknięcie, punkt kontrolny) | `pg_controldata` |

## Składnia

```bash
pg_isready -h KATALOG_GNIAZDA -p PORT [-t SEKUNDY] [-q] [-d BAZA] [-U ROLA]
```

| Opcja | Znaczenie |
|---|---|
| `-h`, `-p` | katalog gniazda (albo adres) i port; bez nich `PGHOST`, `PGPORT`, potem `/var/run/postgresql:5432` |
| `-t S` | ile czekać na odpowiedź (domyślnie 3 s; 0 — bez limitu) |
| `-q` | bez komunikatu, tylko kod wyjścia |
| `-d`, `-U` | baza i rola w pakiecie startowym — nie są weryfikowane |

## Zasady i pułapki

- Kod 0 nie oznacza, że baza istnieje ani że rola się zaloguje — program nie loguje się. Po `pg_isready` w
  skrypcie i tak sprawdź `psql -c 'SELECT 1'`, jeśli dalszy krok tego wymaga.
- Kod 1 (`rejecting connections`) pojawia się w trakcie startu, odtwarzania lub zamykania; w pętli oczekiwania
  traktuj go jak „jeszcze nie”.
- Bez `-h` i `-p` sprawdza domyślne gniazdo usług serwera, a nie klaster projektu — wynik będzie mylący.
- W pętli zawsze ogranicz łączny czas oczekiwania; inaczej skrypt zawiśnie, gdy serwer nie wstanie.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` w katalogu bieżącym (gniazdo w tym
katalogu, bez TCP, superużytkownik `admin`) i zatrzymują go pułapką `trap` także po błędzie.

Kody wyjścia przy działającym i zatrzymanym serwerze:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17145
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD" 2>/dev/null || true' EXIT
pg_isready -h "$PWD" -p 17145
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"
pg_isready -h "$PWD" -p 17145 -t 2 || echo "po zatrzymaniu: kod $?"
# oczekiwane: accepting connections
# oczekiwane: no response
# oczekiwane: po zatrzymaniu: kod 2
```

Kod 0 mimo nieistniejącej roli i bazy — logowanie sprawdza dopiero `psql`:

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD" 17146
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD"' EXIT
pg_isready -q -h "$PWD" -p 17146 -U nie_ma_roli -d nie_ma_bazy && echo "pg_isready: kod 0"
{ psql -X -h "$PWD" -p 17146 -U nie_ma_roli -d postgres -c 'SELECT 1' 2>&1 || true; } | grep -o 'role "nie_ma_roli" does not exist'
# oczekiwane: pg_isready: kod 0
# oczekiwane: role "nie_ma_roli" does not exist
```

Oczekiwanie w skrypcie na serwer uruchomiony bez `-w`, z limitem czasu:

```bash przepis
initdb -D dane -U admin -A trust > initdb.log 2>&1
trap 'pg_ctl -D dane -m fast stop > /dev/null 2>&1 || true' EXIT
pg_ctl -D dane -l serwer.log -o "-p 17147 -k $PWD -h ''" -W start > /dev/null
for proba in $(seq 1 30); do
  pg_isready -q -h "$PWD" -p 17147 -t 1 && break
  sleep 0.5
done
pg_isready -h "$PWD" -p 17147 && echo "gotowy po probie $proba"
# oczekiwane: accepting connections
# oczekiwane: gotowy po probie
```

Klaster projektu (ilustracja, wartości ze zlecenia):

```bash
pg_isready -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -t 5
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy potrzebny jest własny serwer do próby: `start KATALOG PORT [OPCJE_INITDB]`, `stop KATALOG`; ścieżka katalogu do 85 znaków, bo gniazdo ma limit 107 bajtów |

Start i stop serwera: skill `pg-ctl`; zapytania kontrolne: skill `psql`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-isready` · danaco-id-0173 · plik `SKILL.md`
