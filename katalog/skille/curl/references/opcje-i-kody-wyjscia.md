---
skill: curl
danaco-id: danaco-id-0261
program: curl
plik: references/opcje-i-kody-wyjscia.md
temat: "Opcje curl istotne w praktyce, zmienne formatu -w, kody wyjścia i ich diagnostyka, wersja i możliwości buildu"
---

# Opcje, zmienne -w i kody wyjścia curl

## Kiedy czytać ten plik

Czytaj go, gdy trzeba dobrać opcje do zadania (API, pobieranie, diagnostyka), przygotować własny raport po transferze
poleceniem `-w`, albo rozpoznać przyczynę po kodzie wyjścia `curl` w skrypcie bez parsowania komunikatu. Wartości
pochodzą z `curl` 8.18.0 (OpenSSL 3.5.5, HTTP/2, brotli, zstd) i prób na serwerze z 1 października 2026.

## Spis treści

1. Wersja i możliwości
2. Opcje według zadania
3. Zmienne formatu -w
4. Kody wyjścia
5. Kombinacje opcji do skryptów

## 1. Wersja i możliwości

```
curl 8.18.0 (x86_64-pc-linux-gnu) libcurl/8.18.0 OpenSSL/3.5.5 … brotli/1.2.0 zstd/1.5.7 …
```

Build obsługuje HTTP/2 i HTTP/3, kompresję odpowiedzi brotli i zstd (`--compressed`) oraz protokoły FTP, SFTP, SMTP i
`file://`. Test działania programu bez sieci: `curl -sf file:///etc/hostname >/dev/null`. Zasoby publiczne po HTTPS
działają przez pośrednika (`references/siec-i-bezpieczenstwo.md`).

## 2. Opcje według zadania

| Zadanie | Opcje |
|---|---|
| ciche wywołanie z widocznymi błędami | `-sS` |
| zapis do pliku | `-o plik`, `-O` (nazwa z URL do bieżącego katalogu) |
| błąd przy kodzie HTTP 400 i wyższych | `-f` (kod wyjścia 22), `--fail-with-body` (tak samo, ale pokazuje treść błędu) |
| przekierowania | `-L` |
| same nagłówki (żądanie HEAD) | `-I` |
| własny raport | `-w 'format'` |
| metoda i ciało | `-X metoda`, `-d dane`, `-d @plik`, `--json 'dokument'` |
| nagłówki | `-H 'Nazwa: wartość'`, `-H @plik` (nagłówki z pliku) |
| uwierzytelnianie | `-u użytkownik:hasło`, `-H 'Authorization: Bearer …'`, `--netrc` |
| wznawianie | `-C -` |
| ponowienia | `--retry N`, `--retry-delay S` |
| limity czasu | `--max-time S` (cały transfer), `--connect-timeout S` (samo łączenie) |
| ciasteczka | `-c plik` (zapis), `-b plik` (odczyt) |
| pominięcie pośrednika | zmienna `NO_PROXY='*'` przed poleceniem |
| wyłączenie weryfikacji TLS | `-k` (tylko świadoma diagnostyka) |

Uwagi:

- `-d` bez `-X` ustawia metodę POST i typ `application/x-www-form-urlencoded`. Dla JSON dodaj
  `-H 'Content-Type: application/json'` albo użyj `--json`, który ustawia nagłówki sam.
- `--retry` obejmuje od wersji 7.66 także kody HTTP 408, 429, 500, 502, 503 i 504, a nie tylko błędy połączenia.
  Nie naprawia trwale zepsutego endpointu.
- `-H @plik` trzyma token poza listą procesów: argumenty polecenia są widoczne w `ps`, zawartość pliku nie.
- `-C -` wymaga wsparcia serwera dla zakresów bajtów; przy braku wsparcia kończy się kodem 33.

## 3. Zmienne formatu -w

Opcja `-w` wypisuje po transferze własny raport. Zmienne użyte w skillu:

| Zmienna | Znaczenie |
|---|---|
| `%{http_code}` | kod odpowiedzi HTTP |
| `%{time_total}` | całkowity czas transferu w sekundach |
| `%{size_download}` | liczba pobranych bajtów |
| `%{num_redirects}` | liczba przekierowań, za którymi curl podążył |

Przykład: `-w "kod=%{http_code} rozmiar=%{size_download}B czas=%{time_total}s\n"` zwrócił
`kod=200 rozmiar=429B czas=0.325s`. Zwykle łączy się go z `-o /dev/null`, żeby treść odpowiedzi nie mieszała się z
raportem. Raport z `-w` jest dokładniejszy i prostszy do przetworzenia niż parsowanie wyjścia `-v`.

## 4. Kody wyjścia

| Kod | Znaczenie | Typowa przyczyna |
|---|---|---|
| 0 | sukces transferu | bez `-f` także odpowiedź 404 lub 500 |
| 6 | nie można rozwiązać nazwy hosta | brak DNS, w piaskownicy bez pośrednika |
| 7 | nie można połączyć | zamknięty port, nieosiągalny host |
| 22 | kod HTTP 400 i wyższy przy `-f` | zasób nie istnieje albo serwer zgłosił błąd |
| 28 | przekroczony limit czasu | `--max-time` lub `--connect-timeout` |
| 33 | serwer nie obsługuje zakresów bajtów | `-C -` wobec odpowiedzi dynamicznej |
| 60 | problem z certyfikatem TLS | zły lub samopodpisany certyfikat |

W skrypcie sprawdzaj kod wyjścia i kod HTTP razem: kod wyjścia 0 bez `-f` oznacza tylko, że połączenie się udało.

## 5. Kombinacje opcji do skryptów

| Cel | Polecenie |
|---|---|
| kontrola sukcesu dla API | `curl -fsS "$URL" -o wynik.json` |
| sprawdzenie dostępności z czasem | `curl -sS -o /dev/null -w '%{http_code} %{time_total}s\n' "$URL"` |
| pobranie z ponowieniami i limitem | `curl -fsSL --retry 3 --retry-delay 2 --max-time 60 -o plik "$URL"` |
| JSON z tokenem z pliku | `curl -fsS --json @zapytanie.json -H @naglowki.txt "$URL"` |
| diagnostyka przekierowań | `curl -sSIL "$URL"` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `curl` · danaco-id-0261 · plik `references/opcje-i-kody-wyjscia.md`
