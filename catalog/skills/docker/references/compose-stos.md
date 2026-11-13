---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/compose-stos.md
temat: "Stos Compose: zależności ze zdrowiem, sieci, wolumeny, ograniczenia, uruchomienie próbne i pułapki"
---

# Stos Compose z zależnościami i kontrolą zdrowia

## Kiedy czytać ten plik

Sięgnij po ten plik: przy pisaniu `compose.yaml` dla usługi z bazą, pamięcią podręczną lub kolejką oraz przy każdym „stos nie wstaje
poprawnie”. Wzorzec: `assets/compose-wzorzec.yaml` (usługa Go + valkey), uruchomiony i sprawdzony 10.10.2026.
Diagnozę stosów działających na serwerach opisuje `compose-i-danaco-kvm-gra2.md`.

## Co ma każdy stos

| Element | Zapis | Dlaczego |
|---|---|---|
| zależność na zdrowie | `depends_on: { pamiec: { condition: service_healthy } }` | samo `depends_on` czeka tylko na start procesu, nie na gotowość |
| kontrola zdrowia zaplecza | `healthcheck` z poleceniem klienta (`valkey-cli ping`, `pg_isready`) | bez niej warunek `service_healthy` nie ma czego sprawdzać |
| `start_period` | 2–10 s | błędy z okresu rozruchu nie liczą się do `retries` |
| polityka restartu | `restart: unless-stopped` | wstaje po restarcie demona, ale nie po ręcznym `stop` |
| ograniczenia | `mem_limit`, `pids_limit`, `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges` | błąd jednej usługi nie zabiera hosta; zapis tylko do wolumenów |
| port tylko lokalny | `"127.0.0.1:18081:8080"` | publiczny dostęp daje `caddy`; port bez adresu bywa wystawiony mimo `ufw` |
| sieć zaplecza | `backend: { internal: true }` | zaplecze nie ma wyjścia do internetu |
| wolumen nazwany | `dane-pamieci:/data` | dane przeżywają `down`; bind mount tylko dla konfiguracji do odczytu |
| obraz z tagiem | `valkey/valkey:9-alpine` | bez `latest` |

## Uruchomienie próbne (zmierzone)

```bash
cd KATALOG_STOSU
mkdir -p sekrety && printf 'haslo-proby' > sekrety/haslo_bazy.txt && chmod 0444 sekrety/haslo_bazy.txt
OBRAZ_USLUGI=k4-po docker compose -p k4-proba config --quiet
OBRAZ_USLUGI=k4-po docker compose -p k4-proba up -d --wait
curl -s 127.0.0.1:18081/                     # sekret wczytany: true
docker compose -p k4-proba ps --format '{{.Service}} {{.Status}}'
docker compose -p k4-proba exec -T pamiec wget -q -T2 -O- http://1.1.1.1   # Network unreachable
OBRAZ_USLUGI=k4-po docker compose -p k4-proba down -v
```

Przebieg zmierzony: `pamiec` zdrowa po około 5 s, `usluga` zdrowa po około 14 s (czekała na zdrowie zaplecza i własną
kontrolę), zaplecze bez wyjścia do sieci, po `down -v` zero woluminów i sieci projektu. Nazwa projektu `-p k4-proba` nadaje
prefiks wszystkim obiektom, więc sprzątanie jest jednym poleceniem.

## Pułapki, na które wpadł pomiar

1. **Sekret z plikiem 0600 nie działa dla użytkownika numerycznego.** Plik z `secrets: file:` jest montowany z prawami
   i właścicielem hosta. Usługa działająca jako 10001 dostała `permission denied`, wpadła w pętlę restartów
   (`Restarting (1)`), a `up --wait` zakończył się komunikatem `container ... is unhealthy`. Naprawa: plik `0444` w katalogu
   `0700` (czytelny tylko dla konta wdrażającego) albo `user:` ustawiony na właściciela pliku. Diagnoza: `docker logs --tail 5`.
2. **`up -d --wait` zwraca błąd, jeśli usługa jeszcze się rozgrzewa** i `start_period` jest krótszy niż rozruch. Zwiększ
   `start_period`, zamiast dodawać `sleep`.
3. **`docker compose config` rozwija zmienne.** Z `${OBRAZ:?komunikat}` brak zmiennej kończy się czytelnym błędem; nie
   wpisuj wartości domyślnych dla sekretów i nazw obrazów produkcyjnych.
4. **`docker build` w tym środowisku używa starszego silnika budowy** (patrz `budowa-i-pamiec.md`); `build:` w compose
   dziedziczy to ograniczenie: bez `--mount=type=cache`, bez składni `# syntax=`.
5. **Kolejność wyłączania.** `down` bez `-v` zostawia wolumeny; `down -v` kasuje dane baz — na stosach produkcyjnych
   nigdy bez polecenia Właściciela.
6. **Zmiana `command` lub `healthcheck`** odtwarza kontener przy `up`; zmiana samego pliku sekretu nie — `up --force-recreate`
   tylko dla własnego projektu.

## Pliki kilku środowisk

Jeden `compose.yaml` z ustawieniami wspólnymi plus `compose.produkcja.yaml` z różnicami, łączone `-f a -f b`. Zmienne
środowiskowe tylko dla ustawień nietajnych (`.env` obok pliku). Sprawdzenie wyniku złożenia: `docker compose -f a -f b config`.
Wdrożenie stosu na wiele maszyn lub konfigurację hosta opisuje `ansible-playbook`; ruch z internetu kieruje `caddy`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/compose-stos.md`
