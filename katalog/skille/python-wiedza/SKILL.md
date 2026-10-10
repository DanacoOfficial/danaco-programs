---
name: python-wiedza
description: "Interpreter Pythona 3.13 środowiska wiedza (CPU, offline): osadzenia tekstu sentence-transformers z polskimi modelami MMLW i bge-m3 na dysku, reranker bge-reranker-v2-m3, baza wektorowa qdrant-client w trybie :memory:, transformers i torch, scikit-learn, sympy, psycopg, fastembed. Używaj zawsze, gdy trzeba napisać własny skrypt wyszukiwania semantycznego lub prototypu RAG po polsku, ocenić modele wyszukiwania na danych klienta, wytrenować prosty klasyfikator tekstu, policzyć coś symbolicznie albo zapisać wektory do PostgreSQL z Pythona. Gotowe grupowanie fraz i ranking bez pisania kodu to osadzenia-pl, serwer API modelu to transformers serve, pobieranie modeli to hf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-wiedza; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0046
  program: python-wiedza
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "Python 3.13.15, torch 2.14.0+cpu, transformers 5.17.0, sentence-transformers 6.0.1"
---

# python-wiedza

`python-wiedza` to interpreter środowiska `/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza`
(nakładka `exec`, nie dowiązanie — dowiązanie gubiłoby `pyvenv.cfg` i pakiety). Służy do własnego kodu
na modelach tekstowych leżących na dysku: wyszukiwanie semantyczne, RAG, klasyfikacja, obliczenia.

## Kiedy ten program, a kiedy inny

| Zadanie | Wybór |
|---|---|
| własny skrypt: osadzenia, ranking, Qdrant w pamięci, ocena modeli | `python-wiedza` |
| grupowanie fraz albo ranking tekstów bez pisania kodu | `osadzenia-pl` |
| model generatywny jako serwer API zgodny z OpenAI | `transformers serve` |
| szybki czat z dużym modelem na CPU | `llama-server`, `bielik` (GGUF) |
| trwała baza wektorowa dla wielu procesów | usługa `qdrant` (skill `qdrant`) |
| pobranie albo zbadanie modelu, cache Hugging Face | `hf` |
| obrazy (diffusers) | `python-obrazy` |

## Środowisko

| Pakiet | Wersja |
|---|---|
| Python | 3.13.15 |
| torch | 2.14.0+cpu (bez CUDA) |
| transformers / sentence-transformers | 5.17.0 / 6.0.1 |
| qdrant-client / fastembed / onnxruntime | 1.19.0 / 0.8.0 / 1.30.0 |
| scikit-learn / sympy / numpy / psycopg | 1.9.1 / 1.14.0 / 2.5.3 / 3.3.5 |

Modele w `/danaco-nexus/danaco-programs/modele/tekst/`:

| Model | Rozmiar | Do czego |
|---|---|---|
| `mmlw-retrieval-roberta-large` | 846 MB, 1024 wym., do 512 tokenów | wyszukiwanie po polsku; zapytanie z przedrostkiem `zapytanie: ` |
| `bge-m3` (także `onnx/`) | 4,3 GB, 1024 wym., do 8192 tokenów | teksty wielojęzyczne i długie |
| `bge-reranker-v2-m3` | 2,2 GB | ponowne ustawienie 5–20 kandydatów (`CrossEncoder`) |

Model obrazu w `/danaco-nexus/danaco-programs/modele/obraz/`:

| Model | Rozmiar | Do czego |
|---|---|---|
| `clip-vit-large-patch14` (Hugging Face, `model.safetensors`) | 1,7 GB, wektor 768 wym. | oś obrazu: zdanie i obraz w jednej przestrzeni (wyszukiwanie obrazów opisem, dopasowanie obrazu do opisu); `CLIPModel` i `CLIPProcessor` z `local_files_only=True`; ładowanie ok. 5 s |

## Zasady i pułapki

- **Tryb offline.** W powłoce są `HF_HUB_OFFLINE=1` i `TRANSFORMERS_OFFLINE=1`, więc model podawaj ścieżką
  z dysku, nie nazwą z Hub — nazwa kończy się `OSError` albo `ValueError: Could not load model`.
- **fastembed nie ma modeli w cache.** `TextEmbedding("BAAI/bge-small-en-v1.5")` kończy się
  `Could not load model ... from any source` (sprawdzone 2026-10-10). Pobranie modelu to decyzja (skill `hf`);
  do osadzeń używaj sentence-transformers z modeli na dysku.
- **Przedrostek MMLW.** Zapytanie koduj jako `"zapytanie: " + tekst`, dokumenty bez przedrostka — tak model
  był uczony. W pomiarze 02.10.2026 (18 fragmentów regulaminu, 12 pytań innymi słowami) MMLW z przedrostkiem
  trafiło 12/12, bez przedrostka 11/12, bge-m3 11/12, bge-m3 z rerankerem 12/12.
- **Czas.** Serwer jest współdzielony: wczytanie MMLW i zakodowanie kilku zdań trwa od kilku sekund do ponad
  minuty przy dużym obciążeniu. Ogranicz wątki (`torch.set_num_threads(8)` albo `OMP_NUM_THREADS=8`) i uruchamiaj
  z `nice -n 19`; model wczytuj raz i koduj partiami.
- **Qdrant `:memory:` znika z procesem.** Dobre do prototypu i testu; dane trwałe trzymaj w usłudze `qdrant`.
  Wymiar `VectorParams(size=…)` musi równać się wymiarowi wektora — błąd wychodzi dopiero przy `upsert`.
- **Filtr payload ogranicza zbiór przed rankingiem** — jedną kolekcją obsłużysz wielu klientów
  (`klient_id` w payload) zamiast kolekcji na klienta.
- **Klasyfikator na kilku przykładach** zgaduje. TF-IDF na n-gramach znakowych radzi sobie z odmianą polskich
  słów; do realnej klasyfikacji zbierz dziesiątki przykładów na klasę albo porównuj osadzenia z wzorcami.
- **psycopg** łącz z bazą projektu albo z klastrem próbnym na własnym gnieździe; produkcyjnych 5432/5433 nie
  używaj do prób.
- Pakietów nie doinstalowuj do tego środowiska — jest wspólne dla `hf`, `transformers`, `osadzenia-pl`.

## Wzorce kodu

Ranking z MMLW:

```python
from sentence_transformers import SentenceTransformer
m = SentenceTransformer("/danaco-nexus/danaco-programs/modele/tekst/mmlw-retrieval-roberta-large", device="cpu")
D = m.encode(dokumenty, normalize_embeddings=True)
q = m.encode("zapytanie: " + pytanie, normalize_embeddings=True)
ranking = (D @ q).argsort()[::-1]
```

Reranker na kandydatach:

```python
from sentence_transformers import CrossEncoder
ce = CrossEncoder("/danaco-nexus/danaco-programs/modele/tekst/bge-reranker-v2-m3", device="cpu")
oceny = ce.predict([(pytanie, dokumenty[i]) for i in kandydaci])
```

Gotowy potok (osadzenia → Qdrant w pamięci → wyszukiwanie z filtrem) jest w `scripts/wyszukaj.py`.

## Przepisy

`SKILL_DIR` wskazuje katalog paczki. Przepisy 1 i 2 wczytują MMLW, stąd limit czasu.

### Przepis 1: wyszukiwanie semantyczne z Qdrant w pamięci

```bash przepis
cat > dok.txt <<'KONIEC'
faktury|Faktury wystawiamy w ciągu 7 dni od zakończenia usługi i wysyłamy je e-mailem w formacie PDF.
serwis|Technik przyjeżdża na przegląd w ciągu 24 godzin od złożenia zamówienia w aplikacji.
serwis|Przegląd klimatyzacji obejmuje czyszczenie filtrów, odgrzybianie i kontrolę szczelności.
umowa|Zamówienie można anulować bez opłat do 12 godzin przed planowaną wizytą technika.
umowa|Gwarancja na wymienione części wynosi 24 miesiące i obejmuje wady fabryczne.
KONIEC
OMP_NUM_THREADS=8 nice -n 19 python-wiedza $SKILL_DIR/scripts/wyszukaj.py dok.txt "po jakim czasie przychodzi dokument księgowy" -k 2 | head -1
# limit: 600
# oczekiwane: Faktury wystawiamy w ciągu 7 dni
```

Pytanie nie zawiera słowa „faktura”, a pierwszy wynik to fragment o fakturach — ranking działa po znaczeniu.

### Przepis 2: filtr kategorii w Qdrant

```bash przepis
cat > dok.txt <<'KONIEC'
faktury|Faktury korygujące wystawiamy na wniosek klienta w ciągu 14 dni od zgłoszenia.
serwis|Technik przyjeżdża na przegląd w ciągu 24 godzin od złożenia zamówienia w aplikacji.
umowa|Zamówienie można anulować bez opłat do 12 godzin przed planowaną wizytą technika.
umowa|Gwarancja na wymienione części wynosi 24 miesiące i obejmuje wady fabryczne.
KONIEC
OMP_NUM_THREADS=8 nice -n 19 python-wiedza $SKILL_DIR/scripts/wyszukaj.py dok.txt "czy mogę odwołać wizytę" --kategoria umowa -k 5
# limit: 600
# oczekiwane: Zamówienie można anulować
# oczekiwane: wyników: 2
```

### Przepis 3: klasyfikator zgłoszeń scikit-learn

```bash przepis
python-wiedza - <<'KONIEC'
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
uczace = [("nie dostałem faktury za marzec", "faktury"), ("proszę o korektę faktury", "faktury"),
          ("faktura ma zły NIP", "faktury"), ("ekspres przecieka od wczoraj", "awaria"),
          ("urządzenie nie włącza się", "awaria"), ("ekspres głośno buczy i nie mieli", "awaria")]
model = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)), LogisticRegression(max_iter=1000))
model.fit([t for t, _ in uczace], [k for _, k in uczace])
print("wynik:", model.predict(["gdzie jest moja faktura", "ekspres nie włącza się po odkamienianiu"]).tolist())
KONIEC
# oczekiwane: wynik: ['faktury', 'awaria']
```

### Przepis 4: sympy — wynik dokładny, nie przybliżony

```bash przepis
python-wiedza -c "import sympy as s; x = s.symbols('x'); print(s.integrate(s.exp(-x**2), (x, -s.oo, s.oo)), s.diff(x**3 + 2*x, x))"
# oczekiwane: sqrt(pi) 3*x**2 + 2
```

### Przepis 5: polecenia pakietów środowiska (aliasy)

```bash przepis
f2py -v
torchrun --help | grep -o -- '--nproc-per-node' | head -1
onnxruntime_test --help | grep -o 'Simple ONNX Runtime Test Tool'
# oczekiwane: 2.5.3
# oczekiwane: --nproc-per-node
# oczekiwane: Simple ONNX Runtime Test Tool
```

### Przepis 6: oś obrazu CLIP, dopasowanie obrazu do opisu

```bash przepis
# limit: 300
# opcja-spoza-pomocy: --obrazy — scripts/dopasuj-obraz-do-opisu.py
# opcja-spoza-pomocy: --opisy — scripts/dopasuj-obraz-do-opisu.py
python-wiedza -c "
from PIL import Image
for kolor in ('red', 'blue'):
    Image.new('RGB', (224, 224), kolor).save(kolor + '.png')
"
OMP_NUM_THREADS=8 python-wiedza "$SKILL_DIR/scripts/dopasuj-obraz-do-opisu.py" --obrazy red.png blue.png --opisy "a red square" "a blue square" 2> /dev/null
# oczekiwane: red.png	a red square
# oczekiwane: blue.png	a blue square
```

Model leży w katalogu modeli, więc skrypt ładuje go z dysku w trybie offline. Wektory obrazu i tekstu
(`get_image_features`, `get_text_features`) wolno porównywać iloczynem skalarnym po normalizacji.

## Aliasy

| Polecenie | Co to jest |
|---|---|
| `f2py` | kompilator modułów Fortranu dla numpy 2.5.3 (`f2py -c plik.f90 -m modul`) |
| `torchrun` | uruchamianie rozproszone torch; na tym serwerze (CPU) tylko `--nproc-per-node` procesów lokalnych |
| `onnxruntime_test` | pomiar czasu wykonania modelu ONNX: `onnxruntime_test model.onnx 100` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/wyszukaj.py` | gdy potrzebujesz działającego wyszukiwania po polsku z Qdrant w pamięci i filtrem kategorii (przepisy 1–2) |
| `scripts/dopasuj-obraz-do-opisu.py` | gdy trzeba dopasować obrazy do opisów tekstowych modelem CLIP (przepis 6) albo wyszukiwać obrazy zdaniem |
| `scripts/ocena-wyszukiwania.py` | gdy wybierasz model do RAG: trafienie@1 i MRR dla bge-m3, MMLW i rerankera na własnych parach pytanie–fragment |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-wiedza` · danaco-id-0046 · plik `SKILL.md`
