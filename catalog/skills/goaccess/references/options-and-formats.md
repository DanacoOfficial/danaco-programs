---
skill: goaccess
danaco-id: danaco-id-1218
program: goaccess
plik: references/options-and-formats.md
temat: "Opcje goaccess 1.12 według grup, formaty dzienników wbudowane i własne, specyfikatory, wyjście HTML, JSON i CSV, konfiguracja globalna"
---

# Opcje i formaty goaccess

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dziennik ma nietypowy format i trzeba zbudować własny `--log-format`, gdy
potrzebujesz opcji spoza tabeli w `SKILL.md` (panele, sortowanie, statyczne pliki, wykluczenia), albo
gdy wynik HTML, JSON lub CSV ma mieć określony kształt.

## 1. Formaty wbudowane

| Nazwa | Dziennik |
|---|---|
| `COMBINED` | NCSA combined: `%h %^[%d:%t %^] "%r" %s %b "%R" "%u"` (Apache, nginx domyślny) |
| `VCOMBINED` | combined z hostem wirtualnym na początku |
| `COMMON`, `VCOMMON` | NCSA common (bez Referer i User-Agent) |
| `W3C` | IIS i W3C Extended |
| `CADDY` | Caddy JSON (rekord `http.log.access`) |
| `CLOUDFRONT`, `CLOUDSTORAGE`, `AWSELB`, `AWSS3`, `AWSALB` | usługi chmurowe |
| `SQUID`, `TRAEFIKCLF` | Squid, Traefik |

Format wbudowany ustawia też format daty i czasu; przy własnym formacie trzeba podać `--date-format` i
`--time-format` (albo `--datetime-format`).

## 2. Specyfikatory własnego formatu

| Specyfikator | Pole |
|---|---|
| `%x` | data i czas razem (z `--date-format`/`--time-format`, np. `%s` dla czasu uniksowego) |
| `%d`, `%t` | data, czas |
| `%h` | adres klienta (IPv4 lub IPv6) |
| `%v` | host wirtualny |
| `%r` | pierwszy wiersz żądania (metoda, adres, protokół) |
| `%m`, `%U`, `%q`, `%H` | metoda, adres, zapytanie, protokół |
| `%s` | kod odpowiedzi |
| `%b` | rozmiar odpowiedzi |
| `%R`, `%u` | Referer, User-Agent |
| `%T` | czas obsługi w sekundach (z ułamkiem w dziennikach tekstowych) |
| `%D` | czas obsługi w mikrosekundach |
| `%L` | czas obsługi w milisekundach |
| `%n` | czas obsługi w nanosekundach |
| `%k`, `%K` | szyfr TLS, wersja TLS |
| `%M` | typ MIME |
| `%^` | pole pomijane |
| `%~` | przejście do następnego znaku niebędącego spacją |

Format JSON (jak `CADDY`) zapisuje się jako szablon obiektu z nazwami kluczy i specyfikatorami w
wartościach; tablice (np. `"User-Agent": ["%u"]`) oznaczają pierwszy element. Skrypt
`scripts/raport-caddy.sh` zawiera taki szablon z `%D` w miejscu `%T`.

## 3. Opcje według grup

| Grupa | Opcje |
|---|---|
| Format | `--log-format`, `--date-format`, `--time-format`, `--datetime-format`, `--tz` |
| Wejście | plik(i) w argumentach, `-` (wejście), `-f`, `-S` (rozmiar przy potoku), `--fname-as-vhost` |
| Wyjście | `-o PLIK.html\|.json\|.csv`, `-o json`, `-o csv`, `--json-pretty-print`, `--no-csv-summary`, `--html-report-title`, `--html-prefs`, `--external-assets`, `--max-items` |
| Praca bez terminala | `--no-progress`, `--no-parsing-spinner`, `--no-color` |
| Filtry ruchu | `--ignore-crawlers`, `--crawlers-only`, `--unknowns-as-crawlers`, `-e`/`--exclude-ip`, `--ignore-status`, `--ignore-referrer`, `--ignore-statics=req\|panel`, `--static-file`, `--all-static-files` |
| Panele | `--ignore-panel`, `--enable-panel`, `--sort-panel=PANEL,METRIC,ORDER`, `-a` (lista User-Agent dla adresu) |
| Szczegółowość | `--date-spec=date\|hr\|min`, `--hour-spec=hr\|min`, `-q` (bez zapytań), `--double-decode`, `--real-os` |
| Prywatność | `--anonymize-ip`, `--anonymize-level=1\|2\|3`, `--hide-referrer` |
| Kody | `--444-as-404`, `--4xx-to-unique-count`, `--no-strict-status` |
| Wydajność | `-j`/`--jobs`, `--chunk-size` |
| Diagnostyka formatu | `--invalid-requests=PLIK`, `--unknowns-log=PLIK`, `--num-tests`, `-l` (plik debugowania), `--process-and-exit` |
| Konfiguracja | `-p PLIK`, `--no-global-config`, `--dcf` |
| Pamięć trwała (nie używać bez potrzeby) | `--persist`, `--restore`, `--db-path`, `--keep-last` |
| Tryb na żywo (nie w sesji agenta) | `--real-time-html`, `--addr`, `--port`, `--ws-url`, `--daemonize`, `--fifo-in`, `--fifo-out` |

Opcji `--ssl-cert`, `--ssl-key` i GeoIP ta kompilacja nie obsługuje (zbudowana bez TLS i bez GeoIP).

## 4. Konfiguracja globalna instalacji

Plik `/danaco-nexus/danaco-programs/devops/goaccess/etc/goaccess/goaccess.conf` jest czytany przy
każdym uruchomieniu. Ustawienia różne od domyślnych programu, które wpływają na wynik:

- `ignore-panel REFERRERS` — panel stron odsyłających jest pominięty (zostaje `referring_sites`);
- `real-os true` — pełne nazwy systemów;
- lista `static-file` (`.css`, `.js`, `.jpg`, `.png`, `.gif`, `.ico`, `.jpeg` i dalsze) — te żądania
  trafiają do `static_requests`.

Plik jest tylko do odczytu. Własne ustawienia podaje się opcjami albo własnym plikiem `-p` w katalogu
projektu; `--no-global-config` wyłącza plik instalacji.

## 5. Wyjście

| Wynik | Cechy |
|---|---|
| HTML | jeden plik z danymi, stylami i skryptami (ok. 1,9 MB nawet dla małego dziennika); otwiera się offline |
| JSON | obiekt z kluczem `general` i kluczami paneli (`requests`, `not_found`, `hosts`, `status_codes`…); liczby procentowe jako tekst z przecinkiem dziesiętnym przy polskiej lokalizacji (`"23,33"`) |
| CSV | wiersze `"lp",,"panel",…,"wartość","nazwa"`; podsumowanie `general` na początku (wyłącza `--no-csv-summary`) |

Kilka wyników naraz: `-o raport.html -o raport.json` w jednym uruchomieniu.

## 6. Lokalizacja

Program zbudowano z `--disable-nls`, więc komunikaty są po angielsku, ale daty w raporcie i separator
dziesiętny w procentach zależą od lokalizacji (`LC_TIME`, `LC_NUMERIC`). Przy `pl_PL.UTF-8` okres
wygląda jak `01/paź/2026`, a procent `"23,33"`. Dla stałej postaci maszynowej uruchom z `LC_ALL=C`.

## 7. Kody wyjścia

| Kod | Sytuacja |
|---|---|
| 0 | raport utworzony |
| 1 | brak formatu, błędy formatu w próbie pierwszych wierszy (`--num-tests`, domyślnie 10), brak pliku |

Gdy część wierszy jest nieczytelna, ale próba przeszła, program kończy się kodem 0, a liczba trafia do
`failed_requests` — sprawdzaj ją w każdym raporcie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `goaccess` · danaco-id-1218 · plik `references/options-and-formats.md`
