# Dodatki — integracja z `lefthook` i dodatkowe podkomendy `dmypy`

Uzupełnienie do `SKILL.md` tej paczki. Przepisy 11–12 (plik `.style.yapf`, `dmypy suggest`) są teraz w
samym `SKILL.md` — ten plik zawiera materiał uzupełniający: pozostałe podkomendy `dmypy` bez osobnego
testu i wzorzec integracji z `lefthook`.

## `dmypy`: podkomendy nieomówione osobno w przepisach

Poza `run`/`status`/`stop`/`check`/`recheck`/`suggest` (przepisy 1, 6, 10, 12 głównego `SKILL.md`),
demon ma jeszcze:
- `dmypy restart` — zatrzymuje i od razu uruchamia demona ponownie (przydatne po zmianie konfiguracji
  `mypy.ini`/`pyproject.toml`, której działający demon nie widzi automatycznie w trakcie pracy).
- `dmypy kill` — twardsze zatrzymanie niż `stop`, gdy zwykłe `stop` nie odpowiada (demon zawieszony).
- `dmypy hang` — polecenie diagnostyczne producenta narzędzia do testowania zachowania klienta przy
  zawieszonym demonie, bez praktycznego zastosowania w pracy agenta.

## Łańcuch jakości kodu w jednym poleceniu `lefthook`

Danaco ma własny wzorcowy plik `lefthook.yml` (`/danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml`, skill
`lefthook`) do uruchamiania kontroli przy operacjach gita. Cztery narzędzia tej paczki wpinają się w
taki potok jako dodatkowe kroki obok głównych z skilla `narzedzia`:

```yaml
pre-commit:
  commands:
    typy-szybko:
      glob: "*.py"
      run: dmypy run -- {staged_files}
    format-yapf:
      glob: "*.py"
      run: yapf -d {staged_files}
    stub-zgodnosc:
      glob: "*.pyi"
      run: stubtest {staged_files_as_module_names}
```
(Fragment ilustracyjny, nie plik gotowy do wklejenia bez dostosowania — `{staged_files_as_module_names}`
nie jest wbudowaną zmienną `lefthook`, wymaga własnego skryptu tłumaczącego ścieżki plików na nazwy
modułów importowalnych). Sens praktyczny: `dmypy` w hooku pre-commit ma sens **tylko** przy demonie
uruchomionym wcześniej w tej samej sesji roboczej (patrz ograniczenie w sekcji 5 głównego `SKILL.md` —
każde niezależne wywołanie `run_program` to nowy proces, demon nie przetrwa między nimi) — w praktyce na
serwerze Nexusa bardziej realistyczne jest jednorazowe `mypy` (skill `narzedzia`) w hooku, a `dmypy` do
szybkiej, wielokrotnej iteracji **w obrębie jednego** wywołania/skryptu agenta.

## Wspólny wzorzec z `stubgen`/`pwiz` (kontekst)

Dla porównania: `stubgen -m` (przepis 7 głównego `SKILL.md`) i `pwiz` (paczka `dane-narzedzia-python`,
ta sama partia) rozwiązują ten sam problem w dwóch różnych dziedzinach — odczytaj istniejącą,
**działającą** strukturę (moduł Pythona / schemat bazy danych) i wygeneruj z niej gotowy kod/deklarację
zamiast pisać ją ręcznie od zera. Rozpoznanie tego wzorca pomaga przewidzieć, że podobne narzędzie
(„wygeneruj X z istniejącego Y") najpewniej też ma tryb ograniczenia zakresu (jak `pwiz -t` dla jednej
tabeli) i tryb pracy na już zainstalowanym/działającym obiekcie, nie tylko na pliku źródłowym.
