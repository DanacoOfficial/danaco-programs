# Wzorce produkcyjne: age + sops w procesach Danaco

## .sops.yaml z regułami różnymi dla środowisk

```yaml
creation_rules:
  - path_regex: produkcja/.*\.yaml$
    age: age1klucz_produkcyjny...
  - path_regex: staging/.*\.yaml$
    age: age1klucz_staging...
  - path_regex: .*\.yaml$
    age: age1klucz_domyslny...
```

`sops` dobiera regułę **od góry**, pierwsza pasująca `path_regex` wygrywa — plik trzymaj w
katalogu nadrzędnym względem wszystkich szyfrowanych plików (sops szuka go w bieżącym katalogu i
katalogach nadrzędnych, analogicznie do `.gitignore`). Ten wzorzec pozwala, by różne środowiska
(produkcja/staging/dev) miały różnych odbiorców szyfrowania — osoba z dostępem tylko do klucza
`staging` fizycznie nie może odszyfrować sekretów `produkcja/`, nawet mając pełny dostęp do
repozytorium.

## Wykluczenie pól z szyfrowania (encrypted_regex / unencrypted_regex)

```yaml
creation_rules:
  - path_regex: .*\.yaml$
    age: age1...
    encrypted_regex: '^(haslo|klucz|token|sekret)_.*'
```

Domyślnie `sops` szyfruje **wszystkie** wartości liści w dokumencie. `encrypted_regex` odwraca to
zachowanie — szyfrowane są **tylko** pola, których nazwa pasuje do wzorca, reszta (np. `nazwa_
srodowiska: produkcja`, `port: 8080`) zostaje jawna, co ułatwia diff/code review (widać zmiany
nie-sekretnej konfiguracji bez odszyfrowywania). Odwrotność: `unencrypted_regex` wymienia pola
**wyjątkowo pozostawione** jawne, przy domyślnym szyfrowaniu reszty.

## Integracja z Dockerem: sekrety bez zapisu na dysku kontenera

```dockerfile
# w obrazie: tylko binarka sops, BEZ klucza prywatnego (ten trafia przez wolumin/sekret w runtime)
COPY --from=builder /danaco-nexus/danaco-programs/bin/sops /usr/local/bin/sops
```
```bash
# przy starcie kontenera, klucz zamontowany jako sekret Dockera/Kubernetesa:
export SOPS_AGE_KEY_FILE=/run/secrets/age_klucz
sops exec-env /app/sekrety.enc.yaml -- /app/start.sh
```

Obraz kontenera **nigdy** nie zawiera ani klucza prywatnego, ani odszyfrowanych sekretów — oba
trafiają do działającego kontenera dopiero w runtime, przez mechanizm sekretów orkiestratora
(Docker secrets / Kubernetes Secret zamontowany jako plik), zgodnie z zasadą Danaco „klucz nigdy w
kodzie ani w obrazie".

## Porównanie: kiedy age (całe pliki), a kiedy sops (wartości w strukturze)

| Sytuacja | Narzędzie |
|---|---|
| Backup bazy danych, archiwum, dowolny plik binarny do bezpiecznego przechowania | `age` |
| Plik konfiguracyjny aplikacji z mieszanką sekretów i zwykłych ustawień | `sops` |
| Jednorazowe bezpieczne przesłanie pliku do klienta (z hasłem przekazanym osobnym kanałem) | `age -p` |
| Repozytorium z wieloma plikami `.env`/`values.yaml` (Helm) wymagającymi code review zmian | `sops` |
| Klucz prywatny SSH/certyfikat do bezpiecznego zdeponowania | `age` (traktuje jako nieprzezroczysty plik) |

## Diagnostyka: sops nie może odszyfrować — kolejność sprawdzenia

1. `echo $SOPS_AGE_KEY_FILE` — zmienna ustawiona i wskazuje na **istniejący, czytelny** plik w tej
   samej sesji/wywołaniu (patrz pułapka o nieprzenoszeniu zmiennych między sesjami SSH w głównym
   pliku SKILL.md innych skilli tej partii).
2. `age-keygen -y klucz.txt` — wypisuje klucz **publiczny** odpowiadający danemu kluczowi
   prywatnemu; porównaj z odbiorcą zapisanym w sekcji `sops:` zaszyfrowanego pliku
   (`grep recipient plik.enc.yaml`) — muszą być identyczne, inaczej masz **inny** klucz niż ten,
   względem którego plik faktycznie zaszyfrowano.
3. `sops -d --verbose plik.enc.yaml` — pełniejszy log diagnostyczny (który backend/klucz sops
   próbował i dlaczego zawiódł).
4. Sprawdź, czy plik nie został ręcznie zmodyfikowany edytorem tekstu po zaszyfrowaniu (uszkodzenie
   pola `mac` — patrz sekcja 5 głównego pliku SKILL.md) — jeśli tak, jedynym wyjściem jest
   odtworzenie z kopii/historii git sprzed edycji.

## Age jako zamiennik GPG przy podpisywaniu (uwaga: age NIE podpisuje)

Częsta pomyłka: `age` **szyfruje**, ale nie ma wbudowanego mechanizmu **podpisywania**
(potwierdzenia autorstwa/integralności bez utraty poufności listy odbiorców) w sposób analogiczny
do `gpg --sign`. Do podpisywania commitów/tagów git nadal używaj `gpg -S` (patrz rejestr programów
serwera, `/usr/bin/gpg`) — `age`/`sops` w tej paczce rozwiązują wyłącznie poufność (szyfrowanie),
nie autentyczność podpisu.
