# repomix — styl JSON, bramka tokenów, wzorce dla dużych repozytoriów

## Styl `json` — jedyny format, który da się bezpiecznie parsować programowo

W przeciwieństwie do stylu `xml` (nie jest ścisłym XML, patrz pitfall w SKILL.md) i `markdown` (do
czytania przez człowieka/model, nie do parsowania strukturalnego), styl `--style json` daje wynik w
pełni poprawny i przewidywalny do przetwarzania skryptem agenta:

```bash
repomix --style json -o wynik.json projekt
jq '.files | keys' wynik.json
jq -r '.files["src/main.py"]' wynik.json
```

**Wynik próby (dokładna, sprawdzona struktura — nie zgadywana):** 0,60 s, `wynik.json` z trzema
polami głównymi: `fileSummary` (obiekt z polami `generationHeader`/`purpose`/`fileFormat`/
`usageGuidelines`/`notes` — ten sam tekst instrukcji dla modelu, co w nagłówku stylu `xml`/`markdown`),
`directoryStructure` (tekstowe drzewo katalogów jako pojedynczy string), oraz **`files` jako
SŁOWNIK** `{"sciezka/pliku": "pelna tresc pliku jako string", ...}` — **nie tablica obiektów
`{path, content}`**, jak można by się intuicyjnie spodziewać. To ważne rozróżnienie potwierdzone
bezpośrednim testem: pierwsza próba z założeniem "lista obiektów" (`.files[].path`) kończy się
błędem `TypeError`/pustym wynikiem w `jq`, bo `.files` to obiekt kluczowany ścieżką, nie tablica.
Poprawny dostęp do treści jednego pliku to `jq -r '.files["dokladna/sciezka.py"]'`, a lista wszystkich
spakowanych ścieżek to `jq '.files | keys'`. Gdy zadanie agenta wymaga DALSZEGO programowego
wyciągania pojedynczych plików ze spakowanego wyniku (nie tylko podania całości modelowi jako
kontekst), styl `json` ze słownikiem `files` jest właściwym wyborem zamiast `xml`/`markdown`.

## `--token-budget` jako twarda bramka przed przepełnieniem kontekstu

```bash
repomix --style xml --token-budget 50000 -o wynik.xml duzy-projekt
echo "kod wyjscia: $?"
```

Gdy spakowana treść przekroczy podany limit tokenów, `repomix` kończy się kodem błędu **zamiast**
cicho wygenerować za duży plik. To jest właściwy sposób, żeby agent z góry ustawił twardy limit
dopasowany do okna kontekstu modelu, którym będzie dalej przetwarzał wynik, zamiast dowiadywać się o
przekroczeniu dopiero przy próbie wczytania gotowego pliku. Połącz z `--token-count-encoding` dobranym
do konkretnego modelu docelowego (`o200k_base` dla nowszych modeli GPT, `cl100k_base` dla starszych) —
inny tokenizer da inną liczbę tokenów dla tej samej treści, więc dopasuj koder do tego, co faktycznie
policzy okno kontekstu modelu, który dostanie wynik.

## Wzorzec: pakowanie dużego repozytorium w częściach, żeby zmieścić się w limitach piaskownicy

Gdy pełne repozytorium przekracza limit 200 000 znaków `pliki_tekstowe` `run_program`, dziel pakowanie
na logiczne moduły zamiast próbować jednego przebiegu:

```bash
for modul in backend frontend wspolne; do
  repomix --style xml --include "${modul}/**" -o "wynik-${modul}.xml" .
  echo "${modul}: $(wc -c < wynik-${modul}.xml) znakow"
done
```

Każdy plik trafia jako osobny wynik zadania — kolejne zadanie agenta (albo kolejny krok tej samej
sesji) może przetworzyć je pojedynczo, zamiast wymagać jednego, niemożliwego do zmieszczenia
kontekstu. Alternatywnie `--split-output 150kb` dzieli JEDEN przebieg pakowania na ponumerowane
pliki automatycznie wg rozmiaru, bez ręcznego dzielenia po katalogach — wybierz to podejście, gdy
podział logiczny (moduł/katalog) nie jest tak istotny jak sam limit rozmiaru pojedynczego pliku.

## Wzorzec: szybka orientacja w nieznanym repozytorium klienta przed pełnym pakowaniem

Zanim agent spakuje całe, nieznane repozytorium (potencjalnie duże, z dużym `node_modules`/`vendor`
przypadkowo nie objętym przez `.gitignore` klienta), warto najpierw sprawdzić rozmiar bez pełnego
pakowania:

```bash
repomix --style xml --no-files -o /dev/null projekt   # tylko metadane, bez tresci plikow
```

`--no-files` generuje strukturę katalogów i podsumowanie liczby/rozmiaru plików BEZ ich treści — dużo
szybsze niż pełne pakowanie, dobry pierwszy krok do oszacowania, czy pełne pakowanie w ogóle ma sens
przy limitach piaskownicy, zanim zainwestuje się czas w pełny przebieg.

## Różnica `--remove-comments` i `--remove-empty-lines` a czytelność dla modelu

Obie flagi zmniejszają rozmiar wyniku, ale mają odmienny wpływ na jakość dalszej pracy modelu nad
kodem:
- `--remove-empty-lines` jest praktycznie bezpieczna — puste linie nie niosą informacji semantycznej,
  ich usunięcie tylko zagęszcza tekst.
- `--remove-comments` jest RYZYKOWNA dla zadań, gdzie komentarze niosą kontekst biznesowy (dlaczego
  kod robi coś w określony sposób, ostrzeżenia, TODO) — dla zadania "zrozum i wyjaśnij ten kod"
  usunięcie komentarzy może POGORSZYĆ jakość odpowiedzi modelu mimo mniejszego rozmiaru; dla zadania
  czysto mechanicznego (np. tylko liczenie wzorców składniowych) strata jest nieistotna. Dobieraj tę
  flagę do charakteru zadania, nie włączaj jej automatycznie tylko dla oszczędności miejsca.

## Tryb `--mcp` — poza zakresem zwykłego użycia w piaskownicy zadania

`repomix --mcp` uruchamia narzędzie jako długo działający serwer Model Context Protocol (do integracji
z edytorem/agentem jako stały serwis) — to model pracy niepasujący do jednorazowego `run_program`
piaskownicy Nexusa (proces w tle, oczekujący na kolejne zapytania, nie kończący się po jednym
zadaniu). Nie testowane w tej sesji z tego właśnie powodu — dla zadań agenta Nexusa właściwy jest
zwykły, jednorazowy tryb wiersza poleceń opisany w SKILL.md, nie tryb serwera.
