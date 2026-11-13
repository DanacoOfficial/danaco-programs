---
skill: sops
danaco-id: danaco-id-0087
program: sops
plik: references/production-patterns.md
temat: "Reguły .sops.yaml dla środowisk, kontenery, odebranie dostępu i diagnostyka odszyfrowania"
---

# Wzorce produkcyjne sops

Kiedy czytać ten plik: przy projektowaniu `.sops.yaml` dla kilku środowisk, przy wdrażaniu sekretów do
kontenera, przy odbieraniu dostępu osobie z zespołu i gdy `sops decrypt` nie działa.

## Reguły dla środowisk

```yaml
creation_rules:
  - path_regex: produkcja/.*\.yaml$
    age: age1klucz_produkcji,age1klucz_ci
  - path_regex: staging/.*\.yaml$
    age: age1klucz_staging
  - path_regex: \.(yaml|json|env)$
    age: age1klucz_zespolu
```

- Pierwsza pasująca reguła wygrywa, więc najbardziej szczegółowe ścieżki stoją na górze.
- `sops` szuka `.sops.yaml` w bieżącym katalogu i wyżej; `path_regex` porównuje ścieżkę podaną w wywołaniu.
  Szyfruj z katalogu głównego repozytorium, inaczej reguła z katalogiem nie pasuje.
- Gdy plik `.sops.yaml` istnieje, a żadna reguła nie pasuje, `sops encrypt --age …` też kończy się
  błędem `no matching creation rules found`. Dodaj regułę ogólną na końcu albo wskaż inny plik `--config`.

## Szyfrowanie tylko pól tajnych

`encrypted_regex: '^(haslo|token|klucz_.*)$'` zostawia jawne `host`, `port`, nazwy środowisk; diff w
przeglądzie kodu pokazuje zmianę portu bez odszyfrowania. `unencrypted_regex` działa odwrotnie (wyjątki
od szyfrowania wszystkiego). Gdy nawet nazwy hostów są poufne, nie używaj żadnej z tych opcji.

## Kontener bez jawnych sekretów na dysku

```bash
export SOPS_AGE_KEY_FILE=/run/secrets/age_klucz
sops exec-env /app/sekrety.enc.yaml -- /app/start.sh
```

Obraz zawiera tylko binarkę `sops` i plik zaszyfrowany. Klucz trafia do kontenera jako sekret
orkiestratora (plik), a wartości wyłącznie do środowiska procesu `start.sh`. `exec-file` działa
podobnie, ale podaje programowi tymczasowy plik z odszyfrowaną treścią (`{}` w poleceniu).

## Dodanie i odebranie dostępu

1. Dodanie: dopisz klucz publiczny do reguły w `.sops.yaml` i uruchom `sops updatekeys -y plik`
   z konta, które już ma dostęp. Wartości się nie zmieniają, zmienia się lista zaszyfrowanych kopii
   klucza danych.
2. Odebranie: usuń klucz z reguły, `sops updatekeys -y plik`, potem `sops rotate -i plik` (nowy klucz
   danych). Na koniec zmień same hasła i tokeny u ich wystawców, bo stare wartości zostają w historii
   repozytorium.

## Diagnostyka: nie da się odszyfrować

1. Czy `SOPS_AGE_KEY_FILE` jest ustawiona w tym samym wywołaniu i wskazuje czytelny plik.
2. `age-keygen -y "$SOPS_AGE_KEY_FILE"` daje klucz publiczny; porównaj z `recipient` w sekcji `sops:`
   pliku (`grep recipient plik`). Inny klucz = brak dostępu (kod 128).
3. `sops decrypt --verbose plik` pokazuje, które klucze próbowano.
4. `Could not decrypt with AES_GCM: cipher: message authentication failed` (kod 25) oznacza ręczną
   edycję wartości `ENC[…]`. Przywróć plik z historii git; nie używaj `--ignore-mac` w produkcji.

## age czy sops

| Sytuacja | Program |
|---|---|
| kopia bazy, archiwum, plik binarny | `age` |
| konfiguracja aplikacji z sekretami i zwykłymi ustawieniami w repozytorium | `sops` |
| wiele plików `.env` i `values.yaml` z przeglądem zmian | `sops` |
| jednorazowe przekazanie pliku klientowi | `age` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sops` · danaco-id-0087 · plik `references/production-patterns.md`
