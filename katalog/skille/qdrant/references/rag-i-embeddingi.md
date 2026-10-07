---
skill: qdrant
danaco-id: danaco-id-0202
program: qdrant
plik: references/rag-i-embeddingi.md
temat: "Qdrant w systemie RAG: osadzenia, ten sam model dla zapytań i dokumentów, projekt payloadu, cache i baza relacyjna obok"
---

# Qdrant w systemie RAG

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy budujesz indeks semantyczny dokumentów, wspierasz odpowiedzi modelu językowego
kontekstem z bazy wiedzy (RAG), projektujesz strukturę payloadu albo zastanawiasz się, co trzymać w
Qdrant, a co w bazie relacyjnej.

## Spis treści

1. Co robi Qdrant, a czego nie
2. Przepływ RAG
3. Jeden model osadzeń na kolekcję
4. Wymiar i metryka
5. Projekt payloadu
6. Izolacja danych klientów
7. Cache i baza relacyjna obok
8. Kiedy Qdrant nie jest potrzebny

## 1. Co robi Qdrant, a czego nie

Qdrant przechowuje wektory (osadzenia) z metadanymi (payload) i znajduje wektory najbliższe wektorowi
zapytania. Dzięki temu zwraca dokumenty o zbliżonym znaczeniu, nawet gdy nie mają wspólnego słowa z
zapytaniem. Qdrant sam nie liczy osadzeń z tekstu: potrzebny jest osobny model osadzeń (embedder),
który zamienia tekst na wektor przed wstawieniem i przed zapytaniem. Ten skill opisuje samą bazę
wektorową.

## 2. Przepływ RAG

1. Pociętym fragmentom dokumentów policz osadzenia modelem embeddera (poza Qdrant).
2. Wstaw punkty: wektor oraz payload z tekstem źródłowym i metadanymi (`PUT .../points?wait=true`).
3. W chwili pytania użytkownika policz wektor pytania tym samym modelem.
4. Wyszukaj `N` najbliższych punktów (`POST .../points/search` z `with_payload`).
5. Wstaw teksty z payloadu do kontekstu modelu językowego przed wygenerowaniem odpowiedzi.

## 3. Jeden model osadzeń na kolekcję

Wektor zapytania i wektory dokumentów muszą pochodzić z dokładnie tego samego modelu embeddera. Mieszanie
modeli, a nawet różnych wersji tego samego modelu, daje wektory w niekompatybilnych przestrzeniach:
wyszukiwanie zwraca bezsensowne wyniki bez żadnego komunikatu o błędzie. Przy zmianie modelu zbuduj nową
kolekcję i przeindeksuj całość; nie dopisuj nowych wektorów starym modelem do istniejącej kolekcji.

Na serwerze jest model osadzeń dla polskiego tekstu (skill `osadzenia-pl`, MMLW RoBERTa large, w katalogu
modeli `tekst/mmlw-retrieval-roberta-large`). Wymiar jego wyjścia ustal z dokumentacji modelu.

## 4. Wymiar i metryka

- `vectors.size` kolekcji musi być równe wymiarowi wyjścia embeddera (typowo od 384 do 1536). Wektor o
  innej długości kończy się błędem 400 `Wrong input`; ustal wymiar przed masowym importem.
- `Cosine` to bezpieczny wybór dla większości modeli tekstu. `Dot` jest szybsze, jeśli model normalizuje
  wektory do długości 1.

## 5. Projekt payloadu

| Zasada | Powód |
|---|---|
| trzymaj metadane do filtrowania (klient, język, źródło, data) | filtr działa razem z wyszukiwaniem |
| trzymaj fragment tekstu potrzebny do kontekstu | wynik wyszukiwania od razu nadaje się do promptu |
| nie dubluj całych dużych dokumentów | payload rozdyma magazyn |
| trzymaj identyfikator rekordu źródłowego | pełną treść dociągniesz z bazy relacyjnej |
| zakładaj indeks na polach używanych w filtrach | szybkie filtrowanie |

## 6. Izolacja danych klientów

RAG per klient wymaga filtra po polu `klient` w każdym zapytaniu oraz indeksu tego pola. Zmierzone na
50 000 wektorów: filtr obejmujący 1% punktów bez indeksu pola trwał 3,7 ms, z indeksem 0,5 ms (7 razy
szybciej), a wyniki były kompletne (10 z 10). Zapomnienie o filtrze oznacza wyciek danych między klientami,
więc buduj zapytania w jednym miejscu kodu, które zawsze dokłada filtr.

## 7. Cache i baza relacyjna obok

- `valkey`: cache wyniku wyszukiwania po skrócie zapytania, gdy te same zapytania powtarzają się często.
- `postgres`: pełne dane źródłowe (treść, uprawnienia, historia). Qdrant trzyma wektor i wybrane
  metadane; pełną treść dociągaj z bazy relacyjnej po identyfikatorze znalezionego punktu.
- `jq`: przetwarzanie odpowiedzi JSON z API w skryptach powłoki.

## 8. Kiedy Qdrant nie jest potrzebny

| Potrzeba | Narzędzie |
|---|---|
| mały zbiór wektorów obok danych relacyjnych | pgvector w `postgres` |
| wyszukiwanie pełnotekstowe z literówkami | `typesense-server`, `meilisearch` |
| dokładne dopasowanie słowa, frazy, wyrażenia | `grep`, `rg`, indeksy pełnotekstowe bazy |
| cache, kolejka, licznik | `valkey` |
| główny magazyn danych transakcyjnych | `postgres` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qdrant` · danaco-id-0202 · plik `references/rag-i-embeddingi.md`
