---
name: helm
description: "Menedżer wykresów Kubernetes Helm 4.3.0: tworzy i sprawdza wykresy (create, lint, template), renderuje manifesty z wartościami bez klastra, pakuje wykres do .tgz, instaluje, aktualizuje i wycofuje wydania (install, upgrade --install, rollback, history), pobiera wykresy z repozytoriów i rejestrów OCI. Używaj zawsze, gdy zadanie brzmi zainstaluj aplikację z wykresu Helm, helm upgrade, wycofaj wydanie, przygotuj wykres dla klienta, wyrenderuj szablony z values.yaml, sprawdź wykres przed wdrożeniem. Pojedyncze manifesty stosuje kubectl, klaster prób stawia kind."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka z katalogami Helm i KUBECONFIG konta); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0278
  program: helm
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.3.0"
---

# helm

Helm 4 renderuje szablony Go z wartościami do manifestów Kubernetes i zapisuje każde wdrożenie jako
wersjonowane wydanie (sekret w przestrzeni nazw), które można aktualizować i wycofywać.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `helm` → nakładka `/danaco-nexus/danaco-programs/bin/helm` → `devops/helm/program/helm` |
| wersja | v4.3.0 (go1.27.1, klient Kubernetes v1.37) |
| katalogi | `HELM_CACHE_HOME`, `HELM_CONFIG_HOME`, `HELM_DATA_HOME` w `/danaco-nexus/danaco-cache/konta/<konto>/helm/` (`helm env`) |
| klaster | `KUBECONFIG` konta albo `--kubeconfig`; próby na jednorazowym klastrze `kind` |

Kiedy co innego: pojedyncze manifesty, logi i diagnoza podów — `kubectl`; nakładki bez szablonów —
`kubectl kustomize`; klaster prób — `kind`; infrastruktura w chmurze — `tofu`.

## Cykl pracy z wykresem

1. `helm create nazwa` albo własny katalog: `Chart.yaml`, `values.yaml`, `templates/`.
2. `helm lint wykres` — błędy składni i brakujące pola (ostrzeżenie o `icon` jest informacyjne).
3. `helm template wydanie wykres -f values-klient.yaml` — przejrzyj wynik, zanim dotknie klastra.
4. `helm upgrade --install wydanie wykres -n app --create-namespace -f values-klient.yaml --wait` —
   jedno polecenie do pierwszej instalacji i aktualizacji.
5. `helm history wydanie -n app`, w razie problemu `helm rollback wydanie NUMER -n app`.

Wartości wrażliwe (hasła, tokeny) nie trafiają do `values.yaml` w repozytorium: przekazuj je plikiem
spoza repozytorium (`-f sekrety.yaml`) albo istniejącym sekretem Kubernetes.

## Przepisy

### Wersja

```bash przepis
helm version --short
# oczekiwane: v4.3.0
```

### Nowy wykres i lint

```bash przepis
helm create sklep > /dev/null
ls sklep/templates | grep -E 'deployment|service.yaml'
helm lint sklep
# oczekiwane: deployment.yaml
# oczekiwane: 1 chart(s) linted, 0 chart(s) failed
```

### Renderowanie z wartościami i wymagane pole

Wykres wzorcowy z `assets/ustawienia` ma pole `waluta` oznaczone `required`.

```bash przepis
cp -r "$SKILL_DIR/assets/ustawienia" .
helm template sklep ustawienia --set waluta=EUR | grep -E 'name:|waluta:'
helm template sklep ustawienia --set waluta= > blad.txt 2>&1 || grep -o 'podaj waluta' blad.txt
# oczekiwane: name: sklep-ustawienia
# oczekiwane: waluta: "EUR"
# oczekiwane: podaj waluta
```

### Pakowanie wykresu

```bash przepis
cp -r "$SKILL_DIR/assets/ustawienia" .
helm package ustawienia
helm show chart ustawienia-0.1.0.tgz | grep -E '^(name|version):'
# oczekiwane: ustawienia-0.1.0.tgz
# oczekiwane: version: 0.1.0
```

### Instalacja, aktualizacja i wycofanie na klastrze kind

```bash przepis
# limit: 400
cp -r "$SKILL_DIR/assets/ustawienia" .
bash "$SKILL_DIR/scripts/klaster-prob.sh" start helm-prob
export KUBECONFIG="$PWD/kubeconfig-helm-prob"
helm upgrade --install sklep ustawienia -n sklep --create-namespace --wait > /dev/null
helm upgrade sklep ustawienia -n sklep --set waluta=EUR > /dev/null
echo "po aktualizacji: $(kubectl -n sklep get cm sklep-ustawienia -o jsonpath='{.data.waluta}')"
helm rollback sklep 1 -n sklep
echo "po wycofaniu: $(kubectl -n sklep get cm sklep-ustawienia -o jsonpath='{.data.waluta}')"
helm history sklep -n sklep | tail -1
bash "$SKILL_DIR/scripts/klaster-prob.sh" stop helm-prob
# oczekiwane: po aktualizacji: EUR
# oczekiwane: po wycofaniu: PLN
# oczekiwane: Rollback to 1
```

Wycofanie tworzy nowe wydanie (numer 3) z treścią wydania 1 — historia się nie skraca.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `cannot re-use a name that is still in use` | `install` na istniejącym wydaniu | `upgrade --install` |
| zmiana wartości nie działa po `upgrade` | wartości z poprzedniego wydania nie są brane | podawaj komplet `-f`, ewentualnie `--reset-then-reuse-values` |
| `another operation is in progress` | przerwane wydanie w stanie pending | `helm history`, potem `helm rollback` do ostatniego `deployed` |
| hasło widoczne w repozytorium | sekret w `values.yaml` | osobny plik wartości spoza repozytorium |
| wdrożono na zły klaster | domyślny kubeconfig konta | `--kubeconfig ./klient.yaml`, `--kube-context` |
| `helm repo add` nie działa offline | repozytoria i OCI wymagają sieci | wykres lokalny albo `.tgz` |

## Pliki paczki

- `assets/ustawienia/Chart.yaml` — metadane wykresu wzorcowego (nazwa, wersja 0.1.0); kopiuj cały katalog `assets/ustawienia/` do prób renderowania i instalacji.
- `assets/ustawienia/values.yaml` — wartości domyślne wzorca (`waluta`, `jezyk`); czytaj, gdy przygotowujesz plik wartości klienta.
- `assets/ustawienia/templates/configmap.yaml` — szablon ConfigMap z `required` i `quote`; wzór pola obowiązkowego w szablonie.
- `scripts/klaster-prob.sh` — `start NAZWA` / `stop NAZWA`: jednorazowy klaster kind z kubeconfig w bieżącym katalogu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `helm` · danaco-id-0278 · plik `SKILL.md`
