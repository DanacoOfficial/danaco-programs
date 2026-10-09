---
name: git-filter-repo
description: Przepisuje historię repozytorium git — trwałe usuwanie plików/sekretów ze WSZYSTKICH commitów, wydzielanie podkatalogu do osobnego repo, redakcja treści (klucze API, hasła znalezione np. przez gitleaks/trufflehog), usuwanie dużych plików binarnych z historii, zmiana danych autorów. Sięgaj po ten skill, gdy trzeba trwale skasować wyciekły sekret z historii gita (nie wystarczy nowy commit — stare commity nadal go zawierają), zmniejszyć rozmiar repozytorium usuwając stare duże binaria, albo wydzielić fragment monorepo do osobnego repozytorium z zachowaniem historii. NIGDY nie używaj bez świeżej kopii repozytorium (`git clone`) i bez wyraźnej zgody właściciela repozytorium — operacja jest nieodwracalna i zmienia hashe WSZYSTKICH przepisanych commitów, więc każdy inny klon repozytorium staje się niezgodny (wymaga ponownego sklonowania po stronie każdego, kto ma lokalną kopię).
---

# git-filter-repo — przepisywanie historii gita

## 1. Do czego służy, mocne strony, kiedy NIE używać

`git-filter-repo` to oficjalnie rekomendowany przez projekt Git następca `git filter-branch` (który sam
Git uznaje za przestarzały i niebezpieczny — łatwo o błędy, wolny na dużych repo) oraz alternatywa dla
zewnętrznego BFG Repo-Cleaner. To skrypt Python (działa na Pythonie 3.13 zainstalowanym na serwerze),
który dla każdego commita w historii buduje na nowo drzewo plików według podanych reguł, a następnie
przepisuje całą historię od tego miejsca w dół — zmieniając hashe commitów.

**Mocne strony:**
- **Jedyne narzędzie do trwałego usunięcia sekretu z historii.** `git rm plik && git commit` usuwa plik
  tylko z NOWYCH commitów — stary commit z sekretem nadal istnieje w historii i jest dostępny przez
  `git show <stary-hash>:plik`. `git-filter-repo` faktycznie przepisuje każdy commit, więc sekret znika
  z całej historii, nie tylko z bieżącego stanu.
- **Redakcja treści w miejscu** (`--replace-text`) — zamienia konkretny ciąg znaków (np. klucz API) na
  zastępczy tekst we WSZYSTKICH wersjach pliku w historii, bez usuwania całego pliku.
- **Wydzielanie podkatalogu** (`--subdirectory-filter`) — z dużego repo/monorepo wyciąga jeden katalog
  jako osobne repozytorium z zachowaniem pełnej historii commitów, które go dotyczyły.
- **Usuwanie dużych plików binarnych** (`--strip-blobs-bigger-than`) — czyści historię z przypadkowo
  zacommitowanych dużych binariów (modele, wideo, zrzuty) bez utraty reszty historii.
- **Tryb tylko-do-odczytu** (`--analyze`) — generuje raport o rozmiarach ścieżek w historii PRZED
  jakąkolwiek destrukcyjną operacją, żeby wiedzieć, co faktycznie warto usunąć.
- **Bezpiecznik wbudowany:** domyślnie odmawia działania na repozytorium, które „nie wygląda jak świeży
  klon" (więcej niż jeden wpis w reflogu `HEAD`) — chroni przed przypadkowym przepisaniem jedynej kopii
  repozytorium, którą ktoś edytował ręcznie.

**Kiedy NIE używać / czym zastąpić:**
- **Do zwykłego cofnięcia zmiany** — użyj `git revert` (dodaje nowy commit odwracający zmianę, nie
  przepisuje historii, bezpieczne we współdzielonym repo). `git-filter-repo` to ostateczność, nie
  standardowe narzędzie do codziennej pracy.
- **Bez zgody właściciela repozytorium i bez kopii zapasowej** — operacja jest nieodwracalna lokalnie
  (choć oryginalne referencje trafiają na chwilę do `refs/original/`... w klasycznym `filter-branch`;
  `git-filter-repo` nie zostawia takiej siatki bezpieczeństwa — po zakończeniu operacji **nie ma** łatwego
  cofnięcia bez wcześniejszej kopii). Zawsze pracuj na osobnym `git clone`, nigdy na jedynej kopii repo.
- **Jeśli repozytorium jest już opublikowane i mają je inni** — przepisanie historii zmienia hashe
  wszystkich commitów od punktu zmiany; każdy, kto ma lokalny klon, musi go usunąć i sklonować od nowa
  (`git pull` się zepsuje / da konflikty). To decyzja organizacyjna, nie tylko techniczna — wymaga
  poinformowania wszystkich z dostępem, zanim się to zrobi.
- **Do prostego usunięcia pliku z bieżącego stanu (nie z historii)** — zwykłe `git rm plik && git commit`
  wystarczy, jeśli nie zależy na wyczyszczeniu starych commitów.
- **Sekret, który już wyciekł na zewnątrz** (np. push do zdalnego repo, które ktoś zdążył sklonować, albo
  klucz API widoczny w publicznym repo) — samo przepisanie historii NIE unieważnia klucza. Najpierw
  **unieważnij/zrotuj sekret** u dostawcy (Stripe, API zewnętrzne itd.), dopiero potem czyść historię —
  czyszczenie historii to porządkowanie, nie środek bezpieczeństwa sam w sobie.

## 2. Uruchamianie na serwerze Nexusa

```
/danaco-nexus/danaco-programs/kod/narzedzia/git-filter-repo/git-filter-repo --version
# a40bce548d2c   (identyfikator wersji w stylu git describe, nie numer semantyczny — tak wygląda ta wersja)
```
Polecenie jest w PATH jako `git-filter-repo` (a także jako podkomenda `git filter-repo`, bo plik jest
wykonywalnym skryptem Pythona z odpowiednią nazwą rozpoznawaną przez gita jako wtyczka). Program leży
pod `/danaco-nexus/danaco-programs/kod/narzedzia/git-filter-repo/git-filter-repo`.

Wymaga tylko `git` i Pythona 3 (oba są na serwerze) — nic więcej do zainstalowania, nie łączy się z
siecią, nie pobiera modeli. Bezpieczne, o ile operujesz WYŁĄCZNIE na kopii repozytorium
w katalogu roboczym (`$TMPDIR`), nigdy na oryginalnym repozytorium produkcyjnym Danaco bez wcześniejszej
kopii i zgody.

**Procedura bezpieczna (obowiązkowa przed każdym użyciem):**
```bash
cd katalog-roboczy-zadania
git clone /sciezka/do/oryginalnego/repo repo-do-czyszczenia   # ŚWIEŻY klon, nie oryginał
cd repo-do-czyszczenia
git-filter-repo --analyze                                      # najpierw zobacz raport
# ... dopiero po ocenie raportu: właściwa operacja czyszcząca ...
```

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `--analyze` | Tryb tylko-do-odczytu: generuje raporty w `.git/filter-repo/analysis/` (rozmiary ścieżek, rozszerzeń, autorów) — **zawsze uruchom pierwszy**, zanim zdecydujesz, co czyścić. |
| `--path ŚCIEŻKA` | Ogranicza operację do podanej ścieżki (plik/katalog). Bez `--invert-paths`: **zachowuje tylko** tę ścieżkę (wszystko inne znika z historii). Można podać wielokrotnie. |
| `--invert-paths` | Odwraca sens `--path`: podane ścieżki są **usuwane**, reszta zostaje. Kluczowa kombinacja do usuwania konkretnego pliku/sekretu: `--invert-paths --path plik`. |
| `--path-rename STARA:NOWA` | Zmienia nazwę/lokalizację ścieżki we wszystkich commitach historii (nie tylko w HEAD). |
| `--subdirectory-filter KATALOG` | Wydziela podany katalog jako korzeń nowego repozytorium — historia obejmuje tylko commity dotyczące tego katalogu, ścieżki tracą prefiks katalogu. |
| `--replace-text PLIK` | Zamienia teksty według reguł z pliku (format `szukany-tekst==>zamiennik`, jedna reguła na linię; bez `==>` domyślny zamiennik to `***REMOVED***`) we wszystkich wersjach zawartości plików w historii. |
| `--strip-blobs-bigger-than ROZMIAR` | Usuwa z historii wszystkie obiekty (blob) większe niż podany rozmiar (np. `10M`, `500K`) — niezależnie od ścieżki. |
| `--mailmap PLIK` | Przepisuje dane autora/committera według reguł mailmap (`Nowe Imie <nowy@mail> <stary@mail>`). |
| `--force` | Wymusza działanie mimo braku „świeżego klonu" (więcej niż jeden wpis w reflogu `HEAD`). Używaj świadomie — to bezpiecznik, nie przeszkoda do obejścia bezmyślnie. |
| `--dry-run` | Symuluje operację bez zapisu — pokazuje, co by się zmieniło (przydatne przy skomplikowanych regułach przed ostatecznym uruchomieniem). |
| `--refs ZAKRES` | Ogranicza operację do wskazanych referencji (domyślnie wszystkie: `--all`). |
| `--use-base-name` | Przy filtrowaniu po ścieżce dopasowuje po samej nazwie pliku (bez katalogu) — usuwa plik o danej nazwie niezależnie od tego, w jakim katalogu historii się znajdował. |

Po zakończeniu operacji `git-filter-repo` **automatycznie usuwa zdalny `origin`** (komunikat „NOTICE:
Removing 'origin' remote") — celowe zachowanie chroniące przed przypadkowym wypchnięciem przepisanej
historii do oryginalnego zdalnego repo bez świadomej decyzji. Żeby wypchnąć wynik, trzeba jawnie dodać
zdalne repo ponownie (`git remote add origin ...`) i użyć `git push --force`.

## 4. Przepisy krok po kroku (przetestowane na serwerze, małe repozytoria próbne)

Wszystkie przykłady wykonano na tym serwerze na jednorazowych repozytoriach testowych (2–3 commity, pliki kilkunastobajtowe) — czasy poniżej ułamka
sekundy, bo to mikroskopijne repo; na prawdziwym repo z tysiącami commitów operacja skaluje się liniowo
z liczbą commitów i trwa sekundy do minut, nie godziny (git-filter-repo jest rząd wielkości szybszy niż
`git filter-branch` na tych samych danych, bo przetwarza drzewa raz, bez wywoływania powłoki per commit).

Przepisy z linią „Wynik próby" zostały faktycznie uruchomione na tym serwerze w tej sesji; pozostałe
(8, 9, 10, 11, 12) to udokumentowane wzorce poleceń, nieprzetestowane osobnym uruchomieniem — rozróżniaj
je po obecności tej linii.

### Przepis 1 — najpierw zobacz, co jest w historii (bez żadnej zmiany)

```bash
git clone repo-zrodlo repo-analiza && cd repo-analiza
git-filter-repo --analyze
cat .git/filter-repo/analysis/path-all-sizes.txt | head -8
```
Wynik próby:
```
=== All paths by reverse accumulated size ===
Format: unpacked size, packed size, date deleted, path name
          25         41 <present>  src/sekret.env
          15         31 <present>  docs/readme.md
          11         27 <present>  src/b.py
          11         27 <present>  src/a.py
```
Ten raport (plus `path-all-filetypes.txt`, `blob-shas-and-paths.txt`) pokazuje dokładnie, które ścieżki
zajmują najwięcej miejsca w całej historii — podstawa decyzji, co czyścić w kolejnym kroku, zamiast
zgadywać.

### Przepis 2 — trwale usunąć wyciekły plik/sekret z całej historii

```bash
git clone repo-zrodlo repo-klon && cd repo-klon
git-filter-repo --invert-paths --path src/sekret.env --force
```
Wynik próby: `Parsed 2 commits`, `New history written in 0.03 seconds`, repo przepakowane
(`Completely finished after 0.08 seconds`). Po operacji `ls src/` w HEAD pokazuje tylko `a.py`, `b.py` —
`sekret.env` zniknął nie tylko z bieżącego stanu, ale ze WSZYSTKICH commitów (sprawdzone:
`git log --all --oneline -- src/sekret.env` zwraca pustą listę). **Ten sam wzorzec działa dla wielu
plików naraz** — powtórz `--path` dla każdej ścieżki: `--invert-paths --path a --path b --path c`.

### Przepis 3 — zredagować sekret w treści pliku, zachowując resztę historii pliku

```bash
printf 'sk-abc123xyz==>***USUNIETO***\n' > zamiany.txt
git clone repo-zrodlo repo-redakcja && cd repo-redakcja
git-filter-repo --replace-text ../zamiany.txt --force
git show $(git log --all --format=%H -- src/sekret.env | tail -1):src/sekret.env
```
Wynik próby: `TAJNY_KLUCZ=***USUNIETO***` — sam klucz zniknął ze WSZYSTKICH wersji pliku w historii,
ale plik i reszta jego treści (`TAJNY_KLUCZ=`) zostały. Właściwe podejście, gdy plik ma być zachowany
(np. jest potrzebny do zrozumienia historii projektu), a usunąć trzeba tylko konkretny sekret w środku.
**Wskaż listę takich fraz gitleaks/trufflehog** znalazłszy je najpierw tymi narzędziami — `--replace-text`
przyjmuje wiele reguł w jednym pliku, po jednej na linię.

### Przepis 4 — wydzielić podkatalog jako osobne repozytorium z historią

```bash
git clone repo-zrodlo repo-podkatalog && cd repo-podkatalog
git-filter-repo --subdirectory-filter src --force
git log --oneline   # historia zachowana, tylko dla commitów dotyczących katalogu src/
ls                  # pliki z src/ teraz w korzeniu repo, bez prefiksu src/
```
Wynik próby: 2 commity zachowane (oba modyfikowały `src/`), pliki `a.py`, `b.py`, `sekret.env` znalazły
się w korzeniu nowego repo bez prefiksu `src/`. Commit `docs/readme.md` (spoza `src/`) nie zniknął z
historii całkiem — po prostu nie zmienia drzewa w nowej historii, bo nie dotyczył wydzielanego katalogu.
Wzorzec do wyciągnięcia jednego modułu z monorepo do osobnego repozytorium przy zachowaniu `git blame`.

### Przepis 5 — usunąć duże pliki binarne przypadkowo zacommitowane w historii

```bash
git clone repo-zrodlo repo-duzy && cd repo-duzy
# (w tym repo ktoś kiedyś zacommitował plik 200 KB, .git waży 612K)
git-filter-repo --strip-blobs-bigger-than 50K --force
du -sh .git
```
Wynik próby: `.git` skurczyło się z `612K` do `264K` (usunięty jedyny commit z plikiem >50 KB — w realnym
repo z tysiącami commitów i wielogigabajtowymi historycznymi binariami spadek bywa dramatycznie większy).
Rozmiar progu dobieraj na podstawie raportu z Przepisu 1 (`--analyze`), nie na oślep.

### Przepis 6 — zmienić dane autora we wszystkich commitach (np. po zmianie adresu firmowego)

```bash
printf 'Nowe Imie <nowy@danaco-group.pl> <test@danaco.local>\n' > mailmap.txt
git clone repo-zrodlo repo-mailmap && cd repo-mailmap
git-filter-repo --mailmap ../mailmap.txt --force
git log --format='%an <%ae>' | sort -u
```
Wynik próby: `Nowe Imie <nowy@danaco-group.pl>` — wszystkie commity, które miały starego autora
`test@danaco.local`, mają teraz nowe dane. Format pliku mailmap: `Docelowe Imie <docelowy@mail>
<stary@mail>` (jedna reguła na linię, można dopasować też po starym imieniu: `<stary@mail> Stare Imie
<stary@mail>` dla pełnej zamiany imię+mail).

### Przepis 7 — zabezpieczenie przed pracą na niewłaściwej kopii (bezpiecznik `--force`)

```bash
cd oryginalne-repo-git-init-lub-uzywane-lokalnie
git-filter-repo --path src/a.py
```
Wynik próby (repozytorium z 2 commitami zrobionymi bezpośrednio, nie sklonowane):
```
Aborting: Refusing to destructively overwrite repo history since
this does not look like a fresh clone.
  (expected at most one entry in the reflog for HEAD)
Please operate on a fresh clone instead.  If you want to proceed
anyway, use --force.
```
To zadziałało jako **zamierzony bezpiecznik** — narzędzie odmówiło działania na repozytorium, które nie
wygląda jak świeży klon (ma więcej niż jeden wpis w reflogu HEAD, czyli było już edytowane lokalnie).
**Właściwa reakcja na ten komunikat to `git clone` do nowego katalogu i praca tam** — NIE bezrefleksyjne
dopisanie `--force`. `--force` jest do świadomego obejścia bezpiecznika (np. gdy wiesz, że masz kopię
zapasową gdzie indziej), nie do rutynowego pomijania.

### Przepis 8 — połączyć kilka operacji w jednym przebiegu (jedno przepisanie historii)

```bash
git clone repo-zrodlo repo-wsadowo && cd repo-wsadowo
git-filter-repo --invert-paths --path src/sekret.env \
                 --path-rename docs:dokumentacja \
                 --strip-blobs-bigger-than 20M \
                 --force
```
Wynik: wszystkie trzy operacje (usunięcie pliku, zmiana nazwy katalogu, obcięcie dużych blobów) w
jednym przebiegu przepisywania historii — szybciej i bezpieczniej niż uruchamianie trzy razy z rzędu
(każde uruchomienie samo w sobie przepisuje WSZYSTKIE hashe od punktu zmiany; łączenie w jeden przebieg
daje jedną, spójną nową historię zamiast trzech kolejnych przepisań tej samej rzeczy).

### Przepis 9 — sprawdzić wynik przed jakąkolwiek publikacją

```bash
cd repo-po-czyszczeniu
git log --all --oneline -- ŚCIEŻKA-KTÓRĄ-USUWAŁEŚ     # powinno być puste
git rev-list --objects --all | grep -i nazwa-sekretu    # dodatkowa kontrola po treści nazw obiektów
git count-objects -v                                     # rozmiar repo po repack
du -sh .git
```
Zawsze zweryfikuj usunięcie DWIEMA metodami: po ścieżce (`git log -- ścieżka`) i po treści/nazwie w
surowych obiektach (`git rev-list --objects --all | grep`), bo `--replace-text` zmienia treść, ale nie
nazwę pliku — sama kontrola po ścieżce nie wystarczy, jeśli redagowałeś zawartość, nie usuwałeś pliku.

### Przepis 10 — publikacja przepisanej historii (po świadomej decyzji i zgodzie właściciela)

```bash
cd repo-po-czyszczeniu
git remote add origin <adres-oryginalnego-repo>   # origin usunięty automatycznie przez filter-repo
git push --force --all
git push --force --tags
```
**Dopiero po tym kroku** wszyscy inni posiadacze lokalnych klonów muszą usunąć swoją kopię i sklonować
repozytorium od nowa — stare klony mają teraz niezgodną, „osieroconą" historię (inne hashe commitów od
tego samego punktu). To musi być skoordynowana decyzja zespołu, nie jednoosobowa akcja w trakcie pracy
innych osób nad tym samym repozytorium.

### Przepis 11 — usunięcie sekretu znalezionego przez gitleaks (łańcuch narzędzi)

```bash
gitleaks detect --source oryginalne-repo --report-path znaleziska.json
python3 -c "
import json
z = json.load(open('znaleziska.json'))
with open('zamiany.txt','w') as f:
    for w in z:
        f.write(f\"{w['Secret']}==>***USUNIETO-PO-WYCIEKU***\n\")
"
git clone oryginalne-repo repo-czyszczenie && cd repo-czyszczenie
git-filter-repo --replace-text ../zamiany.txt --force
```
Wzorzec pełnego łańcucha: `gitleaks` (osobny skill) znajduje sekrety w historii i eksportuje raport JSON,
skrypt zamienia raport na listę reguł `--replace-text`, `git-filter-repo` redaguje wszystkie znalezione
sekrety jednym przebiegiem. Pamiętaj o kroku „unieważnij sekret u dostawcy" PRZED albo równolegle z tym
czyszczeniem (sekcja 1).

### Przepis 12 — praca tylko na wybranych referencjach (nie na wszystkich gałęziach naraz)

```bash
git clone --no-local repo-zrodlo repo-jedna-galaz && cd repo-jedna-galaz
git-filter-repo --refs main --invert-paths --path src/sekret.env --force
```
Domyślnie `git-filter-repo` operuje na `--all` (wszystkich referencjach: gałęziach, tagach). `--refs`
zawęża operację, gdy trzeba przepisać historię tylko jednej gałęzi, zostawiając pozostałe nietknięte —
rzadziej używane niż pełne czyszczenie, ale ważne, gdy repo ma gałęzie niezwiązane z problemem.

## 5. Jakość, wydajność, limity i pułapki

- **Wydajność:** liniowa względem liczby commitów i rozmiaru drzewa; na testowych repo (2–3 commity)
  cała operacja z repackiem zajęła 0,06–0,08 s. Na realnych repozytoriach z tysiącami commitów szacuj
  sekundy–pojedyncze minuty, nie godziny — znacząco szybciej niż `git filter-branch` na tych samych
  danych, bo nie odpala osobnej powłoki na każdy commit.
- **Pułapka — brak łatwego cofnięcia.** W przeciwieństwie do `git filter-branch`, `git-filter-repo` NIE
  zostawia automatycznie starych referencji do wglądu po zakończeniu. Jedyne bezpieczne cofnięcie to
  posiadanie kopii repozytorium sprzed operacji (dlatego zawsze pracuj na świeżym `git clone`, zachowując
  oryginał nietknięty, dopóki wynik nie zostanie zweryfikowany).
  Uwaga: podczas samej operacji dane trafiają chwilowo do wewnętrznego magazynu obiektów gita (nie od
  razu `git gc` je kasuje), ale poleganie na tym jako na siatce bezpieczeństwa jest niewłaściwe.
- **Pułapka — `--path` bez `--invert-paths` ma odwrotny sens niż intuicyjnie oczekiwany** — `--path X`
  samo w sobie oznacza „zachowaj TYLKO X" (wszystko inne znika!), nie „usuń X". Do usuwania zawsze dodaj
  `--invert-paths`. To najczęstsza pomyłka przy pierwszym użyciu narzędzia.
- **Pułapka — hashe commitów się zmieniają**, nawet dla commitów, których treść formalnie nie dotyczyła
  filtrowana ścieżka (bo hash commita zależy też od hasha rodzica, a rodzic też został przepisany).
  Oznacza to, że PRAKTYCZNIE ZAWSZE przepisywana jest cała historia od pierwszego dotkniętego commita
  do HEAD, nie tylko „dotknięte" commity.
- **Limit:** narzędzie działa na lokalnej kopii repozytorium — nie ma trybu „na serwerze zdalnym bez
  klonowania”. Zawsze potrzebny pełny `git clone` (ze wszystkimi obiektami, niekoniecznie płytki —
  `--depth` przy klonowaniu może ukryć część historii przed analizą).
- **Sekret w Pull Requestach/Forkach:** czyszczenie historii repozytorium źródłowego NIE usuwa kopii
  danych z otwartych PR-ów w innych forkach/kopiach na innych serwerach (np. GitHub cache'uje commity
  z PR-ów niezależnie od gałęzi źródłowej) — do pełnego wyczyszczenia potrzebna bywa dodatkowo akcja po
  stronie hostingu (np. zgłoszenie do supportu GitHub o wyczyszczenie cache'u), co jest poza zasięgiem
  samego narzędzia.

## 6. Łączenie z innymi programami serwera

- **`gitleaks`/`trufflehog`** (`/danaco-nexus/danaco-programs/bezpieczenstwo/`) — najpierw ZNAJDŹ sekrety w historii,
  dopiero potem czyść je `git-filter-repo` (przepis 11). Bez tego kroku czyszczenie jest zgadywaniem.
- **`git`** (`/usr/bin/git`) — `git-filter-repo` jest nakładką/wtyczką na standardowego gita; po operacji
  używasz zwykłych poleceń (`git log`, `git show`, `git push`) do weryfikacji i publikacji.
- **`du`/`git count-objects -v`** — pomiar rozmiaru repozytorium przed i po, żeby potwierdzić realny
  efekt czyszczenia dużych plików (przepis 5, przepis 9).

## 7. Weryfikacja wyniku

1. **Ścieżka faktycznie zniknęła z historii:** `git log --all --oneline -- ŚCIEŻKA` zwraca pustą listę.
2. **Treść sekretu nie istnieje w żadnym surowym obiekcie:** `git rev-list --objects --all | git cat-file
   --batch-check` (albo prościej: sklonuj wynikowe repo od zera i uruchom na nim `gitleaks detect` —
   jeśli sekret nadal się znajdzie, operacja się nie powiodła albo reguła `--replace-text` nie dopasowała
   dokładnie tekstu).
3. **Rozmiar repozytorium spadł tam, gdzie się tego spodziewano:** `du -sh .git` przed/po, dla operacji
   typu `--strip-blobs-bigger-than`.
4. **Repozytorium nadal się klonuje i buduje poprawnie:** po czyszczeniu wykonaj świeży `git clone` z
   przepisanej kopii i sprawdź, czy projekt się buduje/testuje tak jak wcześniej (czyszczenie historii
   nie powinno zmienić zawartości HEAD, jeśli usuwany plik/sekret nie był już wcześniej usunięty ze
   stanu bieżącego — jeśli był, spodziewana różnica jest znana i zamierzona).

## 8. Licencja

`git-filter-repo` jest udostępniony na licencji **MIT** (wolna, permisywna licencja open source), tak
jak sam Git. Brak ograniczeń komercyjnych, bezpieczne użycie w środowisku produkcyjnym Danaco — pod
warunkiem przestrzegania zasad z sekcji 1 (kopia repozytorium, zgoda właściciela, koordynacja publikacji).
