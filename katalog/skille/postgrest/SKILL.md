---
name: postgrest
description: "Wystawia REST API wprost ze schematu PostgreSQL (PostgREST 16.4): tabele i widoki jako zasoby z filtrami (?kwota=gt.100), wyborem kolumn (?select=), sortowaniem, stronicowaniem i liczbą wierszy, zapis POST, PATCH i DELETE, funkcje jako /rpc, uprawnienia przez role bazy, tokeny JWT i Row Level Security. Usługa na żądanie per projekt, tylko na 127.0.0.1. Używaj zawsze, gdy zlecenie brzmi: szybkie API do tabel PostgreSQL, backend bez pisania kontrolerów, API dla aplikacji mobilnej lub panelu, każdy użytkownik widzi tylko swoje rekordy, albo gdy PostgREST zwraca 401, 403, 404 dla nowej tabeli lub JWT expired. Jednorazowy odczyt danych to psql --csv, testy API z asercjami hurl, schemat i role przygotowuje psql."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, usługa w tle na 127.0.0.1 na czas pracy projektu; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0192
  program: postgrest
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "16.4"
---

# postgrest

PostgREST 16.4 czyta schemat wskazany w `db-schemas` i wystawia każdą tabelę, widok i funkcję jako zasób HTTP.
Nie ma własnej logiki uprawnień: łączy się jako rola `authenticator` i dla każdego żądania przełącza się na
rolę anonimową (`db-anon-role`) albo rolę z tokenu JWT (`role` w treści tokenu). O tym, co wolno, decydują
`GRANT` i polityki Row Level Security w bazie.

## Kiedy postgrest, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| REST API do tabel i widoków PostgreSQL bez pisania kontrolerów | `postgrest` |
| dostęp per użytkownik (każdy widzi swoje rekordy) | `postgrest` z JWT i Row Level Security |
| jednorazowy eksport danych | `psql --csv` |
| schemat, role, polityki | `psql` |
| testy API z asercjami | `hurl` |
| logika biznesowa, wiele źródeł danych, pliki | aplikacja (FastAPI, Node) przed bazą |

## Uruchomienie

Plik konfiguracji (klucze z `postgrest -e`), potem start w tle i kontrola gotowości przez serwer
administracyjny:

```bash
cat > api.conf <<'KONF'
db-uri = "postgres://authenticator@/sklep?host=/danaco-nexus/danaco-projects/sklep/pg&port=55432"
db-schemas = "api"
db-anon-role = "web_anon"
jwt-secret = "@/danaco-nexus/danaco-projects/sklep/api/jwt-sekret"
server-host = "127.0.0.1"
server-port = 23000
admin-server-port = 23001
KONF
postgrest api.conf > postgrest.log 2>&1 &
curl -s --noproxy '*' http://127.0.0.1:23001/ready
```

| Klucz | Znaczenie |
|---|---|
| `db-uri` | połączenie jako `authenticator`; gniazdo klastra w `host=` (parametr adresu) |
| `db-schemas` | schemat wystawiany jako API (tylko obiekty przeznaczone do publikacji) |
| `db-anon-role` | rola żądań bez tokenu |
| `jwt-secret` | sekret HS256 (co najmniej 32 znaki) albo `@plik` |
| `server-host`, `server-port` | zawsze `127.0.0.1` i port powyżej 20000 |
| `admin-server-port` | `/ready` i `/live` do kontroli i pętli oczekiwania |

## Składnia zapytań

| Żądanie | Znaczenie |
|---|---|
| `GET /faktury?kwota=gt.100` | filtr: `eq`, `neq`, `gt`, `gte`, `lt`, `lte`, `like`, `ilike`, `in.(a,b)`, `is.null` |
| `GET /faktury?select=numer,kwota&order=kwota.desc&limit=10&offset=20` | kolumny, sortowanie, stronicowanie |
| nagłówek `Prefer: count=exact` | liczba wszystkich wierszy w `Content-Range: 0-9/123` |
| `POST /faktury` z JSON | wstawienie (`Prefer: return=representation` zwraca wiersz) |
| `PATCH /faktury?id=eq.5`, `DELETE /faktury?id=eq.5` | zmiana, usunięcie (zawsze z filtrem) |
| `POST /rpc/funkcja` | wywołanie funkcji SQL ze schematu API |
| nagłówek `Authorization: Bearer TOKEN` | rola i `sub` z tokenu JWT |

## Zasady i pułapki

- Rola `authenticator` musi mieć `NOINHERIT LOGIN` i członkostwo w rolach docelowych (`GRANT web_anon, klient
  TO authenticator`); sam `GRANT SELECT` dla roli anonimowej nie wystarczy, jeśli przełączenie ról nie działa.
- `db-anon-role` z szerokimi prawami wystawia bazę bez logowania. Rola anonimowa: tylko to, co publiczne.
- Row Level Security nie chroni przed wpisaniem cudzego właściciela, gdy kolumna jest zapisywalna: nadawaj
  prawa kolumnowe (`GRANT INSERT (tresc)`) i warunek `WITH CHECK`, a właściciela ustawiaj domyślną wartością
  z `request.jwt.claims`.
- Nowa tabela lub widok daje 404, dopóki PostgREST nie przeładuje pamięci schematu:
  `NOTIFY pgrst, 'reload schema'` w bazie albo restart.
- Kody: 401 brak uprawnień roli anonimowej, zły podpis lub wygasły token; 403 brak uprawnień roli z tokenu.
  PostgREST toleruje około 30 s różnicy zegarów przy `exp`.
- Sekret JWT trzymaj w pliku 0600 poza repozytorium (`jwt-secret = "@plik"`); token przekazuj w nagłówku,
  nigdy w adresie.
- To usługa na czas pracy projektu: po zakończeniu zatrzymaj proces (`kill PID`), nie instaluj jej jako
  jednostki systemd bez decyzji właściciela.

## Przepisy

Przepisy zakładają API próbne skryptem `scripts/api-probne.sh` (klaster w katalogu bieżącym, schemat
`assets/schemat-probny.sql`, sekret JWT w `jwt-sekret`, PostgREST w tle) i zatrzymują je pułapką `trap`.

Odczyt z filtrem, wyborem kolumn, sortowaniem i liczbą wierszy; zapis bez tokenu odrzucony:

```bash przepis
sh "$SKILL_DIR/scripts/api-probne.sh" start "$PWD" 17561 17562
trap 'sh "$SKILL_DIR/scripts/api-probne.sh" stop "$PWD"' EXIT
U=http://127.0.0.1:17562
curl -s --noproxy '*' "$U/faktury?kwota=gt.100&select=numer&order=kwota.desc"; echo
curl -s --noproxy '*' -I -H 'Prefer: count=exact' "$U/faktury?limit=1" | grep -i '^content-range'
curl -s --noproxy '*' -o /dev/null -w 'zapis anonimowy: %{http_code}\n' --json '{"numer":"X","kwota":1}' "$U/faktury"
# oczekiwane: [{"numer":"FV/3/2026"}
# oczekiwane: {"numer":"FV/2/2026"}]
# oczekiwane: 0-0/3
# oczekiwane: zapis anonimowy: 401
```

Tokeny JWT i Row Level Security: każdy widzi swoje zgłoszenia, podszycie, zły podpis i wygasły token odrzucone:

```bash przepis
sh "$SKILL_DIR/scripts/api-probne.sh" start "$PWD" 17563 17564
trap 'sh "$SKILL_DIR/scripts/api-probne.sh" stop "$PWD"' EXIT
U=http://127.0.0.1:17564
ANNA=$(python3 "$SKILL_DIR/scripts/jwt-hs256.py" jwt-sekret anna)
curl -s --noproxy '*' -H "Authorization: Bearer $ANNA" "$U/zgloszenia?select=wlasciciel"; echo
curl -s --noproxy '*' -o /dev/null -w 'wlasne: %{http_code}\n' -H "Authorization: Bearer $ANNA" --json '{"tresc":"Nowe"}' "$U/zgloszenia"
curl -s --noproxy '*' -o /dev/null -w 'podszycie: %{http_code}\n' -H "Authorization: Bearer $ANNA" --json '{"tresc":"X","wlasciciel":"jan"}' "$U/zgloszenia"
curl -s --noproxy '*' -o /dev/null -w 'zly podpis: %{http_code}\n' -H "Authorization: Bearer ${ANNA}x" "$U/zgloszenia"
STARY=$(python3 "$SKILL_DIR/scripts/jwt-hs256.py" jwt-sekret anna klient -60)
curl -s --noproxy '*' -H "Authorization: Bearer $STARY" "$U/zgloszenia" | grep -o 'JWT expired'
# oczekiwane: [{"wlasciciel":"anna"}]
# oczekiwane: wlasne: 201
# oczekiwane: podszycie: 403
# oczekiwane: zly podpis: 401
# oczekiwane: JWT expired
```

Nowy widok widoczny dopiero po przeładowaniu pamięci schematu; podgląd wczytanej konfiguracji:

```bash przepis
sh "$SKILL_DIR/scripts/api-probne.sh" start "$PWD" 17565 17566
trap 'sh "$SKILL_DIR/scripts/api-probne.sh" stop "$PWD"' EXIT
U=http://127.0.0.1:17566
psql -X -q -h "$PWD" -p 17565 -U admin -d postgres \
  -c "CREATE VIEW api.duze AS SELECT numer FROM api.faktury WHERE kwota > 100" -c "GRANT SELECT ON api.duze TO web_anon"
curl -s --noproxy '*' -o /dev/null -w 'przed: %{http_code}\n' "$U/duze"
psql -X -q -h "$PWD" -p 17565 -U admin -d postgres -c "NOTIFY pgrst, 'reload schema'"
sleep 1
curl -s --noproxy '*' -o /dev/null -w 'po: %{http_code}\n' "$U/duze"
postgrest --dump-config api.conf | grep -E '^db-schemas'
# oczekiwane: przed: 404
# oczekiwane: po: 200
# oczekiwane: db-schemas = "api"
```

API projektu na czas pracy (ilustracja, wartości ze zlecenia; po pracy `kill`):

```bash
postgrest /danaco-nexus/danaco-projects/sklep/api/api.conf >> /danaco-nexus/danaco-projects/sklep/api/postgrest.log 2>&1 &
echo $! > /danaco-nexus/danaco-projects/sklep/api/postgrest.pid
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/api-probne.sh` | gdy potrzebne jest działające API do próby: `start KATALOG PORT_PG PORT_API`, `stop KATALOG`; serwer administracyjny na `PORT_API+1` |
| `scripts/jwt-hs256.py` | gdy trzeba wystawić token testowy: `jwt-hs256.py PLIK_SEKRETU SUB [ROLA] [SEKUNDY]`, ujemne sekundy dają token wygasły |
| `scripts/klaster-probny.sh` | klaster PostgreSQL używany przez `api-probne.sh`: `start KATALOG PORT`, `stop KATALOG` |
| `assets/schemat-probny.sql` | wzór schematu API: rola `authenticator`, `web_anon`, `klient`, tabela z Row Level Security i prawami kolumnowymi |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `postgrest` · danaco-id-0192 · plik `SKILL.md`
