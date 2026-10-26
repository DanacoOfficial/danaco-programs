---
name: glitchtip-manage
description: "Zarządza instancją GlitchTip 6.2.6 — samodzielnie utrzymywanym zbieraniem błędów aplikacji zgodnym z SDK Sentry i monitoringiem dostępności — przez manage.py backendu Django: migracje, tabela cache, pliki statyczne, konto administratora, powłoka (projekt i klucz DSN bez kreatora), pracownik zadań z harmonogramem. Używaj zawsze, gdy klient potrzebuje zbierania wyjątków z aplikacji Python, PHP, JavaScript lub mobilnej bez wysyłania danych do Sentry, trzeba postawić, zaktualizować albo naprawić instancję GlitchTip, wygenerować DSN dla aplikacji albo sprawdzić, czemu zdarzenia nie stają się zgłoszeniami."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0271
  program: glitchtip-manage
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "6.2.6"
---

# glitchtip-manage

`glitchtip-manage` to `manage.py` backendu GlitchTip uruchamiany interpreterem środowiska
wzorcowego. Działa na **kopii** backendu wskazanej zmienną `GLITCHTIP_DIR`; wydanie wzorcowe
w katalogu programów jest tylko do odczytu i nigdy nie jest uruchamiane.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `glitchtip-manage` → `…/aplikacje/glitchtip/srodowisko/bin/python "${GLITCHTIP_DIR:-.}/manage.py"` |
| wersja | GlitchTip 6.2.6; `--version` zwraca wersję Django **6.0.8** |
| wydanie wzorcowe | `/danaco-nexus/danaco-programs/applications/glitchtip/program` (backend 25 MB, frontend Angular) |
| środowisko | `…/aplikacje/glitchtip/srodowisko/bin` — `granian`, `uvicorn`, `sentry_sdk` 2.58.0 |
| baza | tylko PostgreSQL (`DATABASE_URL`); bez Valkey kolejka i cache w bazie (`VALKEY_URL=""`) |
| czas | kopia 0,1 s, `migrate` 20 s, cała instancja do prób 22 s |

Zmienne instancji: `GLITCHTIP_DIR`, `DATABASE_URL`, `SECRET_KEY` (losowy, plik 0600),
`GLITCHTIP_DOMAIN` (adres publiczny, z niego powstaje DSN), `ALLOWED_HOSTS`, `VALKEY_URL`, poczta
`EMAIL_URL`, `DEFAULT_FROM_EMAIL`.

Kiedy co innego: metryki i pulpity — `grafana`; śledzenie rozproszonych żądań — `jaeger`
i OpenTelemetry; dzienniki serwera — `journalctl`, `lnav`; prosty test dostępności jednego adresu —
`curl` w timerze systemd.

## Przepisy

### Kontrola konfiguracji bez bazy

```bash przepis
# opcja-spoza-pomocy: --version — manage.py (Django) --help
GLITCHTIP_DIR=/danaco-nexus/danaco-programs/applications/glitchtip/program/backend \
DATABASE_URL=postgres://x@127.0.0.1:1/x SECRET_KEY=proba glitchtip-manage check 2>&1 | tail -1
GLITCHTIP_DIR=/danaco-nexus/danaco-programs/applications/glitchtip/program/backend glitchtip-manage --version
# oczekiwane: System check identified 2 issues (0 silenced).
# oczekiwane: 6.0.8
```

`check` i `--version` nie łączą się z bazą, więc wolno je wywołać na wydaniu wzorcowym. Dwa
ostrzeżenia dotyczą katalogu `dist` frontendu i są oczekiwane.

### Brak GLITCHTIP_DIR

```bash przepis
env -u GLITCHTIP_DIR glitchtip-manage check > blad.txt 2>&1 || echo "kod=$?"
grep -o "can't open file" blad.txt
# oczekiwane: kod=2
# oczekiwane: can't open file
```

Bez zmiennej nakładka szuka `./manage.py` w bieżącym katalogu. Uruchomienie w katalogu wydania
wzorcowego próbowałoby pisać `static/` i dzienniki do katalogu programów.

### Pełny łańcuch: instancja, projekt, DSN, błąd, zgłoszenie

```bash przepis
# limit: 300
"$SKILL_DIR/scripts/instancja-proba.sh" start inst 38621 38622 > /dev/null
trap '"$SKILL_DIR/scripts/instancja-proba.sh" stop inst > /dev/null' EXIT
. inst/glitchtip.env
dsn=$(GT_PROJEKT=faktury glitchtip-manage shell < "$SKILL_DIR/scripts/utworz-projekt.py" 2>/dev/null | awk '/^DSN /{print $2}')
NO_PROXY='*' /danaco-nexus/danaco-programs/applications/glitchtip/srodowisko/bin/python "$SKILL_DIR/scripts/wyslij-blad.py" "$dsn" 2
for _ in $(seq 30); do
  n=$(echo 'from apps.issue_events.models import Issue; print("licznik", sum(i.count for i in Issue.objects.all()))' | glitchtip-manage shell 2>/dev/null | awk '/^licznik/{print $2}')
  [ "${n:-0}" -ge 2 ] && break; sleep 1
done
echo "zgloszenie zebrane, licznik: $n"
# oczekiwane: wyslano zdarzen: 2
# oczekiwane: zgloszenie zebrane, licznik: 2
```

Dwa zdarzenia tego samego wyjątku trafiają do jednego zgłoszenia z licznikiem 2 (grupowanie).
Bez pracownika `runworker` serwer WWW przyjmuje zdarzenia (HTTP 200), ale zgłoszenia nie powstają.

## Instancja dla klienta

1. Kopia: `cp -a /danaco-nexus/danaco-programs/applications/glitchtip/program <projekt>/glitchtip`
   (backend i frontend), baza i konto PostgreSQL per projekt z hasłem.
2. Zmienne w pliku 0600 wczytywanym przez jednostki systemd projektu.
3. `glitchtip-manage migrate`, `createcachetable` (gdy bez Valkey), `collectstatic --noinput`.
4. Konto administratora: `DJANGO_SUPERUSER_PASSWORD=… glitchtip-manage createsuperuser --noinput
   --email admin@domena.pl` albo rejestracja w WWW (potem `ENABLE_USER_REGISTRATION=False`).
5. Dwie jednostki: WWW (`granian --interface asginl glitchtip.asgi:application --host 127.0.0.1
   --port PORT`) i pracownik (`glitchtip-manage runworker --scheduler`).
6. Caddy z domeną przed WWW; `GLITCHTIP_DOMAIN=https://bledy.domena.pl`.
7. W aplikacji klienta SDK Sentry z DSN `https://<klucz>@bledy.domena.pl/<id projektu>`
   (`sentry-sdk`, `@sentry/node`, `sentry/sentry-php`, `sentry_flutter`).
8. Aktualizacja: nowa kopia wydania, `migrate`, restart obu jednostek; kopia bazy przed migracją.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `can't open file '…/manage.py'` | brak `GLITCHTIP_DIR` | zmienna na kopię backendu |
| zdarzenia przyjęte, brak zgłoszeń | nie działa `runworker` | uruchom pracownika `--scheduler` |
| błędy cache bez Valkey | brak tabeli cache | `createcachetable` |
| `ALLOWED_HOSTS is the wildcard default` | brak zmiennej | `ALLOWED_HOSTS=domena,127.0.0.1` |
| `--version` pokazuje 6.0.8 | to wersja Django | wersja GlitchTip z wydania wzorcowego (6.2.6) |
| SDK nie dociera do lokalnej instancji | proxy HTTP w zmiennych środowiska | `NO_PROXY` dla adresu instancji |
| DSN z adresem 127.0.0.1 w produkcji | zły `GLITCHTIP_DOMAIN` | publiczny adres przed `utworz-projekt.py` |

## Pliki paczki

- `scripts/instancja-proba.sh` — sięgaj po niego, gdy potrzebna jest działająca instancja do prób
  (kopia, klaster PostgreSQL, migracje, WWW, pracownik) i jej zatrzymanie.
- `scripts/utworz-projekt.py` — wejście dla `glitchtip-manage shell`: organizacja, projekt i DSN
  bez kreatora WWW.
- `scripts/wyslij-blad.py` — wysyła wyjątek przez SDK Sentry, żeby sprawdzić cały łańcuch.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glitchtip-manage` · danaco-id-0271 · plik `SKILL.md`
