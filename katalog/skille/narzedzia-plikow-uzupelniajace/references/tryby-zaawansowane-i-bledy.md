# Tryby zaawansowane BLAKE3, obsługa błędów i pełna lista opcji unar

Uzupełnienie SKILL.md — unikalne cechy BLAKE3 niedostępne w SHA-256 (klucz, wyprowadzanie kluczy,
zmienna długość wyjścia), zachowanie obu narzędzi przy błędnych/uszkodzonych danych wejściowych, oraz
pełny przegląd opcji `unar` do obsługi konfliktów plików i archiwów zagnieżdżonych.

## Cechy BLAKE3 niedostępne w SHA-256/MD5 — przetestowane

BLAKE3 to nie tylko szybsza suma kontrolna — to pełnoprawna funkcja kryptograficzna z trybami, których
SHA-256 w ogóle nie oferuje bez dodatkowych konstrukcji (jak HMAC):

**Tryb kluczowany (`--keyed`) — MAC (Message Authentication Code), nie tylko suma kontrolna:**
Czyta 32-bajtowy klucz ze stdin przed danymi — pozwala wygenerować skrót, który zweryfikuje zarówno
integralność DANYCH, jak i to, że nadawca zna TAJNY klucz (odporność na fałszerstwo przez kogoś bez
klucza) — zastępuje HMAC-SHA256 jedną prymitywą zamiast konstrukcji nad hash + kluczem.

**Wyprowadzanie kluczy (`--derive-key <KONTEKST>`) — przetestowane:**
```
echo -n "material-klucza-tajny" | b3sum --derive-key "Danaco Nexus 2026-09-28 klucz przykladowy v1" --raw
```
Wynik: 32-bajtowy klucz pochodny (deterministyczny dla tej samej pary materiał+kontekst, RÓŻNY dla
innego kontekstu) — użyteczne przy potrzebie wygenerowania wielu niezależnych kluczy podrzędnych z
jednego materiału źródłowego (np. osobny klucz per projekt/zadanie z jednego sekretu bazowego), bez
przechowywania każdego klucza osobno — wystarczy zapamiętać materiał źródłowy i nazwę kontekstu.

**Zmienna długość wyjścia (XOF — eXtendable Output Function), przetestowane:**
```
echo "test" | b3sum --length 64
```
Wynik: skrót 64-bajtowy (128 znaków szesnastkowych) zamiast domyślnych 32 bajtów — BLAKE3 może
generować DOWOLNIE długi strumień wyjściowy (matematycznie ciągły, pierwsze 32 bajty 64-bajtowego
wyjścia są IDENTYCZNE z wynikiem domyślnym) — przydatne, gdy zadanie wymaga dłuższego identyfikatora
niż standardowe 256 bitów, albo generowania materiału pseudolosowego o zadanej długości z ziarna.

**Zastosowanie praktyczne dla zadań klienta Nexusa:** w zdecydowanej większości przypadków (weryfikacja
integralności pliku/eksportu) wystarczy zwykłe `b3sum plik` (SKILL.md, przepisy 2-7) — tryby
`--keyed`/`--derive-key`/`--length` są dla scenariuszy kryptograficznych wykraczających poza prostą
sumę kontrolną (np. przygotowanie tokenu weryfikacyjnego dla API klienta, generowanie kluczy
podrzędnych do szyfrowania partii danych) — warto o nich wiedzieć, żeby nie sięgać po cięższe narzędzia
kryptograficzne (`openssl`) tam, gdzie `b3sum` już wystarczy.

## Obsługa błędów — przetestowane

**b3sum na nieistniejącym pliku:**
```
b3sum nieistniejacy-plik.xyz
```
Wynik: `b3sum: nieistniejacy-plik.xyz: No such file or directory (os error 2)`, kod wyjścia **1** —
jasny komunikat systemowy, łatwy do odróżnienia od błędu niezgodności sumy (przepis 4 SKILL.md, też
kod 1, ale inny tekst) — w skrypcie sprawdzaj TEKST błędu, nie tylko kod wyjścia, żeby rozróżnić
„plik nie istnieje" od „suma się nie zgadza".

**unar na uszkodzonym/nierozpoznawalnym archiwum:**
```
echo "to nie jest archiwum" > zepsute.zip
unar -o wynikzepsute zepsute.zip
```
Wynik: `zepsute.zip: Couldn't recognize the archive format.`, kod wyjścia **1** — `unar` sprawdza
FAKTYCZNĄ zawartość/nagłówek pliku, nie tylko rozszerzenie — plik `.zip` z losową zawartością tekstową
zostaje poprawnie odrzucony jako nierozpoznany format, zamiast próby (i porażki) parsowania jako ZIP.

## Pełna lista opcji `unar` istotnych przy pracy z plikami klienta

Z `unar -h` (pełne wyjście), opcje pominięte w głównym SKILL.md:
- `-f/--force-overwrite` — zawsze nadpisuj istniejące pliki przy konflikcie nazw (domyślnie program
  pyta interaktywnie, jeśli to możliwe, inaczej POMIJA plik — w piaskownicy agenta bez interakcji
  ZAWSZE dodawaj `-f` jawnie, jeśli chcesz mieć pewność nadpisania, inaczej ryzykujesz ciche pominięcie
  pliku bez wyraźnego błędu).
- `-r/--force-rename` — zamiast nadpisywać, zmień nazwę nowego pliku (odwrotna strategia do `-f`).
- `-s/--force-skip` — zawsze pomiń plik przy konflikcie (jawne wymuszenie zachowania domyślnego, dla
  jasności w skrypcie).
- `-d/--force-directory` / `-D/--no-directory` — wymuszenie/wyłączenie utworzenia katalogu
  nadrzędnego dla zawartości (domyślnie: katalog tworzy się TYLKO jeśli archiwum ma więcej niż jeden
  plik/katalog na najwyższym poziomie — archiwum z JEDNYM plikiem na górze rozpakuje się BEZ
  dodatkowego katalogu, chyba że `-d` wymusi inaczej).
- `-i/--indexes` — wskazanie plików do rozpakowania PO INDEKSIE (z numeracji `lsar`), nie po nazwie —
  przydatne przy nazwach z nietypowymi znakami trudnymi do bezpiecznego podania jako argument powłoki.
- `-nr/--no-recursion` — NIE rozpakowuj automatycznie archiwów zagnieżdżonych wewnątrz archiwum
  (domyślnie `unar` np. dla `.tar.gz` rozpakowuje `.gz`, potem automatycznie też `.tar` w środku) — z
  `-nr` zatrzyma się na pierwszym poziomie, zostawiając wewnętrzny plik `.tar` nierozpakowany.
- `-k/--forks visible|hidden|skip` — obsługa zasobów typu macOS resource fork w starych archiwach z
  Maców (rzadkie przy typowych zadaniach klienta Nexusa, ale przydatne, gdy archiwum pochodzi ze
  starszego systemu Apple) — `skip` dla najczystszego wyniku bez dodatkowych plików `._*`.
- `-E/--password-encoding` — kodowanie znaków SAMEGO HASŁA (nie nazw plików), gdy hasło zawiera znaki
  spoza ASCII i archiwum pochodzi z systemu o innym domyślnym kodowaniu.

## Podsumowanie decyzyjne przy pracy z archiwum klienta

1. `lsar archiwum` — zawsze najpierw podgląd (SKILL.md przepis 9).
2. Jeśli nazwy plików wyglądają na uszkodzone (znaki zapytania, krzaki) → `lsar -e list` żeby zobaczyć
   dostępne kodowania, potem `unar -e <kodowanie>` (SKILL.md przepis 11) z najbardziej prawdopodobnym
   dla pochodzenia archiwum (Windows-1250 dla starych polskich Windows, CP852 dla DOS).
3. `unar -f -o <katalog>` z jawnym `-f`, żeby uniknąć cichego pominięcia plików przy ewentualnym
   konflikcie nazw w piaskownicy bez możliwości interaktywnej odpowiedzi na pytanie programu.
4. Po rozpakowaniu — weryfikacja liczby plików względem `lsar` (SKILL.md, sekcja 7).
