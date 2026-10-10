---
name: prism
description: "Stawia atrapę API (mock) z opisu OpenAPI 2 i 3 (Stoplight Prism 5.16): zwraca przykłady albo dane losowe ze schematu, sama waliduje żądania (422 z opisem błędu), a w trybie proxy sprawdza odpowiedzi prawdziwego backendu względem kontraktu (nagłówek sl-violations, --errors daje 500). Używaj zawsze, gdy frontend ma pracować przed gotowym backendem, gdy pada „mock API”, „atrapa serwera z OpenAPI”, „sprawdź, czy backend trzyma się kontraktu”, „walidacja żądań względem specyfikacji”, także gdy użytkownik nie wymienia Prism. Testy generowane ze schematu to schemathesis, scenariusze żądań hurl, lint specyfikacji spectral."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1047
  program: prism
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "5.16.0"
---

# prism

Prism czyta plik OpenAPI i staje się serwerem HTTP zgodnym z tym opisem. W trybie `mock` daje
frontendowi działające API, zanim backend istnieje; w trybie `proxy` stoi między klientem
a prawdziwym backendem i zgłasza każdą niezgodność z kontraktem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `prism` → `/danaco-nexus/danaco-programs/bin/prism` → Node, `kod/node/lib/node_modules/@stoplight/prism-cli` |
| wersja | 5.16.0 (`prism --version`) |
| tryby | `prism mock <dokument>`, `prism proxy <dokument> <upstream>` |
| domyślnie | host 127.0.0.1, port 4010, CORS włączony, start ok. 0,6 s |

Serwer działa do zatrzymania. W próbach i skryptach uruchamiaj go w tle skryptem paczki
`$SKILL_DIR/scripts/prism-w-tle.sh <tryb> … -p PORT` — czeka na „Prism is listening”, wypisuje PID
do `kill`, a log zostawia w `prism-PORT.log`. Wybieraj port powyżej 20000 i słuchaj tylko na
127.0.0.1. Proxy kieruj wyłącznie na własne usługi testowe.

Kiedy co innego: testy prawdziwego API wygenerowane ze schematu (fuzzing właściwości) —
`schemathesis`; scenariusze żądań z asercjami jako pliki tekstowe — `hurl`; kolekcje Postmana —
`newman`; lint samej specyfikacji — `spectral`; klient lub serwer generowany z opisu —
`openapi-generator`.

## Przepisy

### Atrapa: przykłady ze specyfikacji i walidacja żądań

```bash przepis
P=$((20000 + RANDOM % 20000))
PID=$($SKILL_DIR/scripts/prism-w-tle.sh mock $SKILL_DIR/assets/api.yaml -p $P); trap "kill $PID" EXIT
curl -s 127.0.0.1:$P/produkty; echo
curl -s -o /dev/null -w 'enum: %{http_code}\n' "127.0.0.1:$P/produkty?kategoria=buty"
curl -s -X POST 127.0.0.1:$P/zamowienia -H 'Content-Type: application/json' -d '{}' | grep -o "required property '[a-z_]*'"
curl -s -X POST -w ' %{http_code}\n' 127.0.0.1:$P/zamowienia -H 'Content-Type: application/json' -d '{"produkt_id":3}'
# oczekiwane: [{"id":1,"nazwa":"Kubek Łódź","cena":39.99}]
# oczekiwane: enum: 422
# oczekiwane: required property 'produkt_id'
# oczekiwane: {"id":42} 201
```

Odpowiedź to `example` ze specyfikacji; błędne żądanie dostaje 422 w formacie RFC 7807 z listą
`validation` (miejsce, kod, komunikat). Prism waliduje dokładnie to, co zapisano w schemacie:
`required`, `enum`, `minimum`, `minLength`, `additionalProperties: false`.

### Dane losowe ze schematu i wymuszony kod odpowiedzi

```bash przepis
P=$((20000 + RANDOM % 20000))
PID=$($SKILL_DIR/scripts/prism-w-tle.sh mock $SKILL_DIR/assets/api.yaml -p $P -d --seed demo); trap "kill $PID" EXIT
A=$(curl -s 127.0.0.1:$P/produkty); B=$(curl -s 127.0.0.1:$P/produkty)
[ "$A" = "$B" ] && echo "ten sam wynik przy --seed"
echo "$A" | grep -c '"nazwa"'
curl -s -o /dev/null -w 'Prefer code=404: %{http_code}\n' -H 'Prefer: code=404' 127.0.0.1:$P/produkty
# oczekiwane: ten sam wynik przy --seed
# oczekiwane: 1
# oczekiwane: Prefer code=404: 404
```

`-d` generuje dane ze schematu zamiast przykładów, `--seed` czyni je powtarzalnymi. Bez `-d`
pojedyncze żądanie przełącza się nagłówkiem `Prefer: dynamic=true`; `Prefer: code=<kod>` wybiera
odpowiedź o danym kodzie (gdy specyfikacja go nie opisuje, prism zwraca 404 z wyjaśnieniem).
Tablica bez `minItems` może wylosować się pusta, a obiekt bez `additionalProperties: false`
dostaje zmyślone pola — dopisz te ograniczenia w kontrakcie.

### Proxy: czy prawdziwy backend trzyma się kontraktu

```bash przepis
P=$((20000 + RANDOM % 20000)); U=$((P + 1))
python3 $SKILL_DIR/assets/zle-api.py $U & UP=$!
PID=$($SKILL_DIR/scripts/prism-w-tle.sh proxy $SKILL_DIR/assets/api.yaml http://127.0.0.1:$U -p $P --errors)
trap "kill $PID $UP" EXIT
curl -s -i 127.0.0.1:$P/produkty | grep -i -E '^HTTP|^sl-violations'
# oczekiwane: HTTP/1.1 500
# oczekiwane: Response body property 0.cena must be number
```

`assets/zle-api.py` udaje backend, który zwraca cenę jako tekst. Z `--errors` naruszenie daje 500;
bez tej opcji proxy przepuszcza odpowiedź 200 i tylko dokłada nagłówek `sl-violations` (oraz wpis
w logu). W CI używaj `--errors` albo sprawdzaj nagłówek — to łapie „backend zmienił format,
a frontend o tym nie wie”.

## Pliki paczki

- `scripts/prism-w-tle.sh` — start `mock` lub `proxy` w tle z czekaniem na gotowość; używaj
  w każdym skrypcie i teście zamiast `prism … &` i `sleep`.
- `assets/api.yaml` — wzorcowy kontrakt OpenAPI 3 z przykładami, `enum`, `minimum`, `minItems`
  i `additionalProperties: false`; kopiuj jako punkt wyjścia i do prób.
- `assets/zle-api.py` — lokalny backend niezgodny z kontraktem, do sprawdzenia trybu proxy.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| frontend dostaje `"string"` i `0` | brak `example` w odpowiedzi | dopisz `example` albo `examples` |
| losowe dane mają obce pola | brak `additionalProperties: false` | dopisz w schemacie obiektu |
| pusta tablica w trybie `-d` | brak `minItems` | `minItems: 1` |
| proxy zwraca 200 mimo złej odpowiedzi | bez `--errors` naruszenia są tylko w nagłówku | `--errors` albo kontrola `sl-violations` |
| skrypt woła API, zanim prism wstał | `prism … &` bez czekania | `scripts/prism-w-tle.sh` |
| atrapa „przepuszcza” nieistniejący produkt | prism sprawdza strukturę, nie logikę biznesową | testy integracyjne na prawdziwym backendzie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `prism` · danaco-id-1047 · plik `SKILL.md`
