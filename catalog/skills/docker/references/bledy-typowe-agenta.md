---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi albo robi źle przy obrazach i stosach: złe i dobre zapisy, kolejność diagnozy"
---

# Błędy typowe agenta przy Dockerze

## Kiedy czytać ten plik

Sięgnij po ten plik: po napisaniu Dockerfile lub compose, zanim ogłosisz gotowość. Każdy punkt to wzorzec z pierwszych wersji
pisanych z głowy.

## 1. Jeden etap z kompilatorem

Złe: `FROM golang:1.24` + `go build` + `CMD`. Wynik zmierzony: 1,44 GB i 8505 podatności. Dobre: trzy etapy do `scratch`
(8,7 MB, 13 podatności). Naprawa: `dockerfile-wieloetapowy.md`.

## 2. Praca jako root i brak kontroli zdrowia

Złe: brak `USER`, brak `HEALTHCHECK`. `hadolint` tego nie zgłasza; `trivy config` tak (DS-0002, DS-0026). Dobre: `USER 10001`
i podkomenda `zdrowie` w aplikacji. Nie poprzestawaj na jednym narzędziu kontroli.

## 3. `CMD` w formie powłoki

Złe: `CMD /usluga` albo `CMD npm start`. Dobre: `ENTRYPOINT ["/usluga"]`. Powód: PID 1 i sygnały zatrzymania (hadolint DL3025).

## 4. Sekret w `ENV`, `ARG` lub `environment:`

Złe: `ENV HASLO=...`, `environment: [HASLO=...]`. Zostaje w warstwach i w `docker inspect`. Dobre: `secrets:` z pliku i
zmienna `HASLO_PLIK`. Dowód braku: `docker history --no-trunc | grep -ci`, `trivy image --scanners secret`.

## 5. Sekret z plikiem 0600 i użytkownik numeryczny

Objaw: `Restarting (1)`, w dzienniku `permission denied` na `/run/secrets/...`. Przyczyna: plik zachowuje właściciela i prawa
hosta. Dobre: `0444` w katalogu `0700` albo `user:` zgodny z właścicielem. To zdarzyło się przy pomiarze w tej paczce.

## 6. `depends_on` bez warunku zdrowia

Złe: `depends_on: [pamiec]`. Usługa startuje, zanim zaplecze przyjmie połączenia. Dobre: `condition: service_healthy` i
`healthcheck:` w zapleczu. Ten sam błąd po drugiej stronie: warunek `service_healthy` na usłudze bez `healthcheck` kończy
się błędem konfiguracji.

## 7. Kod przed zależnościami

Złe: `COPY . .` jako pierwsza instrukcja. Każda zmiana pliku unieważnia pobieranie zależności. Dobre: manifest, instalacja,
dopiero kod, plus `.dockerignore`.

## 8. Wymyślone opcje silnika budowy

Złe: `RUN --mount=type=cache` lub `# syntax=docker/dockerfile:1` pod `docker build`, bo „tak się robi w BuildKit”.
Na tym serwerze nie ma `buildx`; `DOCKER_BUILDKIT=1` kończy się błędem. Dobre: sprawdź `docker buildx version`, a pamięć
kompilatora uzyskaj w `buildah build --layers` (`budowa-i-pamiec.md`).

## 9. Skan tylko „jakiegoś” obrazu i ignorowanie wyniku

Złe: `trivy image` na obrazie bazowym, a liczbę podatności odczytana z tabeli bez statusów. Dobre: skan zbudowanego obrazu,
filtr `--ignore-unfixed --severity HIGH,CRITICAL` jako kontrola, pełna liczba w raporcie, wersja kompilatora podbita do
łatki, gdy podatności siedzą w `stdlib` (`gobinary`). Trivy domyślnie kończy się kodem 0 — kontrola wymaga `--exit-code 1`.

## 10. Port bez adresu

Złe: `"8080:8080"`. Dobre: `"127.0.0.1:8080:8080"`; publiczny dostęp przez `caddy`. Port opublikowany przez docker omija `ufw`.

## 11. „Zbudowało się” jako dowód

Złe: raport „obraz zbudowany, stos uruchomiony”. Dobre: stan `healthy`, odpowiedź usługi, potwierdzenie wczytania sekretu,
brak wyjścia zaplecza do internetu (`przeplyw-pracy.md`, krok 6).

## 12. Zostawione obiekty próbne i niezamierzone zmiany produkcji

Złe: kontenery, woluminy i obrazy próby w demonie po zakończeniu; `docker system prune` „dla porządku”. Dobre: nazwy z
prefiksem, `compose -p NAZWA down -v`, `docker rmi` tylko własnych; `prune`, `rm`, `stop` na cudzych obiektach tylko na polecenie
Właściciela. Przed `down -v` wypisz, jakie woluminy znikną.

## 13. Obraz `latest` i brak przypięcia

Złe: `FROM node:latest`, `image: postgres`. Dobre: tag wersji (`node:24-alpine`), w produkcji digest. Wynik budowy z `latest`
zmienia się bez zmiany pliku.

## Kolejność diagnozy, gdy stos nie wstaje

1. `docker compose -p P ps -a` — który kontener i w jakim stanie.
2. `docker logs --tail 50 KONTENER` — pierwszy błąd, nie ostatni.
3. `docker inspect --format '{{.State.ExitCode}} {{.State.OOMKilled}} {{json .State.Health}}' KONTENER` — kod, pamięć, kontrola zdrowia.
4. Uprawnienia: właściciel pliku/wolumenu a `USER` obrazu (punkt 5).
5. Sieć: czy nazwa usługi się rozwiązuje (`docker compose exec usluga getent hosts pamiec`; w `scratch` brak powłoki, więc test z kontenera zaplecza).
6. Dopiero potem zmiana pliku; po zmianie powtórz pomiar.

Szczegóły stanów i kodów wyjścia: `diagnoza-kontenerow.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/bledy-typowe-agenta.md`
