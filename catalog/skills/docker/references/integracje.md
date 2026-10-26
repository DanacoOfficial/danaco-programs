---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/integracje.md
temat: "Potok od kodu do wdrożenia: hadolint, docker, trivy, danaco-quality-check, caddy, ansible-playbook, buildah, podman, syft i cosign — kto za co odpowiada"
---

# Integracje: potok obrazu i stosu

## Kiedy czytać ten plik

Sięgnij po ten plik: gdy zlecenie wykracza poza sam Dockerfile (kontrola, skan, wdrożenie, publikacja). Ta paczka nie powtarza
instrukcji sąsiednich programów; wskazuje, w którym miejscu potoku po nie sięgnąć.

| Krok | Program | Co dostajesz | Gdzie szczegóły |
|---|---|---|---|
| 1. kod i testy aplikacji | `danaco-quality-check` | testy, lint, typy dotknięte zmianą, pokrycie i mutanty; obraz buduj dopiero po zaliczonej kontroli | skill `danaco-quality-check` |
| 2. kontrola Dockerfile | `hadolint` | reguły DL i ShellCheck dla `RUN`, bez dockera | skill `hadolint` |
| 3. konfiguracja | `trivy config` | root, brak kontroli zdrowia, błędy w manifestach | skill `trivy` |
| 4. budowa | `docker build` albo `buildah build` | obraz; pamięć kompilatora tylko w `buildah` | `budowa-i-pamiec.md` |
| 5. pomiar | `scripts/pomiar-obrazu.sh` | rozmiar, czas, podatności | `kryteria-jakosci.md` |
| 6. skan obrazu | `trivy image` | CVE z poprawką, `--ignore-unfixed --exit-code 1` jako kontrola | skill `trivy` |
| 7. SBOM i podpis | `syft`, `cosign` | spis składników, podpis obrazu | skille `syft`, `cosign` |
| 8. stos | `docker compose` | usługi, zdrowie, sieci, wolumeny | `compose-stos.md` |
| 9. dostęp z internetu | `caddy` | TLS i odwrotny proxy na `127.0.0.1:port` | skill `caddy` (osobna paczka, tej dziedziny) |
| 10. wdrożenie na maszyny | `ansible-playbook` | powtarzalne wdrożenie plików compose, sekretów i hosta | skill `ansible-playbook` (osobna paczka) |
| 11. diagnoza po wdrożeniu | `docker` (odczyt), `journalctl` | stan, kody wyjścia, OOM | `diagnoza-kontenerow.md` |

## Granice

- `caddy` kieruje ruch publiczny do portu lokalnego usługi. Tu nie konfigurujesz proxy ani certyfikatów; w compose
  zostawiasz `127.0.0.1:PORT:PORT`, a nazwę hosta i port podajesz osobie konfigurującej `caddy`.
- `ansible-playbook` wdraża stos na hosty. Tu przygotowujesz plik compose i listę potrzebnych sekretów (nazwy, nie wartości);
  rozkładanie ich na maszynach, zadania i inwentarz to jego paczka.
- `trivy` odpowiada za skan, tu uruchamiasz go na zbudowanym obrazie i interpretujesz wynik w kontekście Dockerfile
  (obraz bazowy, wersja kompilatora). Szczegóły opcji, wyjątków `.trivyignore` i planu naprawy: skill `trivy`.
- `hadolint` odpowiada za styl i praktyki Dockerfile. Tu: które zgłoszenia nie obejmują `USER`, `HEALTHCHECK` i wartości `ARG`.
- `danaco-quality-check` odpowiada za jakość kodu aplikacji w obrazie. Obraz o dobrych liczbach z kodem bez testów nie jest gotowy.
- `podman` uruchamia jednorazowe kontenery rootless bez demona; `buildah` buduje obrazy w tym samym magazynie.
- Maszyny innych systemów to strefy `danaco-vm`, nie kontenery.
- Diagnoza kontenerów produkcyjnych jest odczytem; `rm`, `stop`, `restart`, `prune` i `compose down` na cudzych obiektach
  to zalecenia dla Właściciela (`zajetosc-i-operacje.md`).

## Wiersz do kontroli w CI

```bash
hadolint --no-color Dockerfile \
  && trivy config -q --exit-code 1 --severity HIGH,CRITICAL . \
  && docker build -t usluga:kandydat . \
  && trivy image -q --cache-backend memory --ignore-unfixed --severity HIGH,CRITICAL --exit-code 1 usluga:kandydat
```

Wiersz z `scripts/kontrola-obrazu.sh` robi to samo na jednym pliku i wypisuje uwagi czytelnie; wersja CI zwraca
kod 1 przy pierwszej uwadze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/integracje.md`
