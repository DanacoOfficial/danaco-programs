---
skill: llama-cli
danaco-id: danaco-id-0038
program: llama-cli
plik: references/modele-i-wydajnosc.md
temat: "Modele GGUF na serwerze: katalog, pomiary czasu i pamięci, jakość polszczyzny, planowanie zasobów"
---

# Modele GGUF i wydajność

## Kiedy czytać ten plik

Czytaj ten plik, gdy wybierasz model dla `llama-cli`, gdy szacujesz czas i pamięć generowania, gdy
porównujesz jakość polskich odpowiedzi albo gdy ktoś proponuje użycie lokalnego modelu do czegoś,
do czego się nie nadaje.

## Gdzie leżą modele

Modele tekstowe są w katalogu `/danaco/programy/modele/tekst/` (szafka tylko do odczytu):

| Katalog | Zawartość | Rola |
|---|---|---|
| `bielik-11b-v3-instruct-gguf` | Bielik 11B v3 Instruct, kwantyzacja Q4_K_M | najlepszy styl i jakość, wolniejszy |
| `bielik-minitron-7b-v3-instruct-gguf` | Bielik-Minitron 7B v3 Instruct, kwantyzacja Q5_K_M | kompromis jakości i szybkości, domyślny wybór |
| `pllum-12b-chat-2512-gguf` | PLLuM 12B chat | duży polski model, najwolniejszy w pomiarach |
| `bge-m3`, `bge-reranker-v2-m3`, `mmlw-retrieval-roberta-large` | modele osadzeń i rerankingu | nie do generowania tekstu przez `llama-cli` |

Modele wizyjne i ich projektory (do `llama-mtmd-cli`) leżą w innych katalogach; patrz skill
`llama-mtmd-cli`. Kwantyzacje Q4_K_M i Q5_K_M to warianty o zmniejszonej precyzji wag, dobrane tak,
żeby model mieścił się w pamięci operacyjnej procesora: wyższa liczba bitów to zwykle nieco lepsza
jakość za cenę większego pliku i pamięci.

## Pomiary z audytu 2 października 2026

Polecenie testowe: zdanie zaproszenia na wyprzedaż mebli ogrodowych z użyciem dopełniacza liczby
mnogiej słowa „mebel”. Narzędzie: `llama-completion`, 16 wątków, temperatura 0, do 120 tokenów.

| Model | Czas | Pamięć | Tokeny na sekundę | Gramatyka |
|---|---:|---:|---:|---|
| Bielik 11B v3 Q4_K_M | 19,95 s | 12,1 GB | 5,03 | poprawna („mebli”) |
| Bielik-Minitron 7B v3 | 13,89 s | 5,5 GB | 6,80 | poprawna („mebli”) |
| PLLuM 12B 2512 | 26,52 s | 12,8 GB | 5,43 | poprawna, dłuższa odpowiedź (urwana na limicie) |
| Qwen3-4B-Instruct-2507 Q8_0 (model wycofany) | 8,64 s | 4,6 GB | 9,45 | błędna: dopełniacz „meble” |

Wnioski z tabeli:

1. Najszybszy model nie jest najlepszy po polsku: wycofany Qwen3-4B generował najszybciej i
   popełnił błąd w dopełniaczu. Szybkość nie zastępuje jakości językowej.
2. Bielik-Minitron 7B kosztuje o połowę mniej pamięci niż modele 11B–12B i jest szybszy, a w teście
   odmienił słowo poprawnie. Dlatego jest domyślnym wyborem do skryptów.
3. Bielik 11B wybieraj, gdy liczy się styl odpowiedzi, a czas jest drugorzędny.
4. PLLuM 12B był w pomiarze najwolniejszy i miał najdłuższą odpowiedź; wybieraj go, gdy zależy na
   jego sposobie pisania, a nie na tempie.
5. Pomiar dotyczy jednego polecenia. Traktuj liczby jako rząd wielkości, nie gwarancję: czas zależy
   od długości promptu, długości odpowiedzi, obciążenia serwera i liczby wątków.

Qwen3-4B został wycofany z użycia do czatu po polsku. W katalogu enkoderów obrazu zostaje jako
enkoder tekstu modeli obrazu, a nie model rozmowy.

## Zasada: lokalny model nie myśli za agenta

Lokalne modele GGUF to funkcja produktu działającego offline. Agent do własnego rozumowania
(podsumowanie, analiza, kod na potrzeby agenta) używa swojego modelu docelowego, nie `llama-cli`.
Powody: lokalne modele na procesorze generują kilka tokenów na sekundę, są słabsze od modelu
docelowego i błędy gramatyczne lub merytoryczne trudno wychwycić bez człowieka. Użycie `llama-cli`
jest uzasadnione, gdy dane nie mogą opuścić serwera, gdy testujesz model przed wdrożeniem lub gdy
zlecenie wprost żąda lokalnego modelu.

## Planowanie pamięci i czasu

Reguły szacunkowe oparte na tabeli:

| Zasób | Reguła |
|---|---|
| pamięć | model 7B Q5 zajmuje około 5,5 GB, modele 11B–12B Q4 około 12–13 GB; dolicz pamięć kontekstu rosnącą z `-c` |
| czas wczytania | od kilkunastu sekund dla większych plików; płacisz go przy każdym wywołaniu `llama-cli` |
| czas generowania | liczba tokenów podzielona przez tempo (5–7 tokenów na sekundę dla modeli 7B–12B) |
| równoległość | jeden ciężki model naraz; kilka modeli jednocześnie wypycha procesy z pamięci |

Przykład: odpowiedź 80 tokenów modelem Minitron 7B to około 12 sekund generowania plus wczytanie.
Ta sama odpowiedź modelem PLLuM 12B to około 15 sekund generowania plus dłuższe wczytanie.

Przed uruchomieniem sprawdź wolną pamięć poleceniem `free -g`. Gdy wolnej pamięci jest mniej niż
rozmiar modelu z zapasem, wybierz mniejszy model albo zaczekaj na zakończenie innych zadań.
Ciężkie wywołania uruchamiaj z `nice -n 19` i, jeśli to możliwe, `ionice -c3`, żeby nie zabierać
zasobów innym użytkownikom serwera.

## Dobór modelu do zadania

| Zadanie | Model |
|---|---|
| szybki test, że wywołanie działa | Bielik-Minitron 7B |
| krótki tekst po polsku w skrypcie | Bielik-Minitron 7B |
| tekst, w którym liczy się styl | Bielik 11B |
| porównanie z innym polskim modelem | PLLuM 12B i Bielik na tym samym poleceniu |
| osadzenia i reranking | nie `llama-cli`: użyj `llama-server` z trybem osadzeń lub rerankingu |
| pytanie o obraz | `llama-mtmd-cli` |

## Jak porównywać modele rzetelnie

1. Jedno i to samo polecenie dla wszystkich modeli, najlepiej zapisane w pliku.
2. Ta sama liczba wątków i ten sam limit tokenów.
3. Zmierz czas zewnętrznie (`date +%s` przed i po), bo czas wypisany przez program obejmuje tylko
   część pracy.
4. Odczytaj odpowiedzi samodzielnie: automat sprawdzi, że plik jest niepusty, ale nie sprawdzi
   odmiany słów.
5. Nie wyciągaj wniosków z jednego uruchomienia; powtórz przy innym poleceniu.

## Licencje modeli

Licencja programu (MIT) nie obejmuje modeli. Przed użyciem odpowiedzi w materiale dla klienta
sprawdź kartę konkretnego modelu: Bielik, PLLuM, Qwen i modele bge mają odrębne warunki. Paczka nie
podaje ich treści, bo źródła jej nie zawierają.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-cli` · danaco-id-0038 · plik `references/modele-i-wydajnosc.md`
