---
name: opentofu
description: "Zarządzanie infrastrukturą jako kodem poleceniem `tofu` (OpenTofu, otwarty fork Terraform): init, plan, apply, destroy, state i workspace na plikach .tf/.tofu. Sięgaj przy „postaw infrastrukturę”, „terraform/opentofu plan”, „wdroż zasoby chmurowe”, „zarządzaj stanem”, a także gdy skanery checkov/trivy zgłaszają pliki .tf, które trzeba zweryfikować planem. Kompatybilny z modułami i dostawcami Terraform, licencja MPL-2.0."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# opentofu (tofu) — infrastruktura jako kod

## 1. Do czego i kiedy
`tofu` to OpenTofu — otwarty, zgodny z Terraform silnik infrastruktury jako kodu (MPL-2.0).
Czyta pliki `.tf`/`.tofu`, buduje graf zasobów i doprowadza infrastrukturę do stanu opisanego
w kodzie. Używaj zamiast Terraform (którego na serwerze nie ma), również do weryfikacji planem
plików Terraform wskazanych przez `checkov` i `trivy`.

## 2. Pętla pracy
```sh
tofu init                 # pobiera dostawców i moduły (pamięć wtyczek w koncie)
tofu fmt -recursive       # formatuje pliki .tf
tofu validate             # sprawdza składnię i spójność
tofu plan -out=plan.tfplan
tofu apply plan.tfplan    # wykonuje dokładnie zaplanowane zmiany
tofu destroy              # usuwa zasoby
```
Stan (`terraform.tfstate`) powstaje w katalogu projektu — to dane wrażliwe, trzymaj je poza
repozytorium publicznym i rozważ backend zdalny (`s3`, `pg`). Pamięć wtyczek jest przekierowana
na konto (`TF_PLUGIN_CACHE_DIR` w `/danaco-nexus/danaco-cache/konta/<konto>`), więc `init` nie pobiera dostawców
drugi raz.

## 3. Pułapki
- `apply` bez pliku planu pyta interaktywnie o potwierdzenie; w skryptach używaj zapisanego planu
  albo `-auto-approve` (świadomie).
- Stan to źródło prawdy OpenTofu — ręczna zmiana zasobów w chmurze powoduje dryf; używaj
  `tofu plan` do wykrycia różnic, nie edytuj `tfstate` ręcznie.
- Moduły i dostawcy Terraform działają, ale rejestr domyślny to rejestr OpenTofu
  (`registry.opentofu.org`).
- Sekrety (klucze dostawców) podawaj przez zmienne środowiskowe lub `sops`, nigdy w `.tf`
  w repozytorium.

## 4. Powiązane
`checkov`, `trivy` (skan plików IaC), `cosign`/`syft` (łańcuch dostaw), `kubectl`/`helm` (wdrożenia).
Wersja: OpenTofu 1.13.1.
