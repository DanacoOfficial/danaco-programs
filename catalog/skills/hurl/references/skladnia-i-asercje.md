---
skill: hurl
danaco-id: danaco-id-1023
program: hurl
plik: references/skladnia-i-asercje.md
temat: "Składnia pliku .hurl: sekcje wpisu, ciała, zmienne i sekrety, zapytania, filtry, predykaty, konwersje curl"
---

# Składnia pliku .hurl, zapytania, filtry, predykaty

Kiedy czytać ten plik: gdy piszesz albo czytasz plik .hurl i potrzebujesz dokładnej składni: kolejności sekcji, rodzajów ciała, zapytań (jsonpath, xpath, header, certificate), filtrów, predykatów, maskowania sekretów i zamiany poleceń curl.

Wszystkie konstrukcje poniżej sprawdzone 01.10.2026 na hurl 8.0.1 (testy `assets/testy`
i plik prób filtrów: 6 żądań w 205 ms, wszystkie asercje zielone).

## 1. Budowa wpisu (kolejność sekcji ma znaczenie)

```
METODA URL                       # GET POST PUT PATCH DELETE HEAD OPTIONS …
Nagłówek: wartość                # dowolne nagłówki, każdy w linii
[Query] / [Form] / [Multipart] / [Cookies] / [BasicAuth] / [Options]
ciało                            # JSON wprost, ```tekst wielowierszowy```, file,ścieżka;
HTTP 200                         # oczekiwany status: liczba albo * (dowolny)
[Captures]                       # PRZED [Asserts] – kanoniczna kolejność wg hurlfmt
nazwa: zapytanie [filtry] [redact]
[Asserts]
zapytanie [filtry] predykat wartość
```
`hurlfmt --check` zgłasza „would reformat”, gdy `[Captures]` stoi za `[Asserts]` – w CI uruchamiaj
`hurlfmt --check testy/*.hurl` (kod 3 przy niekanonicznym zapisie), naprawa: `hurlfmt --in-place`.

## 2. Ciała i sekcje żądania

```
POST {{baza}}/api/klienci
Authorization: Bearer {{token}}
{
  "nazwa": "Hurtownia Zażółć sp. z o.o.",
  "nip": "5260250274"
}
```
- JSON wprost pod nagłówkami – Hurl sam ustawi `Content-Type: application/json` i `Content-Length`.
- `[Query]` – parametry jako lista `klucz: wartość` (kodowanie URL automatyczne).
- `[Multipart]` – pola i pliki: `plik: file,faktura.txt; text/plain` (ścieżka względem `--file-root`).
- `[Form]` – `application/x-www-form-urlencoded`.
- `[Options]` na jeden wpis: `location: true` (podążaj za przekierowaniem), `retry: 10` +
  `retry-interval: 100` (odpytywanie aż asercje przejdą), `connect-timeout: 2s`, `variable: x=…`,
  `insecure: true` (tylko środowiska testowe z certyfikatem samopodpisanym), `skip: true`.

## 3. Zmienne

| Źródło | Składnia | Uwaga |
|---|---|---|
| wiersz poleceń | `--variable baza=http://127.0.0.1:19010` | |
| plik | `--variables-file srodowisko.env` (`klucz=wartość` w liniach) | jeden plik na środowisko |
| sekret | `--secret haslo=…`, `--secrets-file sekrety.env` | maskowany `***` w logach, raportach i `--curl` (sprawdzone: 0 wystąpień w raportach) |
| przechwycenie | `[Captures] token: jsonpath "$.token" redact` | `redact` maskuje wartość w logach (`Bearer ***`) |
| wbudowane | `{{newUuid}}`, `{{newDate}}` | unikalne dane w testach równoległych |
| środowisko | `HURL_VARIABLE_nazwa=…` | wygodne w CI |

## 4. Zapytania (co sprawdzamy)

`status`, `url`, `header "X"`, `cookie "nazwa"`, `body`, `bytes`, `sha256`, `md5`,
`jsonpath "$.a.b[0]"`, `xpath "string(//title)"`, `regex /wzorzec/`, `variable "nazwa"`,
`duration` (ms), `certificate "Subject"|"Issuer"|"Start-Date"|"Expire-Date"|"Serial-Number"`.

## 5. Filtry (przekształcenie wartości przed predykatem)

| Filtr | Przykład (sprawdzony) |
|---|---|
| `count` | `jsonpath "$.dane" count <= 2`, `bytes count == 0`, `jsonpath "$.errors.*" count == 3` – tylko listy/bajty/nodeset; na obiekcie i napisie: `Filter error … expected: list, bytes or nodeset` |
| `regex` z grupą | `header "Server" regex /ApiDanaco\/(\d+\.\d+)/ == "1.0"` |
| `split` | `jsonpath "$.status" split "o" count == 2` |
| `toDate` + `daysBeforeNow`/`daysAfterNow` | `header "Date" toDate "%a, %d %b %Y %H:%M:%S GMT" daysBeforeNow < 1`; `certificate "Expire-Date" daysAfterNow > 14` |
| `toString`, `toInt`, `toFloat` | `jsonpath "$.status" toString == "ok"` |
| `nth`, `urlDecode`, `base64Decode`, `decode "utf-8"`, `replace`, `jsonpath` (na napisie z JSON-em) | do pól zagnieżdżonych w tekście |

## 6. Predykaty

`==`, `!=`, `>`, `>=`, `<`, `<=`, `startsWith`, `endsWith`, `contains`, `includes` (element listy),
`matches /regex/`, `exists`, `isEmpty`, `isInteger`, `isFloat`, `isNumber`, `isBoolean`, `isString`,
`isCollection`, `isDate`, `isIsoDate`, `isIpv4`, `isIpv6`, `isUuid`; zaprzeczenie: `not` przed
predykatem (`jsonpath "$.token" not exists`, `xpath "string(//title)" not isEmpty`).

## 7. Status elastyczny

`HTTP *` + `[Asserts] status >= 301` / `status <= 308` – gdy dopuszczasz kilka kodów (np. 301 lub 308).
Domyślnie Hurl NIE podąża za przekierowaniem – sprawdzisz sam 301 i `Location`; stan po
przekierowaniu: `[Options] location: true` (sprawdzone na `/stara-sciezka` → 200).

## 8. Konwersje

- `hurlfmt --in curl plik.txt` – polecenia `curl` (np. „Copy as cURL” z przeglądarki) → wpisy .hurl.
- `hurl --curl kurle.txt plik.hurl` – każde wykonane żądanie jako polecenie `curl` (sekrety jako `***`);
  w trybie `--error-format long` polecenie curl nieudanego żądania jest w komunikacie błędu.
- `hurlfmt --out json` / `--out html` – reprezentacja do przetwarzania / podgląd.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hurl` · danaco-id-1023 · plik `references/skladnia-i-asercje.md`
