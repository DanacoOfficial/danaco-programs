---
skill: listmonk
danaco-id: danaco-id-0294
program: listmonk
plik: references/api-i-kampanie.md
temat: "API listmonk: listy, subskrybenci z atrybutami, segmenty SQL, kampanie, wysyłka testowa, import CSV, kopie"
---

# listmonk — API, kampanie i import

**Kiedy czytać ten plik.** Gdy instancja już działa (przepisy w `SKILL.md`) i trzeba zbudować listę,
kampanię z personalizacją, segment, import subskrybentów albo kopię bazy. Wywołania sprawdzone 29.09.2026
na instancji próbnej 6.2.0 z Mailpit jako SMTP. Zmienne: `URL` instancji, `H="Authorization: token
$(cat lm/api.cred)"`, `J='Content-Type: application/json'`.

## Uwierzytelnianie

API przyjmuje wyłącznie użytkownika typu `api`: nagłówek `Authorization: token LOGIN:TOKEN` albo Basic Auth
tymi danymi. Hasło administratora daje `{"message":"invalid API credentials"}`. Token pokazuje się raz,
w polu `password` odpowiedzi `POST /api/users` (skrypt `scripts/token-api.sh`). `user_role_id: 1` to pełne
prawa — do integracji klienta załóż rolę z węższymi uprawnieniami.

## Listy i subskrybenci

```bash
curl -s -H "$H" -H "$J" -d '{"name":"Klienci","type":"private","optin":"single","tags":["sklep"]}' "$URL/api/lists"
curl -s -H "$H" -H "$J" -d '{"email":"anna@przyklad.test","name":"Anna Nowak","status":"enabled","lists":[3],
  "attribs":{"miasto":"Kraków"},"preconfirm_subscriptions":true}' "$URL/api/subscribers"
```

Świeża baza ma dwie listy: `Opt-in list` (public, double) i `Default list` (private, single).
`preconfirm_subscriptions` potwierdza zapis bez e-maila double opt-in — tylko przy udokumentowanej zgodzie.

## Segment zapytaniem SQL

```bash
curl -s -G -H "$H" --data-urlencode "query=subscribers.attribs->>'miasto' = 'Kraków'" "$URL/api/subscribers" \
  | jq -c '[.data.results[].email], .data.total'
```

Warunek to fragment SQL na tabeli `subscribers` z operatorami JSON PostgreSQL; ten sam mechanizm działa
w panelu (wyszukiwanie zaawansowane) i przy wyborze odbiorców kampanii.

## Kampania: szkic, test, start

```bash
cat > kampania.json <<'KONIEC'
{"name":"Październik 2026","subject":"Nowości, {{ .Subscriber.FirstName }}","lists":[3],"content_type":"richtext",
 "body":"<p>Cześć {{ .Subscriber.FirstName }} z miasta {{ .Subscriber.Attribs.miasto }}!</p>","type":"regular","messenger":"email"}
KONIEC
curl -s -H "$H" -H "$J" --data @kampania.json "$URL/api/campaigns" | jq -c '.data | {id, status}'
curl -s -H "$H" -H "$J" --data @<(jq '. + {subscribers:["anna@przyklad.test"]}' kampania.json) "$URL/api/campaigns/2/test"
curl -s -X PUT -H "$H" -H "$J" -d '{"status":"running"}' "$URL/api/campaigns/2/status"
curl -s -H "$H" "$URL/api/campaigns/2" | jq -c '.data | {status, sent, to_send}'
```

- Wysyłka testowa wymaga pełnego obiektu kampanii plus `subscribers`; adresy muszą istnieć jako subskrybenci.
- `FirstName` to pierwszy wyraz pola `name`. Polskie znaki w temacie i treści przechodzą poprawnie.
- W próbie kampania do 3 odbiorców skończyła się w 8 s (`finished`, `sent: 3`).
- Tempo: `app.concurrency` i `app.message_rate` (domyślnie po 10) — ustaw według limitów dostawcy SMTP.
- `app.root_url` trafia do linków rezygnacji i „zobacz w przeglądarce”; domyślnie `http://localhost:9000`.

## Kontrola wiadomości w Mailpit

```bash
ID=$(curl -s "$MAILPIT_URL/api/v1/search?query=to:anna@przyklad.test" | jq -r '.messages[0].ID')
curl -s "$MAILPIT_URL/api/v1/message/$ID" | jq -r '.Text' | head -4
curl -s "$MAILPIT_URL/api/v1/message/$ID/headers" | jq -c '{"List-Unsubscribe", "X-Listmonk-Campaign", "From"}'
```

## Import subskrybentów z CSV

```bash
printf 'email,name,attributes\nanna@przyklad.test,Anna Nowak,"{""miasto"": ""Gdańsk""}"\nzly-adres,Błędny,{}\n' > import.csv
curl -s -H "$H" -F 'params={"mode":"subscribe","subscription_status":"confirmed","delim":",","lists":[3],"overwrite":true}' \
  -F 'file=@import.csv' "$URL/api/import/subscribers"
curl -s -H "$H" "$URL/api/import/subscribers" | jq -c '.data | {status, total, imported}'
curl -s -H "$H" "$URL/api/import/subscribers/logs" | jq -r .data | tail -3
```

Import działa w tle; błędne wiersze opisuje dziennik (`skipping line 3: Invalid email.`). Kolumna
`attributes` to JSON w cudzysłowach CSV.

## Aktualizacja, tryb pasywny, kopia

```bash
listmonk --upgrade --yes --config lm/config.toml
LISTMONK_app__address=127.0.0.1:28552 listmonk --config lm/config.toml --passive &
pg_dump -h 127.0.0.1 -p "$PORT_PG" -U listmonk_rola -Fc -f listmonk.dump listmonk_baza
```

- `--upgrade` na aktualnej bazie wypisuje `no upgrades to run` i niczego nie zmienia.
- Zmienne `LISTMONK_sekcja__klucz` (dwa podkreślenia) nadpisują `config.toml`.
- `--passive` nie przetwarza kampanii — instancja podglądowa obok produkcyjnej.
- Kopia bazy to pełna kopia instancji: ustawienia SMTP, szablony i użytkownicy są w bazie, nie w pliku.

## Wdrożenie u klienta

Instancja w katalogu projektu, `address` na 127.0.0.1, przed nią `caddy` z HTTPS, baza PostgreSQL projektu
z hasłem, `config.toml` z prawami 600, jednostka systemd projektu, monitoring `GET /health` i regularny
`pg_dump`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `listmonk` · danaco-id-0294 · plik `references/api-i-kampanie.md`
