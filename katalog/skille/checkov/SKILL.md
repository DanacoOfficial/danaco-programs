---
name: checkov
description: "Wykrywa błędy konfiguracji w infrastrukturze jako kodzie: Terraform, CloudFormation, Kubernetes, Helm, Dockerfile, GitHub Actions, Serverless (checkov 3.3.20). Setki wbudowanych reguł bezpieczeństwa i zgodności, własne reguły, wynik tekst, JSON, SARIF, JUnit, filtrowanie po identyfikatorach CKV i poziomie ważności. Używaj, gdy pada: audyt bezpieczeństwa Terraform lub Kubernetes, kontrola w CI dla konfiguracji infrastruktury, sprawdź Dockerfile pod kątem dobrych praktyk. Podatności w obrazach i pakietach systemowych skanuje trivy, a lint samego Dockerfile robi hadolint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie checkov; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0058
  program: checkov
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "3.3.20"
---

# checkov — statyczna analiza infrastruktury jako kodu

`checkov` czyta pliki konfiguracji infrastruktury (Terraform, Kubernetes, Dockerfile, GitHub Actions
i inne), dopasowuje wbudowane reguły bezpieczeństwa i zgodności i zgłasza naruszenia z
identyfikatorem (`CKV_...`), plikiem i linią. Analizuje pliki, a nie stan działającej chmury.

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| błędy konfiguracji IaC (Terraform, K8s, Dockerfile) | `checkov` |
| podatności w obrazach kontenerów i pakietach | `trivy` |
| lint składni i dobrych praktyk Dockerfile | `hadolint` |
| bezpieczeństwo workflow GitHub Actions | `zizmor` (głębiej), `checkov` (podstawy) |

## 2. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-d KATALOG` | skan całego katalogu rekurencyjnie |
| `-f PLIK` | skan jednego pliku |
| `-o cli\|json\|sarif\|junitxml` | format wyniku |
| `--compact` | krótszy wynik tekstowy (bez bloków kodu) |
| `--quiet` | tylko naruszenia, bez przechodzących reguł |
| `--check CKV_...` / `--skip-check CKV_...` | ogranicz lub pomiń wskazane reguły |
| `--framework terraform,dockerfile` | ogranicz do wybranych typów |
| `--soft-fail` | kod wyjścia 0 mimo naruszeń |

Kod wyjścia: 0 — brak naruszeń (albo `--soft-fail`); 1 — są naruszenia.

## 3. Praca z wynikiem

Checkov ma setki reguł, więc pierwszy przebieg na realnym projekcie zwraca dużo trafień. Filtruj
`--check`/`--skip-check` i poziom ważności, a reguły świadomie pomijane dokumentuj komentarzem
`#checkov:skip=CKV_...:powód` w pliku. „Brak naruszeń” znaczy tylko zgodność z regułami checkova, nie
pełne bezpieczeństwo środowiska.

## 4. Przepisy

Uruchamiaj w pustym katalogu.

### Przepis 1: wersja

```bash przepis
checkov --version
# oczekiwane: 3.3.20
```

### Przepis 2: naruszenie w Dockerfile

```bash przepis
cat > Dockerfile <<'EOF'
FROM alpine:3.19
RUN echo "aplikacja"
EOF
checkov -f Dockerfile --compact --quiet > wynik.txt 2>&1 || true
grep -q 'FAILED' wynik.txt && echo wykryto-naruszenie
# oczekiwane: wykryto-naruszenie
# limit: 300
```

Dockerfile bez instrukcji `USER` i `HEALTHCHECK` narusza reguły `CKV_DOCKER_3` i `CKV_DOCKER_2`.

### Przepis 3: wynik JSON z identyfikatorami reguł

```bash przepis
cat > Dockerfile <<'EOF'
FROM alpine:3.19
RUN echo "aplikacja"
EOF
checkov -f Dockerfile -o json > wynik.json 2>/dev/null || true
grep -q '"check_id": "CKV_DOCKER_3"' wynik.json && echo json-ma-regule
# oczekiwane: json-ma-regule
# limit: 300
```

### Przepis 4: poprawiona konfiguracja przechodzi regułę

```bash przepis
cat > Dockerfile <<'EOF'
FROM alpine:3.19
RUN echo "aplikacja"
USER 1001
EOF
checkov -f Dockerfile --check CKV_DOCKER_3 --compact > wynik.txt 2>&1 || true
grep -q 'PASSED' wynik.txt && echo regula-przeszla
# oczekiwane: regula-przeszla
# limit: 300
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ogromny raport na realnym projekcie | setki reguł domyślnie | `--check`/`--skip-check`, poziom ważności |
| kod wyjścia 1 w CI mimo akceptacji | każde naruszenie daje kod 1 | `--soft-fail` albo `#checkov:skip=` z powodem |
| checkov niczego nie znalazł w działającej chmurze | analizuje pliki, nie stan chmury | uzupełnij o audyt środowiska |
| wolny pierwszy przebieg | ładowanie wszystkich frameworków | `--framework` ogranicza zakres |

## 6. Weryfikacja wyniku

1. `checkov --version` wypisuje 3.3.20.
2. Dla znanego naruszenia raport zawiera identyfikator `CKV_...` i stan FAILED; kod wyjścia 1.
3. W automatyzacji czytaj `-o json` (pole `check_id`), nie tekst konsoli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `checkov` · danaco-id-0058 · plik `SKILL.md`
