---
name: tofu
description: "OpenTofu 1.13.1 (polecenie tofu, otwarty fork Terraform): infrastruktura jako kod z plików .tf i .tofu — init z rejestrem dostawców OpenTofu, validate, fmt, plan zapisany do pliku, apply dokładnie tego planu, destroy, output, state, zmienne, wykrywanie dryfu kodem wyjścia planu. Używaj zawsze, gdy trzeba postawić albo zmienić infrastrukturę opisaną w plikach Terraform lub OpenTofu, sprawdzić planem zmiany przed wdrożeniem, wykryć różnicę między kodem a stanem, sformatować i zwalidować pliki .tf albo zweryfikować pliki zgłoszone przez checkov lub trivy. Terraform na serwerze nie jest zainstalowany — tofu go zastępuje."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0351
  program: tofu
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.13.1"
---

# tofu

OpenTofu porównuje trzy rzeczy: kod (`.tf`), stan (`terraform.tfstate`) i rzeczywiste zasoby.
Plan pokazuje różnicę, apply ją usuwa. Zawsze zapisuj plan do pliku i stosuj dokładnie ten plik —
między planem a apply nic się nie zmieni, a w raporcie masz dowód, co zostało wykonane.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tofu` → nakładka `bin/tofu` → `devops/opentofu/program/tofu` |
| wersja | `OpenTofu v1.13.1 on linux_amd64` |
| dostawcy | rejestr `registry.opentofu.org` (np. `hashicorp/local` 2.9.1 pobrany w 2,6 s) |
| pamięć wtyczek | nakładka ustawia `TF_PLUGIN_CACHE_DIR` w katalogu konta — kolejne `init` nie pobierają ponownie |
| stan | `terraform.tfstate` w katalogu projektu (lokalny backend) |

Kiedy co innego: skan bezpieczeństwa plików `.tf` bez wdrożenia — `checkov`, `trivy`; zasoby w
klastrze Kubernetes — `kubectl`, `helm`; lokalny klaster do prób — `kind`; konfiguracja serwerów
(pakiety, pliki, usługi) — `ansible`; rekordy DNS jako kod — `dnscontrol`.

## Przepisy

### Pętla pracy bez dostawców zewnętrznych

```bash przepis
cp "$SKILL_DIR/assets/zmienne-i-wyjscia.tf" main.tf
tofu init -input=false -no-color > /dev/null
tofu validate -no-color
tofu plan -input=false -no-color -out=plan.tfplan | grep '^Plan:'
tofu apply -input=false -no-color plan.tfplan > /dev/null
tofu output -raw znacznik; echo
tofu state list
# oczekiwane: Success! The configuration is valid.
# oczekiwane: Plan: 1 to add, 0 to change, 0 to destroy.
# oczekiwane: aplikacja-test-1.4.2
# oczekiwane: terraform_data.wersja
```

`terraform_data` to wbudowany zasób bez dostawcy — dobry do prób logiki zmiennych i wyjść.
`apply plan.tfplan` nie pyta o potwierdzenie, bo plan był już zatwierdzony; `apply` bez pliku
pyta interaktywnie i zawiesza skrypt (chyba że świadomie dasz `-auto-approve`).

### Dryf: kod wyjścia planu

```bash przepis
printf 'variable "srodowisko" {\n  default = "test"\n}\n\nresource "terraform_data" "wersja" {\n  input = "aplikacja-${var.srodowisko}"\n}\n' > main.tf
tofu init -input=false -no-color > /dev/null
tofu apply -auto-approve -input=false -no-color > /dev/null
tofu plan -detailed-exitcode -input=false -no-color > /dev/null && echo "bez zmian"
tofu plan -detailed-exitcode -input=false -no-color -var srodowisko=prod > /dev/null || echo "kod=$?"
# oczekiwane: bez zmian
# oczekiwane: kod=2
```

`-detailed-exitcode`: 0 — zgodne, 1 — błąd, 2 — są zmiany. W kontroli w CI albo w zadaniu
cyklicznym kod 2 oznacza dryf (ktoś zmienił zasób ręcznie albo kod się zmienił).

### Formatowanie i kontrola stylu

```bash przepis
printf 'resource "terraform_data" "a" {\ninput = "x"\n    triggers_replace = ["1"]\n}\n' > main.tf
tofu fmt -check -no-color || echo "kod=$?"
tofu fmt -no-color
tofu fmt -check -no-color && echo "sformatowane"
# oczekiwane: main.tf
# oczekiwane: kod=3
# oczekiwane: sformatowane
```

`fmt -check` niczego nie zmienia i kończy się kodem 3, gdy plik wymaga formatowania; `fmt` (także z
`-diff`) zapisuje zmiany w plikach. Przed oddaniem kodu: `fmt -check -recursive` i `validate`.

### Dostawca z rejestru i wykrycie ręcznej zmiany zasobu

```bash przepis
# limit: 240
cp "$SKILL_DIR/assets/dostawca-local.tf" main.tf
tofu init -input=false -no-color | grep -o 'Installed hashicorp/local v[0-9.]*'
tofu apply -auto-approve -input=false -no-color | grep '^Apply complete'
echo "SRODOWISKO=recznie" > app.env
tofu plan -input=false -no-color | grep '^Plan:'
ls .terraform.lock.hcl
# oczekiwane: Installed hashicorp/local v
# oczekiwane: Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
# oczekiwane: Plan: 1 to add, 0 to change, 0 to destroy.
# oczekiwane: .terraform.lock.hcl
```

Ręczna zmiana pliku zarządzanego przez kod wraca w planie jako zasób do odtworzenia. Plik
`.terraform.lock.hcl` przypina wersje i sumy dostawców — commituj go razem z kodem.

## Stan i sekrety

- `terraform.tfstate` jest źródłem prawdy i zawiera wartości zasobów, także hasła i klucze. Nie
  commituj go do repozytorium; dla zespołu użyj backendu zdalnego (`s3`, `pg`) z blokadą.
- Stanu nie edytuj ręcznie: `tofu state list`, `state show`, `state mv` (zmiana nazwy w kodzie),
  `state rm` (zasób wyjęty spod zarządzania), `import` (istniejący zasób pod zarządzanie).
- Klucze dostawców podawaj zmiennymi środowiskowymi albo `TF_VAR_nazwa`; zmienne wrażliwe oznacz
  `sensitive = true`. Nie wpisuj ich w `.tf` ani `terraform.tfvars` w repozytorium.
- OpenTofu umie szyfrować stan i plan (blok `terraform { encryption { … } }`) — dla stanu z
  sekretami klienta ustaw klucz z pliku poza repozytorium.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt wisi na `Do you want to perform these actions?` | `apply` bez pliku planu | `apply plan.tfplan` albo `-auto-approve` |
| `Error: Inconsistent dependency lock file` | zmiana dostawców bez `init` | `tofu init -upgrade` i commit lock file |
| kolory `[0m` w dzienniku | wyjście dla terminala | `-no-color` |
| plan chce odtworzyć zasób, choć kod bez zmian | ręczna zmiana zasobu (dryf) | zdecyduj: przywróć kodem albo przenieś zmianę do kodu |
| `fmt -diff` zmienił pliki | `fmt` zawsze zapisuje | do kontroli `fmt -check` |
| przykład z sieci używa `terraform` | inna nazwa polecenia | `tofu` przyjmuje te same podpolecenia i pliki `.tf` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/zmienne-i-wyjscia.tf` | najmniejszy kod ze zmienną, zasobem `terraform_data` i wyjściem — próba pętli init, plan, apply bez sieci |
| `assets/dostawca-local.tf` | wzór bloku `required_providers` z przypiętą wersją i zasobem `local_file` z prawami 0600 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tofu` · danaco-id-0351 · plik `SKILL.md`
