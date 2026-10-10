---
name: openapi-generator
description: "Generuje klientów API, szkielety serwerów, modele i dokumentację z opisu OpenAPI 2.0, 3.0 i 3.1 (OpenAPI Generator 7.11, ok. 150 generatorów: python, typescript-fetch, go, java, kotlin, csharp, php, dart, python-fastapi, spring, aspnetcore, html2) oraz sprawdza samą specyfikację (validate). Używaj zawsze, gdy pada „openapi-generator”, „wygeneruj klienta API z openapi.yaml”, „SDK z OpenAPI”, „szkielet serwera z kontraktu API”, „modele z OpenAPI”, „czy specyfikacja OpenAPI jest poprawna”, „regeneruj klienta po zmianie API”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/openapi-generator); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0807
  program: openapi-generator
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "7.11.0"
---

# openapi-generator — kod z opisu OpenAPI

Generator czyta specyfikację OpenAPI i tworzy gotowy kod: klienta z metodą na każdą operację i
modelami danych, szkielet serwera z routingiem (logikę dopisujesz sam) albo dokumentację.
Specyfikacja jest źródłem prawdy — poprawiaj YAML i generuj od nowa, nie łataj wygenerowanych plików.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `openapi-generator` → nakładka `bin/openapi-generator` → `java -jar kod/narzedzia/openapi-generator/openapi-generator-cli.jar` (JDK 21) |
| wersja | 7.11.0 |
| czas | `validate` ok. 0,5 s, `generate` ok. 1 s na małą specyfikację (start JVM przy każdym wywołaniu) |
| generatory | 155 (`openapi-generator list -s`) |
| zależności klienta Python | `pydantic` 2, `urllib3`, `python-dateutil` — są w `python-dane` |

Podpolecenia: `validate -i`, `generate -i -g -o`, `list`, `config-help -g GENERATOR`, `version`.

## Przepisy

### Walidacja i generowanie klienta Python

```bash przepis
cp "$SKILL_DIR/assets/sklep-api.yaml" api.yaml
openapi-generator validate -i api.yaml
openapi-generator generate -i api.yaml -g python -o klient-py --package-name sklep_klient > /dev/null
PYTHONPATH=klient-py python-dane -c "import sklep_klient as s; print(s.Produkt.from_json('{\"id\": 7, \"nazwa\": \"Kubek\"}'))"
# oczekiwane: No validation issues detected.
# oczekiwane: id=7 nazwa='Kubek'
```

`operationId: pobierzProdukt` staje się metodą `pobierz_produkt` w Pythonie i `pobierzProdukt` w TS —
nadawaj `operationId` świadomie, to publiczne API klienta. Klient waliduje argumenty modelami
pydantic (`pobierz_produkt('abc')` → `ValidationError` przed wysłaniem żądania). W projekcie
instaluj go jak pakiet: `uv pip install ./klient-py`.

### Błędna specyfikacja blokuje generowanie

```bash przepis
printf 'openapi: 3.0.3\ninfo: {title: A}\npaths: {}\n' > zla.yaml
openapi-generator validate -i zla.yaml || echo "validate kod=$?"
openapi-generator generate -i zla.yaml -g python -o wynik > log.txt 2>&1 || echo "generate kod=$?"
test -d wynik || echo "katalog wynik nie powstał"
# oczekiwane: attribute info.version is missing
# oczekiwane: validate kod=1
# oczekiwane: generate kod=1
# oczekiwane: katalog wynik nie powstał
```

`--skip-validate-spec` przepuszcza specyfikację „prawie gotową” w trakcie pracy — przed publikacją
napraw błąd zamiast go pomijać.

### Klient TypeScript i same modele

```bash przepis
printf 'openapi: 3.0.3\ninfo: {title: A, version: "1"}\npaths: {}\ncomponents:\n  schemas:\n    Klient: {type: object, properties: {nazwa: {type: string}}}\n' > api.yaml
openapi-generator generate -i api.yaml -g typescript-fetch -o klient-ts > /dev/null
ls klient-ts
openapi-generator generate -i api.yaml -g python -o modele --global-property models > /dev/null
find modele -name '*.py' | sort
# oczekiwane: runtime.ts
# oczekiwane: modele/openapi_client/models/klient.py
```

`typescript-fetch` używa natywnego `fetch`, bez zależności. Dla Deno albo Node ESM dodaj
`--additional-properties importFileExtension=.ts` (albo `.js`). `--global-property models` generuje
tylko modele — bez warstwy HTTP.

### Regeneracja bez utraty własnych plików

```bash przepis
printf 'openapi: 3.0.3\ninfo: {title: A, version: "1"}\npaths: {}\n' > api.yaml
openapi-generator generate -i api.yaml -g python -o klient > /dev/null
echo README.md >> klient/.openapi-generator-ignore
echo '# Opis zespołu' > klient/README.md
openapi-generator generate -i api.yaml -g python -o klient > /dev/null
head -1 klient/README.md
test -s klient/.openapi-generator/FILES && echo "lista plików generatora jest"
# oczekiwane: # Opis zespołu
# oczekiwane: lista plików generatora jest
```

`generate` nadpisuje pliki bez pytania; chroni je tylko `.openapi-generator-ignore`. W CI:
regeneracja i `git diff --exit-code` wykrywa klienta niezsynchronizowanego ze specyfikacją.

## Konfiguracja generatora

- `openapi-generator config-help -g python` — opcje generatora z wartościami domyślnymi (np.
  `packageName`, `projectName`, `library: asyncio|urllib3`); sprawdź przed generowaniem.
- Opcje w pliku zamiast flag: `-c config.yaml` z wierszami `packageName: sklep_klient` — trzymaj go
  w repozytorium razem ze specyfikacją.
- Pojedyncza opcja: `--additional-properties klucz=wartość` (kilka po przecinku).
- Serwery: `python-fastapi`, `spring`, `aspnetcore`, `go-gin-server`, `kotlin-spring` — lista
  `openapi-generator list`.

## Pułapki

- **Kod wyjścia po potoku** (`… | tail`) to kod `tail`; sprawdzaj go bezpośrednio.
- **Każde wywołanie startuje JVM** — kilka języków generuj w jednym skrypcie, ale nie licz na tryb
  wsadowy; każdy generator to osobne wywołanie.
- **OpenAPI 3.1** działa z `python` i `typescript-fetch`; starsze generatory bywają tylko 3.0 — przy
  błędach struktury spróbuj 3.0.3.
- **Szkielet serwera nie ma logiki** — routing, modele i walidacja są z kontraktu, implementacja ręczna.
- **Nazwa generatora z literówką** kończy się `Can't load config class` — sprawdź `list`.

## Kiedy nie openapi-generator

- klient tylko w TS, C#, Go, Java, Python, PHP, Ruby z jednolitym stylem Microsoftu — `kiota`;
- lint stylu specyfikacji — `spectral`; zmiany łamiące między wersjami — `oasdiff`;
- typy z przykładowego JSON bez specyfikacji — `quicktype`; test działającego API — `schemathesis`;
- jednorazowe wywołanie API — `curl`.

## Pliki paczki

- `assets/sklep-api.yaml` — mała specyfikacja OpenAPI 3.0 (operacja `pobierzProdukt`, model `Produkt`);
  użyj jej do próby generatora albo jako wzoru `operationId` i `$ref`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openapi-generator` · danaco-id-0807 · plik `SKILL.md`
