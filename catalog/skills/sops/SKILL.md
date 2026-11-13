---
name: sops
description: "Szyfruje pojedyncze wartości w plikach YAML, JSON, ENV i INI kluczem age, zostawiając nazwy kluczy jawne (SOPS 3.13.3): sekrety projektu w repozytorium git, odczyt jednej wartości, zmiana sekretu bez edytora, wstrzyknięcie sekretów do procesu, dodanie i odebranie dostępu. Używaj zawsze, gdy hasła, tokeny lub klucze API mają leżeć w repozytorium albo w pliku konfiguracyjnym, gdy trzeba odszyfrować sekrety przy wdrożeniu lub obrócić klucz, także gdy użytkownik mówi tylko „zaszyfruj konfigurację”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0087
  program: sops
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "3.13.3"
---

# sops

SOPS szyfruje **wartości** wewnątrz ustrukturyzowanego pliku, a nazwy kluczy i struktura zostają jawne.
Zaszyfrowany plik nadal mówi, jakie sekrety zawiera (`haslo`, `token`), więc przegląd zmian w
repozytorium ma sens, a pojedynczą wartość da się odczytać lub zmienić jednym poleceniem. Na tym
serwerze backendem kluczy jest **age** (lokalny klucz, bez chmurowych KMS).

## Kiedy sops, a kiedy inny program

| Zadanie | Program |
|---|---|
| sekrety w YAML/JSON/ENV/INI trzymane w git | `sops` |
| cały plik binarny, archiwum, zrzut bazy | `age` |
| sprawdzenie, czy sekret nie wyciekł jawnie do repozytorium | `gitleaks`, `trufflehog` |
| baza haseł osób | `keepassxc-cli` |

## Klucze

- `SOPS_AGE_KEY_FILE` wskazuje plik klucza prywatnego age do odszyfrowania. Ustaw ją w tym samym
  wywołaniu lub skrypcie; domyślne `~/.config/sops/age/keys.txt` na tym serwerze nie istnieje.
- Klucz konta: `/danaco-nexus/danaco-cache/accounts/<konto>/klucze/age.txt`, prawa 600, poza repozytorium.
- Odbiorców przy szyfrowaniu wskazuje `.sops.yaml` (`creation_rules`) albo `--age age1…`.

## Polecenia

| Polecenie | Znaczenie |
|---|---|
| `sops encrypt plik.yaml > plik.enc.yaml` | szyfrowanie na standardowe wyjście; `-i` w miejscu |
| `sops decrypt plik.enc.yaml` | odszyfrowanie całości na standardowe wyjście |
| `sops decrypt --extract '["klucz"]' plik` | jedna wartość, bez struktury |
| `sops set plik '["klucz"]' '"wartość"'` | zmiana lub dodanie wartości bez edytora (wartość w JSON) |
| `sops unset plik '["klucz"]'` | usunięcie klucza (podpolecenie; flagi `--unset` nie ma) |
| `sops exec-env plik -- polecenie` | sekrety jako zmienne środowiskowe tylko dla procesu potomnego |
| `sops filestatus plik` | `{"encrypted":true}` albo `false` — kontrola przed commitem |
| `sops updatekeys -y plik` | przeszyfrowanie klucza danych dla odbiorców z aktualnego `.sops.yaml` |
| `sops rotate -i plik` | nowy klucz danych (po odebraniu dostępu) |
| `--input-type`, `--output-type` | `json`, `yaml`, `dotenv`, `ini`, `binary`, gdy rozszerzenie nie wystarcza |

`sops plik` bez podpolecenia otwiera edytor i nie nadaje się do automatyzacji. `sops --version` łączy się
z siecią, by sprawdzić najnowszą wersję; w skryptach dodaj `--disable-version-check`.

## Przepisy

Przepisy tworzą tymczasowy klucz age w katalogu przepisu.

### Przepis 1: szyfrowanie tylko pól tajnych regułą `.sops.yaml`

```bash przepis
age-keygen -o k.txt 2>/dev/null
printf 'host: db.local\nport: 5432\nhaslo: tajne123\ntoken: abc\n' > app.yaml
printf 'creation_rules:\n  - path_regex: \\.yaml$\n    encrypted_regex: "^(haslo|token)$"\n    age: %s\n' "$(age-keygen -y k.txt)" > .sops.yaml
sops encrypt -i app.yaml
grep -E '^(host|haslo):' app.yaml | cut -c1-30
# oczekiwane: host: db.local
# oczekiwane: haslo: ENC[AES256_GCM
```

### Przepis 2: odczyt jednej wartości i zmiana sekretu bez edytora

```bash przepis
age-keygen -o k.txt 2>/dev/null; export SOPS_AGE_KEY_FILE="$PWD/k.txt"
printf 'haslo: stare\ntoken: abc\n' > s.yaml
sops encrypt --age "$(age-keygen -y k.txt)" -i s.yaml
sops set s.yaml '["haslo"]' '"nowe-haslo"'
sops decrypt --extract '["haslo"]' s.yaml; echo
sops unset s.yaml '["token"]'
sops decrypt s.yaml | grep -c token || true
# oczekiwane: nowe-haslo
# oczekiwane: 0
```

### Przepis 3: plik ENV i wstrzyknięcie sekretów do procesu

```bash przepis
age-keygen -o k.txt 2>/dev/null; export SOPS_AGE_KEY_FILE="$PWD/k.txt"
printf 'DB_HASLO=tajne\nAPI_KLUCZ=xyz\n' > app.env
sops encrypt --age "$(age-keygen -y k.txt)" app.env > app.enc.env
grep -c '^sops_' app.enc.env
sops exec-env app.enc.env 'echo "haslo=$DB_HASLO"'
# oczekiwane: haslo=tajne
```

### Przepis 4: kontrola „czy plik jest zaszyfrowany” przed commitem

```bash przepis
age-keygen -o k.txt 2>/dev/null
printf 'haslo: x\n' > jawny.yaml; cp jawny.yaml tajny.yaml
sops encrypt --age "$(age-keygen -y k.txt)" -i tajny.yaml
sops filestatus jawny.yaml; sops filestatus tajny.yaml
# oczekiwane: {"encrypted":false}
# oczekiwane: {"encrypted":true}
```

### Przepis 5: dodanie odbiorcy i brak dostępu obcego klucza

```bash przepis
age-keygen -o k1.txt 2>/dev/null; age-keygen -o k2.txt 2>/dev/null
printf 'haslo: wspolne\n' > s.yaml
printf 'creation_rules:\n  - age: %s\n' "$(age-keygen -y k1.txt)" > .sops.yaml
sops encrypt -i s.yaml
SOPS_AGE_KEY_FILE=k2.txt sops decrypt s.yaml >/dev/null 2>&1 || echo "k2 przed: kod $?"
printf 'creation_rules:\n  - age: %s,%s\n' "$(age-keygen -y k1.txt)" "$(age-keygen -y k2.txt)" > .sops.yaml
SOPS_AGE_KEY_FILE=k1.txt sops updatekeys -y s.yaml 2>/dev/null
SOPS_AGE_KEY_FILE=k2.txt sops decrypt --extract '["haslo"]' s.yaml
# oczekiwane: k2 przed: kod 128
# oczekiwane: wspolne
```

### Przepis 6: ręczna edycja wartości łamie integralność

```bash przepis
age-keygen -o k.txt 2>/dev/null; export SOPS_AGE_KEY_FILE="$PWD/k.txt"
printf 'A=1\n' > x.env
sops encrypt --age "$(age-keygen -y k.txt)" x.env > x.enc.env
sed -i 's/^A=ENC\[AES256_GCM,data:./A=ENC[AES256_GCM,data:Q/' x.enc.env
sops decrypt x.enc.env 2>&1 | grep -o 'message authentication failed' || true
# oczekiwane: message authentication failed
```

## Pułapki

1. **Brak reguły i brak `--age`** — sops nie wie, czym szyfrować. Gdy `.sops.yaml` istnieje, ale żadna
   reguła nie pasuje do ścieżki, nawet `--age` kończy się błędem `no matching creation rules found`.
2. **`--set` jest flagą trybu edycji, `unset` tylko podpoleceniem.** Używaj podpoleceń `set` i `unset`;
   wartość w `set` musi być JSON-em (`'"tekst"'`, `'123'`, `'{"a":1}'`).
3. **Ręczna edycja `ENC[…]`** psuje uwierzytelnienie (kod 25). Zmieniaj wartości tylko przez sops.
4. **Odebranie dostępu** wymaga `updatekeys`, potem `rotate`, potem zmiany samych sekretów u wystawców —
   stare wartości zostają w historii git.
5. **`sops --version` łączy się z siecią**; w skryptach `--disable-version-check`.
6. **Odszyfrowany plik na dysku** to jawna kopia sekretów; wybieraj `exec-env` albo `--extract` w potoku.
7. **Zła ścieżka w regule.** `path_regex` porównuje ścieżkę z wywołania; uruchamiaj sops z katalogu
   głównego repozytorium.

## Pliki paczki

- `references/production-patterns.md` — czytaj przy regułach dla kilku środowisk, wdrożeniu w kontenerze,
  dodawaniu i odbieraniu dostępu oraz gdy odszyfrowanie nie działa.

## Powiązane programy

`age` (klucze, całe pliki), `gitleaks` i `trufflehog` (kontrola wycieków jawnych sekretów), `keepassxc-cli`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sops` · danaco-id-0087 · plik `SKILL.md`
