---
skill: nuclei
danaco-id: danaco-id-0076
program: nuclei
plik: references/szablony-i-matchery.md
temat: "Budowa szablonu YAML: matchery, ekstraktory, protokoły poza HTTP, walidacja i pułapki składni"
---

# Szablony nuclei: matchery, ekstraktory i protokoły

## Kiedy czytać ten plik

Czytaj go, gdy piszesz własny szablon, poprawiasz szablon, który nie zgłasza trafień, wybierasz typ
matchera albo chcesz wyciągać wartości z odpowiedzi zamiast samego wykrywania. Opcje wiersza poleceń i
konfiguracja są w `references/opcje-i-konfiguracja.md`, a metodyka audytu i unikanie fałszywych trafień w
`references/metodyka-audytu.md`. Gotowe szablony leżą w `assets/`.

## Dlaczego szablony, a nie skrypt

Reguła opisana w YAML (co sprawdzić i jak rozpoznać trafienie) jest czytelna i recenzowalna przez osobę
bez umiejętności programowania, na przykład konsultanta bezpieczeństwa klienta, a jednocześnie w pełni
wykonywalna maszynowo. Własne szablony są najbardziej praktycznym zastosowaniem na tym serwerze: reguła
napisana pod konkretną aplikację klienta (czy plik `.env`, kopia bazy albo panel deweloperski nie wyciekły
po wdrożeniu) nie zależy od cudzej bazy CVE, a zakres sprawdzenia jest w pełni pod kontrolą autora.

## Anatomia szablonu

Szablon HTTP składa się z identyfikatora, bloku `info` i bloku `http`:

```yaml
id: nexus-env-exposure
info:
  name: Odsloniety plik .env
  author: danaco
  severity: critical
  tags: nexus,exposure
http:
  - method: GET
    path:
      - "{{BaseURL}}/.env"
    matchers:
      - type: word
        words: ["DB_PASSWORD", "APP_KEY"]
        condition: and
```

| Element | Znaczenie |
|---|---|
| `id` | unikalny identyfikator; pojawia się w wyniku i w filtrach `-id` |
| `info.severity` | `info`, `low`, `medium`, `high`, `critical` lub `unknown` |
| `info.tags` | tagi do filtrowania opcją `-tags`; zapisuj jako napis w cudzysłowie albo listę blokową |
| `path` | lista ścieżek względem `{{BaseURL}}` |
| `matchers` | warunki rozpoznania trafienia |
| `matchers-condition` | `and` lub `or` między matcherami; domyślnie `or` |
| `stop-at-first-match` | zatrzymuje sprawdzanie kolejnych ścieżek po pierwszym trafieniu |
| `extractors` | wyciąganie wartości z odpowiedzi |

## Typy matcherów

| Typ | Co dopasowuje | Uwaga |
|---|---|---|
| `word` | podciąg w odpowiedzi | `condition: and` wymaga wszystkich słów |
| `regex` | wyrażenie regularne | `(?m)` pozwala kotwiczyć początek wiersza |
| `status` | kod odpowiedzi HTTP, np. `[200, 301]` | najszybszy, ale sam bywa zawodny |
| `size` | dokładny rozmiar odpowiedzi w bajtach | kruchy; drobna zmiana strony go psuje |
| `binary` | sekwencja bajtów | sygnatury plików |
| `dsl` | wyrażenie w języku DSL nuclei | `status_code == 200 && contains(body, "admin")` |

Każdy matcher ma opcjonalne pole `part`, które wskazuje, gdzie szukać: `body`, `header` albo `all`.
Pole `negative: true` odwraca logikę: trafienie następuje, gdy wzorzec nie występuje. Przydaje się do wykrycia
braku oczekiwanego nagłówka bezpieczeństwa albo do wykluczenia odpowiedzi-wypełniacza typu HTML strony
głównej (szablon `assets/env-odsloniety.yaml`).

## Ekstraktory

Matcher odpowiada na pytanie „czy to jest podatność”, ekstraktor wyciąga dane do dalszego przetwarzania, na
przykład spis wersji usług w infrastrukturze klienta. Oba mechanizmy można łączyć w jednym szablonie.

```yaml
extractors:
  - type: regex
    name: wersja
    part: body
    regex:
      - "\"version\": \"([0-9.a-z-]+)\""
    group: 1
```

W konsoli wartość pojawia się w nawiasach kwadratowych za adresem trafienia, a w wyniku `-jsonl` w polu
`extracted-results` (z myślnikiem, nie podkreślnikiem). Szablon `assets/ujawnione-wersje.yaml` wyciąga z
nagłówków `Server` i `X-Powered-By` wartości w rodzaju `nginx/1.18.0` i `PHP/7.4.3`. Wersja w raporcie
pozwala ocenić wagę (na przykład PHP 7.4 jest poza wsparciem) i porównać ją z bazą CVE narzędziami
`osv-scanner` i `grype`.

## Protokoły poza HTTP

Wszystkie szablony tego skilla używają `http:`. Format wspiera też inne protokoły, a ich struktura (matchery i
ekstraktory) jest spójna z HTTP; zmieniają się tylko pola specyficzne dla protokołu. Opisane niżej protokoły
nie były testowane osobno na tym serwerze.

| Protokół | Zastosowanie |
|---|---|
| `dns:` | zapytania DNS, wykrywanie subdomen i rekordów TXT z ujawnionymi informacjami; pola `name` i `type` zamiast `path` i `method` |
| `ssl:` lub `tls:` | certyfikat: data wygaśnięcia, słaby algorytm |
| `tcp:` lub `network:` | surowe sondy na porcie TCP, bannery usług |
| `websocket:` | aplikacje czasu rzeczywistego |
| `workflow:` | sekwencja szablonów z warunkami: wynik jednego uruchamia kolejny |

## Walidacja przed skanem

Zepsuty szablon może zniknąć po cichu. Przykład: zapis `tags: config,exposure` z przecinkiem w mapie
płynnej YAML sprawił, że szablon się nie wczytał, a skan z `-silent` nie zgłosił nic, co wyglądało jak brak
podatności. Bez `-silent` pojawia się ostrzeżenie `field exposure not found in type model.Info`.

Zasady:

1. Zawsze najpierw `nuclei -duc -validate -t plik.yaml` i dopiero potem skan.
2. Tagi zapisuj jako napis w cudzysłowie (`tags: "config,exposure"`) albo listą blokową.
3. Podawaj pliki YAML wprost (`-t a.yaml -t b.yaml`) i przekierowuj wejście z `/dev/null`. Walidacja
   katalogu zawierającego plik `.py` zawisła na ponad dwie minuty.
4. Każdy nowy szablon testuj na celu pozytywnym i negatywnym. Cel negatywny nie może dawać trafień; wynik
   `No results found` jest tak samo ważny jak trafienie.

## Szkic pracy nad nowym szablonem

1. Obejrzyj odpowiedź celu ręcznie (`curl -v`): nagłówki, treść, kod statusu.
2. Wybierz cechę charakterystyczną dla znaleziska (składnia pliku, nagłówek, ciąg w treści).
3. Napisz minimalny matcher, a status dodaj tylko jako uzupełnienie.
4. Dodaj matcher negatywny na typową odpowiedź-wypełniacz.
5. Zwaliduj, uruchom na celu pozytywnym z `-debug-req`, a potem na negatywnym.
6. Dopiero wtedy dodaj szablon do zestawu klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nuclei` · danaco-id-0076 · plik `references/szablony-i-matchery.md`
