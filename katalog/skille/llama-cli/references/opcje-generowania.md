---
skill: llama-cli
danaco-id: danaco-id-0038
program: llama-cli
plik: references/opcje-generowania.md
temat: "Opcje wywołania llama-cli, tryb jednej tury i rozmowy, skrypty z limitem czasu, zasady uruchamiania w tle i w podprocesie"
---

# Opcje generowania w llama-cli

## Kiedy czytać ten plik

Czytaj ten plik, gdy piszesz skrypt wywołujący `llama-cli`, gdy wywołanie się zawiesza albo wypisuje
tylko znak `>`, gdy dobierasz `-n`, `-c` i `-t`, albo gdy musisz zdecydować, czy zadanie nadaje się
do `llama-cli`, czy do `llama-server`.

## Dwa tryby: jedna tura i rozmowa

`llama-cli` ma dwa sposoby pracy.

| Tryb | Jak się włącza | Zachowanie |
|---|---|---|
| jedna tura | `-st` albo `-no-cnv` | program wczytuje model, generuje jedną odpowiedź na `-p` i kończy |
| rozmowa | domyślny dla modeli instrukcyjnych | po pierwszej odpowiedzi program czeka na kolejne wejście z klawiatury |

W tym pliku „tryb rozmowy” oznacza interaktywny czat w terminalu. W skrypcie, podprocesie albo
zadaniu w tle nie ma kto pisać, więc proces czeka bez końca. Przy teście bez `-st` program wypisywał
puste znaki zachęty `>` przez 81 sekund i nie zwrócił żadnego wyniku. Dlatego reguła jest prosta:
w każdym wywołaniu automatycznym podaj `-st` albo `-no-cnv`.

Tryb rozmowy ma sens tylko wtedy, gdy człowiek siedzi przy terminalu i chce porozmawiać z modelem.
Agent zasadniczo nie prowadzi rozmów z `llama-cli`: do wielu pytań użyj `llama-server`.

## Opcje potwierdzone w źródłach

| Opcja | Znaczenie | Uwagi |
|---|---|---|
| `-m <plik>` | ścieżka modelu GGUF | wymagana; plik musi istnieć, bo program nie szuka modeli sam |
| `-p '<tekst>'` | prompt | w cudzysłowie; polskie znaki są dozwolone |
| `-n <liczba>` | limit generowanych tokenów | ogranicza czas; po osiągnięciu limitu odpowiedź może się urwać w pół zdania |
| `-c <liczba>` | rozmiar kontekstu | prompt i odpowiedź razem muszą się w nim zmieścić; większy kontekst to więcej pamięci |
| `-t <liczba>` | wątki procesora | przykład z rejestru używa 8 |
| `-st` | jedna tura | obowiązkowa w skryptach, o ile nie użyto `-no-cnv` |
| `-no-cnv` | bez trybu rozmowy | alternatywa dla `-st` |
| `--simple-io` | prosty tryb wejścia i wyjścia | poprawia współpracę w podprocesie |
| `--version` | wersja | próba działania z rejestru |

Pełną listę opcji wypisuje `llama-cli --help`. Opcja, której nie ma w tym pliku, może istnieć, ale
żadne źródło tej paczki jej nie potwierdza, więc przed użyciem sprawdź ją w pomocy wywołanej na
serwerze i nie przepisuj z pamięci nazw flag z innych wersji llama.cpp: nazwy zmieniają się między
wydaniami.

## Dobór `-n`, `-c` i `-t`

- `-n`: dla krótkiej odpowiedzi 40–80 tokenów wystarczy. Model 12B generuje kilka tokenów na
  sekundę, więc `-n 200` to około pół minuty samego generowania, a model 7B jest szybszy
  (patrz `references/modele-i-wydajnosc.md`).
- `-c`: nie ustawiaj kontekstu „na zapas”. Duży kontekst zwiększa zużycie pamięci, a krótki prompt
  go nie potrzebuje. Wartości 512 i 4096 pojawiają się w przykładach paczki; 4096 jest typowe dla
  serwera.
- `-t`: liczba wątków nie powinna przekraczać liczby rdzeni, które masz do dyspozycji. Gdy inne
  zadania działają równolegle, mniejsza liczba wątków daje stabilniejszy czas.

## Wzorzec skryptu

```bash
MODEL=/danaco-nexus/danaco-programs/modele/tekst/bielik-minitron-7b-v3-instruct-gguf/minitron-Bielik-7B-v3.0-Instruct-GGUF.Q5_K_M.gguf
timeout 280 nice -n 19 llama-cli -m "$MODEL" -p "$PROMPT" -n 80 -st -t 8 --simple-io > odpowiedz.txt 2>/dev/null
kod=$?
if [ "$kod" -ne 0 ] || [ ! -s odpowiedz.txt ]; then
  echo "generowanie nie powiodło się, kod $kod" >&2
  exit 1
fi
```

Elementy wzorca i ich powody:

1. Zmienna `MODEL` na początku: ścieżkę modelu zmienia się w jednym miejscu.
2. `timeout`: ostatnia obrona przed zawieszeniem; czas dobierz do `-n` i modelu.
3. `nice -n 19`: model wykorzystuje wszystkie wskazane wątki i bez obniżonego priorytetu spowalnia
   inne zadania na serwerze.
4. `2>/dev/null`: komunikaty diagnostyczne ładowania modelu trafiają na wyjście błędów i zaśmiecają
   wynik; wynik generacji jest na wyjściu standardowym. Gdy diagnozujesz problem, zapisuj błędy do
   osobnego pliku zamiast je gubić.
5. Kontrola kodu wyjścia i niepustego pliku: brak błędu z programu nie znaczy, że powstała
   odpowiedź.

Nie ukrywaj błędów na stałe: `2>/dev/null` jest dopuszczalne w przepisie, w którym o sukcesie
decyduje niepusty plik wynikowy, ale w skrypcie produkcyjnym zapisuj wyjście błędów do pliku i
pokaż je przy niepowodzeniu.

## Prompt z pliku i polskie znaki

Gdy prompt jest długi lub zawiera cudzysłowy, zapisz go w pliku i przekaż przez podstawienie
`-p "$(cat prompt.txt)"`. Heredoc z cudzysłowem w znaczniku (`<<'KONIEC'`) wyłącza rozwijanie zmiennych
powłoki, więc tekst trafia do pliku dokładnie tak, jak go napisano, razem z polskimi znakami.
Prompt dłuższy niż kontekst `-c` zostanie obcięty albo odrzucony, więc przy długich tekstach
zwiększ `-c` i licz się z większym zużyciem pamięci.

## Praca modelu instrukcyjnego

Modele z nazwą „Instruct” lub „chat” są trenowane do odpowiadania na polecenia i mają wbudowany
szablon rozmowy. W trybie jednej tury `llama-cli` stosuje ten szablon do `-p`, więc piszesz po
prostu polecenie („Wymień trzy stolice Europy.”), a nie ręcznie sklejony prompt z oznaczeniami
ról. Do zadań wymagających dokładnego formatu odpowiedzi opisz format w poleceniu i sprawdź wynik
maszynowo; model może go nie zachować.

## Uruchamianie w tle i w podprocesie

- Nie uruchamiaj `llama-cli` w tle w pętli: każde uruchomienie wczytuje model, a kilka naraz zajmuje
  pamięć wielokrotnie. Dla wielu zapytań użyj `llama-server`.
- W podprocesie (z innego programu) zawsze `-st` i `--simple-io`, a wejście standardowe odłącz
  (`< /dev/null`), żeby program nie czekał na dane z rodzica.
- Przed startem sprawdź wolną pamięć (`free -g`): model 12B zajmuje ponad 12 GB (patrz tabela
  pomiarów w `references/modele-i-wydajnosc.md`).
- Po zakończeniu pracy nie zostawiaj procesów: sprawdź, że `llama-cli` nie działa (`pgrep llama-cli`
  nic nie zwraca).

## Kiedy `llama-cli`, a kiedy `llama-server`

| Kryterium | `llama-cli` | `llama-server` |
|---|---|---|
| liczba zapytań | jedno lub kilka jednorazowych | wiele |
| model | wczytywany przy każdym wywołaniu | wczytany raz, trzymany w pamięci |
| interfejs | wiersz poleceń | HTTP zgodny z OpenAI i czat w przeglądarce |
| integracja z aplikacją | kłopotliwa | naturalna (klient OpenAI) |
| zużycie pamięci między zapytaniami | zero | model i pamięć kontekstu zajęte do zatrzymania |

Reguła praktyczna: jeśli skrypt wywoła model więcej niż kilka razy, zamień `llama-cli` na
`llama-server`.

## Co robić po niepowodzeniu

| Objaw | Co zrobić |
|---|---|
| program wisi i wypisuje `>` | dodaj `-st` albo `-no-cnv` i `timeout` |
| plik wynikowy pusty, kod 0 | sprawdź wyjście błędów (zapisz je do pliku), potwierdź ścieżkę modelu |
| plik modelu nie istnieje | sprawdź katalog `/danaco-nexus/danaco-programs/modele/tekst/`; nazwy plików potwierdza ich lista, nie pamięć |
| odpowiedź urwana w pół zdania | zwiększ `-n` |
| polecenie zabite przez `timeout` | zmniejsz `-n`, użyj szybszego modelu albo zwiększ limit |
| brak pamięci | zamknij inne ciężkie procesy, wybierz mniejszy model, zmniejsz `-c` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-cli` · danaco-id-0038 · plik `references/opcje-generowania.md`
