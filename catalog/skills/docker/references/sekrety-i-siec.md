---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/sekrety-i-siec.md
temat: "Sekrety poza obrazem, wolumeny, sieci i prawa w kontenerze"
---

# Sekrety, wolumeny i sieci

## Kiedy czytać ten plik

Sięgnij po ten plik: gdy usługa potrzebuje hasła, klucza lub tokenu, zapisuje dane albo łączy się z inną usługą. Model chętnie
wpisuje `ENV HASLO=...` do Dockerfile lub `environment:` do compose; obie drogi zostawiają sekret w obrazie albo w
`docker inspect`.

## Sekrety

| Droga | Gdzie sekret zostaje | Werdykt |
|---|---|---|
| `ENV`, `ARG` w Dockerfile | w historii warstw (`docker history`) i w obrazie | zakazane |
| `environment:` w compose | w `docker inspect` (`Config.Env`) i w liście procesów | tylko ustawienia nietajne |
| `secrets:` z `file:` | plik tmpfs `/run/secrets/NAZWA`, poza obrazem | wzorzec |
| zmienna `NAZWA_PLIK` wskazująca ten plik | aplikacja czyta plik przy starcie | wzorzec zgodny z obrazami `postgres`, `mariadb` (`POSTGRES_PASSWORD_FILE`) |
| `RUN --mount=type=secret` przy budowie | tylko podczas jednego `RUN` | dla sekretów potrzebnych w trakcie budowy (obsługuje buildah; patrz `budowa-i-pamiec.md`) |

Dowód, że sekretu nie ma w obrazie: `docker history --no-trunc OBRAZ | grep -ci haslo` zwraca 0, a
`trivy image --scanners secret OBRAZ` nie zgłasza trafień. Sekret w pliku na hoście: katalog `0700`, plik `0444`
(powód w `compose-stos.md`, pułapka 1), plik spoza repozytorium i spoza `.dockerignore` kontekstu (`sekrety` wpisane w
`.dockerignore`). Wartości sekretów nie trafiają do dzienników, raportów ani odpowiedzi; sprawdzasz obecność i długość.

Wyciek, który już się zdarzył (sekret w warstwie): obraz uznajesz za skompromitowany, sekret za wycofany — usunięcie
warstwy nic nie zmienia, bo ktoś mógł obraz pobrać.

## Wolumeny

- Dane trwałe tylko w wolumenach nazwanych (`dane-pamieci:/data`). Zapis do warstwy kontenera ginie z kontenerem.
- `read_only: true` w usłudze wymusza, żeby wszystko, co usługa zapisuje, miało wolumen lub `tmpfs: [/tmp]`. To
  najszybszy test, czy znasz wszystkie miejsca zapisu.
- Bind mount (`./konfiguracja:/etc/usluga:ro`) tylko dla konfiguracji, zawsze `:ro`.
- Właściciel danych w wolumenie musi zgadzać się z numerem `USER` w obrazie; objaw niezgodności to `permission denied`
  przy zapisie w pierwszej sekundzie działania.
- Kopie zapasowe wolumenów zlecasz tylko wtedy, gdy zatwierdzona automatyzacja lub plan je przewiduje; sam ich nie tworzysz.

## Sieci

| Cel | Zapis |
|---|---|
| zaplecze bez wyjścia do internetu | `networks: { backend: { internal: true } }`; sprawdzone: `wget` z kontenera zaplecza kończy się `Network unreachable` |
| usługa widoczna dla proxy, baza nie | usługa w `frontend` i `backend`, baza tylko w `backend` |
| adresy usług | po nazwie usługi (`pamiec:6379`), nigdy po adresie IP kontenera |
| port dla człowieka lub proxy | `127.0.0.1:PORT:PORT`; publiczny dostęp przez `caddy` |

Opublikowany port obchodzi reguły `ufw` (docker dodaje własne łańcuchy), dlatego port bez adresu lokalnego jest wystawiony
na świat, nawet gdy zapora go blokuje. Demony na danaco-nexus i danaco-kvm-gra2 mają domyślny adres `127.0.0.1`, ale plik
z `0.0.0.0:...` ten domyślny adres nadpisuje.

## Prawa w kontenerze

`cap_drop: [ALL]` i dopiero potem `cap_add` tylko dla tego, co usługa udowodni, że potrzebuje (np. `NET_BIND_SERVICE`
dla portu poniżej 1024 — prościej port 8080 i mapowanie). `no-new-privileges:true`, `read_only: true`, `pids_limit`,
`mem_limit`. Nigdy `privileged: true`, montowanie `/var/run/docker.sock` ani `network_mode: host` bez polecenia
Właściciela: gniazdo dockera to uprawnienia roota na hoście.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/sekrety-i-siec.md`
