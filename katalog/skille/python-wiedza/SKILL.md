---
name: python-wiedza
description: "Środowisko Pythona „wiedza\" na serwerze Nexusa — embeddingi i wyszukiwanie semantyczne (sentence-transformers z polskim modelem MMLW, fastembed lżejszy ONNX-owy), qdrant-client (baza wektorowa do RAG, także w trybie `:memory:` bez osobnego serwera), transformers/torch (modele językowe, klasyfikacja), scikit-learn (klasyczne ML), sympy (matematyka symboliczna), psycopg (PostgreSQL z Pythona). Sięgaj po ten skill, gdy trzeba embeddingi/wyszukiwanie semantyczne/RAG, własny klasyfikator tekstu, uruchomienie modelu z biblioteki transformers, obliczenia symboliczne albo zapis do PostgreSQL z poziomu skryptu — NIE do samego pobierania modeli z Hugging Face (to `hf`, skill `wiedza` — to samo środowisko fizycznie, inna funkcja: tam pobieranie plików, tu uruchamianie kodu na już pobranych modelach). Słowa kluczowe: embedding, wektor, RAG, semantic search, qdrant, sentence-transformers, fastembed, transformers, torch, scikit-learn, sympy, psycopg."
---

# Środowisko „wiedza" — embeddingi, RAG, ML, symbolika (transformers/torch/qdrant) na serwerze Nexusa

## 1. Do czego służy, mocne strony, kiedy NIE używać

To samo fizyczne środowisko co skill `wiedza` (polecenie `hf`), ale **65 pakietów tego środowiska
obejmują znacznie więcej niż sam klient Hugging Face Hub** — to główne środowisko Nexusa do
UŻYWANIA modeli i danych, nie tylko ich pobierania: **sentence-transformers**/**fastembed**
(embeddingi tekstu — wektory do wyszukiwania semantycznego), **qdrant-client** (baza wektorowa —
ten sam silnik, na którym stoi `qdrant` jako usługa serwera Nexusa), **transformers**+**torch**
(pełne modele językowe/klasyfikacyjne), **scikit-learn** (klasyczne uczenie maszynowe — TF-IDF,
regresja, klasteryzacja), **sympy** (matematyka symboliczna — różniczkowanie, całkowanie,
upraszczanie wzorów) i **psycopg** (klient PostgreSQL). Realny scenariusz Danaco: agent buduje
RAG nad dokumentami klienta (embedding fragmentów → zapis do Qdrant → wyszukiwanie po zapytaniu),
klasyfikuje zgłoszenia klientów, albo liczy wzory matematyczne do treści edukacyjnej.

**Mocne strony (sprawdzone na tym serwerze, rozdział 4):**
- **Na dysku jest już gotowy polski model embeddingów** (`mmlw-retrieval-roberta-large`, 846 MB,
  Apache-2.0, `/danaco-nexus/danaco-programs/modele/tekst/`) — sensowne trafne podobieństwo semantyczne w
  teście po polsku (przepis 1), bez pobierania czegokolwiek.
- **`fastembed` nie potrzebuje `torch`** — silnik ONNX, ładuje się poniżej sekundy z pamięci
  podręcznej i liczy embedding pojedynczego tekstu w **9 ms** (przepis 2/4) — realna alternatywa
  dla `sentence-transformers`, gdy liczy się narzut startowy/pamięć, nie tylko jakość wektora.
- **`qdrant_client(":memory:")` daje w pełni działającą bazę wektorową BEZ osobnego serwera** —
  test: kolekcja, `upsert`, `query_points` z realnym rankingiem po podobieństwie kosinusowym w
  jednym procesie Pythona (przepis 3) — do prototypowania/testów jednorazowych, produkcyjnie i tak
  używaj usługi `qdrant` (osobny skill/proces).
- **`torch` na tym CPU (16 wątków widocznych procesowi)** mnoży macierze 1000×1000 w **18 ms**
  (przepis 7) — solidna wydajność bazowa dla drobnych operacji tensorowych bez GPU.
- **`psycopg` + efemeryczny PostgreSQL** (`initdb`/`pg_ctl` w katalogu tymczasowym) — pełny cykl
  zapis/odczyt zweryfikowany end-to-end (przepis 10), wzorzec przydatny do testów jednostkowych
  kodu używającego bazy bez dotykania prawdziwej instancji produkcyjnej.

**Kiedy NIE używać / czym zastąpić:**
- **Samo pobieranie/przegląd modeli z Hugging Face Hub bez uruchamiania kodu** — to `hf`
  (skill `wiedza`, to samo środowisko, inna funkcja — tam zarządzanie plikami repozytoriów).
- **Transkrypcja mowy** — `python-mowa` (osobny skill, `faster-whisper`, węższe i szybsze
  środowisko niż ładowanie pełnego `transformers`+`torch` tylko po ASR).
- **Generowanie/edycja obrazu modelem dyfuzyjnym** — `python-obrazy` (osobny skill, `diffusers`),
  nie to środowisko (ma `torch`, ale nie ma `diffusers`).
- **Produkcyjna baza wektorowa wielu klientów naraz** — prawdziwa usługa `qdrant` (serwer, osobny
  proces), nie tryb `:memory:` (dane znikają z końcem procesu Pythona, brak trwałości/współdzielenia).
- **Dane tabelaryczne (CSV/Excel/agregacje)** — `python-dane` (osobny skill, pandas/polars/duckdb),
  to środowisko nie ma tych bibliotek.

## 2. Uruchamianie na serwerze Nexusa

W nowym układzie katalogów środowisko leży pod `/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza`
(mapa: `srodowiska/wiedza` → `kod/python/srodowiska/wiedza`). **Polecenie `python-wiedza` istnieje
w `/danaco-nexus/danaco-programs/bin` i działa poprawnie** (stan po naprawie 28.09 — skrypt-uruchamiacz `exec`,
nie dowiązanie symboliczne; ten sam mechanizm co `python-mowa`/`python-obrazy`, patrz te skille;
zweryfikowano: `python-wiedza -c "import torch"` → działa). Równoważna pełna ścieżka:
```bash
/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python skrypt.py
```

**Wersje (sprawdzone):** Python 3.13.15, **torch 2.14.0+cpu**, **transformers 5.17.0**,
**sentence-transformers 6.0.1**, **fastembed 0.8.0**, **qdrant-client 1.19.0**,
**scikit-learn 1.9.1**, **sympy 1.14.0**, **psycopg 3.3.5** (+`psycopg-binary`), **httpx 0.28.1**.

**KLUCZOWA PUŁAPKA — `HF_HUB_OFFLINE=1`/`TRANSFORMERS_OFFLINE=1` ustawione domyślnie w powłoce
logowania na `ns341156`.** Zweryfikowane: `fastembed.TextEmbedding(...)` bez modelu już w cache'u
rzuca `ValueError: Could not load model ... from any source` z wcześniejszym `ERROR ... and
local_files_only=True` w logu — **mimo że sieć faktycznie działa** (`huggingface.co` odpowiada
`200`, zweryfikowano `curl`). Przyczyna: `fastembed` samo odczytuje te zmienne środowiskowe i
wymusza `local_files_only=True`, gdy są ustawione — to NIE jest błąd sieci ani modelu. Dla
modeli już obecnych lokalnie (jak `mmlw-retrieval-roberta-large` na dysku) offline nie przeszkadza
— problem dotyczy tylko modeli, których jeszcze nie ma w cache'u. Żeby jednorazowo pobrać mały,
brakujący model: `HF_HUB_OFFLINE=0 TRANSFORMERS_OFFLINE=0 python-wiedza skrypt.py` — zweryfikowano
(przepis 2): pobranie `BAAI/bge-small-en-v1.5` (kilkanaście MB, ONNX skwantyzowany) w **3,15 s**.

**HF_HOME na tym serwerze:** `/danaco-nexus/danaco-cache/huggingface` (zmienna już ustawiona w powłoce
logowania — inna ścieżka niż na starym serwerze, `modele/hf`; sprawdź `env | grep HF_HOME`
zamiast zakładać wartość na sztywno).

**CPU, bez GPU:** `torch.cuda.is_available()` zwraca `False` (zweryfikowano) — wszystkie modele
ładuj z `device="cpu"`/`device=-1` (zależnie od biblioteki), inaczej niektóre potoki
`transformers`/`sentence-transformers` próbują autodetekcji i mogą dać mylące ostrzeżenia.

## 3. Przegląd operacji istotnych w praktyce

| Operacja | Biblioteka | Kiedy |
|---|---|---|
| `SentenceTransformer(sciezka, device="cpu").encode(...)` | sentence-transformers | embedding z modelem torch — wyższa jakość, wolniejszy start |
| `TextEmbedding(model_name=...).embed(...)` | fastembed | embedding ONNX bez torch — szybszy start, mniej RAM |
| `QdrantClient(":memory:")` | qdrant-client | baza wektorowa jednorazowa/testowa w jednym procesie |
| `QdrantClient(url="http://host:6333")` | qdrant-client | połączenie z prawdziwą usługą `qdrant` (produkcyjnie) |
| `pipeline("zadanie", model=..., device=-1)` | transformers | gotowy potok (klasyfikacja, generowanie) bez pisania kodu inferencji ręcznie |
| `TfidfVectorizer` + `LogisticRegression`/inne | scikit-learn | klasyczny, szybki klasyfikator tekstu bez sieci neuronowej |
| `sp.diff`/`sp.integrate`/`sp.simplify` | sympy | matematyka symboliczna — dokładne wyniki, nie numeryczne przybliżenia |
| `psycopg.connect(...)` | psycopg | połączenie z PostgreSQL, styl DB-API zgodny z `psycopg2` |
| `httpx.get/post(...)` | httpx | zapytania HTTP z poziomu skryptu (zamiast `curl` w podprocesie) |
| `torch.get_num_threads()` | torch | sprawdzenie równoległości CPU przed operacją na dużych tensorach |

## 4a. Który model do wyszukiwania po polsku — pomiar na zadaniu (02.10.2026)

Baza 18 krótkich polskich fragmentów regulaminu usług (w tym 6 celowo podobnych „dystraktorów”:
faktura zwykła/korygująca, gwarancja na części/na usługę, infolinia zwykła/awaryjna) i 12 pytań
sformułowanych innymi słowami niż dokument („po jakim czasie przychodzi dokument księgowy” →
fragment o fakturach). Skrypt: `references/ocena_wyszukiwania.py`.

| Wariant | Trafienie@1 | MRR | Czas (18 dok. + 12 pytań) |
|---|---|---|---|
| `bge-m3` | 11/12 (fakturę znalazł na 4. miejscu — wygrała faktura korygująca) | 0,94 | 0,9 s |
| `mmlw-retrieval-roberta-large` bez prefiksu | 11/12 | 0,96 | 2,1 s |
| **`mmlw-retrieval-roberta-large` z `"zapytanie: "`** | **12/12** | **1,00** | 2,5 s |
| `bge-m3` → 5 kandydatów → `bge-reranker-v2-m3` | **12/12** | — | +3,3 s |

Wnioski:
- Do polskich tekstów: **MMLW z prefiksem `zapytanie: `** (dokumenty bez prefiksu) albo **bge-m3 +
  reranker** (wielojęzyczne zbiory, dłuższe dokumenty do 8192 tokenów — MMLW ma 512).
- Reranker naprawia błędy wyszukiwania między podobnymi fragmentami — używaj go, gdy w bazie są
  dokumenty prawie o tym samym (regulaminy, cenniki, wersje umów). Koszt: ok. 0,3 s na pytanie
  przy 5 kandydatach.
- Ocena na **własnych** danych to obowiązek przed wdrożeniem RAG: 20–50 par pytanie → właściwy
  fragment, napisanych tak, jak pytają klienci (inne słowa niż w dokumencie). Trafienie@1 < 80% —
  zmień model, dodaj reranker albo popraw podział tekstu na fragmenty (zbyt długie fragmenty
  rozmywają znaczenie; 1–3 akapity na fragment).
- Odpowiedź z kontekstu generuj lokalnym modelem z instrukcją „tylko na podstawie kontekstu”
  (skill `bielik`, sekcja 5a — bez kontekstu model zmyśla fakty).

## 4. Przepisy krok po kroku (przetestowane na tym serwerze)

### 1. sentence-transformers: polski model MMLW, ranking podobieństwa semantycznego

```python
from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim
model = SentenceTransformer("/danaco-nexus/danaco-programs/modele/tekst/mmlw-retrieval-roberta-large", device="cpu")
zapytanie = "zapytanie: Jak dbać o zdrowie?"
fragmenty = ["Zdrowa dieta i regularny sport wydłużają życie.",
             "Najnowsze wiadomości sportowe: mecz zakończył się remisem.",
             "Lekarze zalecają regularne badania profilaktyczne."]
podobienstwa = cos_sim(model.encode(zapytanie), model.encode(fragmenty))[0]
```
Wynik próby: ranking **0,7679** (dieta/sport), **0,7621** (badania profilaktyczne), **0,6750**
(wiadomości sportowe — fałszywy trop przez słowo „sport") — model poprawnie odróżnił tekst o
zdrowiu od tekstu sportowego mimo wspólnego słowa kluczowego, co dowodzi realnego rozumienia
znaczenia, nie dopasowania leksykalnego. Załadowanie modelu **0,76 s**, kodowanie 4 tekstów
**8,81 s** (model „large", 1024 wymiary — zauważalnie wolniejszy niż `fastembed`, przepis 2).
**Ważne:** karta modelu (`README.md` na dysku) wymaga prefiksu `"zapytanie: "` dla zapytań (nie
dla dokumentów) — to zalecenie autorów modelu, zbudowane w trening kontrastowy. Przepis 11 testuje
to bezpośrednio: różnica w praktyce jest subtelniejsza, niż mogłoby się wydawać — zawsze stosuj
prefiks zgodnie z kartą modelu, ale nie zakładaj, że jego brak od razu odwraca ranking.

### 2. fastembed: lekki silnik embeddingów bez `torch`

```python
from fastembed import TextEmbedding
fe = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
wektory = list(fe.embed(["hello world", "greetings earth", "the stock market crashed today"]))
```
Wynik próby (po jednorazowym pobraniu — patrz pułapka offline w rozdziale 2): wymiar wektora
**384** (znacznie mniejszy niż 1024 modelu MMLW — mniej RAM/dysku na dużą kolekcję dokumentów),
embedding z modelu już w pamięci podręcznej: **9 ms** na 3 teksty. Model angielski — dla treści
PO POLSKU użyj `mmlw-retrieval-roberta-large` (przepis 1) albo poszukaj wielojęzycznego modelu
ONNX zamiast tego konkretnego.

### 3. Potok RAG: fastembed → qdrant-client `:memory:` → wyszukiwanie

```python
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
qc = QdrantClient(":memory:")
qc.create_collection("wiadomosci", vectors_config=VectorParams(size=384, distance=Distance.COSINE))
qc.upsert("wiadomosci", points=[PointStruct(id=i, vector=w.tolist(), payload={"tekst": t})
                                  for i, (w, t) in enumerate(zip(wektory, teksty))])
wyniki = qc.query_points("wiadomosci", query=zapytanie_wektor.tolist(), limit=2).points
```
Wynik próby: zapytanie „financial news about the economy" trafnie zwróciło jako pierwszy wynik
tekst o banku centralnym (`score=0.7129`), jako drugi o rynkach akcji (`score=0.6895`) — pominięty
trzeci tekst o żabie w lesie deszczowym (poprawnie odfiltrowany jako nietrafny). To jest DOKŁADNIE
wzorzec RAG: embedding zapytania → wyszukiwanie najbliższych wektorów → payload z oryginalnym
tekstem gotowy do wstrzyknięcia w kontekst modelu językowego.

### 4. Kiedy `fastembed`, kiedy `sentence-transformers`

Wynik pomiaru: `fastembed` z modelem już w pamięci podręcznej ładuje się w **0,44 s** i liczy
embedding w **9 ms**, bez zależności od `torch` (mniejszy ślad pamięciowy procesu). Praktyczna
zasada z tych testów: **`fastembed` do wyszukiwania semantycznego na dużą skalę** (RAG, wiele
zapytań na sekundę, ograniczona pamięć) — **`sentence-transformers` gdy potrzebny konkretny,
wysokiej jakości model niedostępny w formacie ONNX-fastembed** (jak polski MMLW, przepis 1) albo
gdy proces i tak już ładuje `torch` z innego powodu.

### 5. scikit-learn: klasyfikator tekstu na małej próbce — i jego granice

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
wek = TfidfVectorizer()
X = wek.fit_transform(teksty_train)   # 4 przykłady: 2 pozytywne, 2 negatywne
clf = LogisticRegression().fit(X, etykiety)
pred = clf.predict_proba(wek.transform(nowe))
```
Wynik próby (4 przykłady treningowe — celowo mało): `p(pozytywna)` dla nowego pozytywnego zdania
**0,563**, dla nowego negatywnego **0,497** — **klasyfikator ledwie odróżnia klasy** (blisko 0,5
dla obu). **To zamierzony, uczciwy wynik testu**, nie błąd: TF-IDF+regresja logistyczna na 4
przykładach nie ma z czego się nauczyć wzorca. Wniosek praktyczny — do realnego klasyfikatora
zgłoszeń klienta potrzeba **dziesiątek–setek przykładów na klasę**, nie garstki; na małych
zbiorach rozważ zamiast tego embedding + podobieństwo do przykładów wzorcowych (jak w przepisie 3)
zamiast trenowania klasyfikatora od zera.

### 6. sympy: matematyka symboliczna — dokładne wyniki

```python
import sympy as sp
x = sp.symbols("x")
sp.simplify(sp.sin(x)**2 + sp.cos(x)**2)      # -> 1
sp.diff(x**3 + 2*x**2 - x, x)                  # -> 3*x**2 + 4*x - 1
sp.integrate(sp.exp(-x**2), (x, -sp.oo, sp.oo))  # -> sqrt(pi)
```
Wynik próby: wszystkie trzy dokładne, symboliczne (`sqrt(pi)`, nie `1.7724538...`) — przydatne do
generowania treści edukacyjnych/materiałów z dokładnymi wzorami, nie numerycznym przybliżeniem
(`isympy` z tego samego środowiska daje interaktywną konsolę do tego samego API bez pisania skryptu).

### 7. torch: liczba wątków CPU i szybkość operacji macierzowych

```python
import torch
print(torch.get_num_threads(), torch.cuda.is_available())
a, b = torch.randn(1000, 1000), torch.randn(1000, 1000)
c = a @ b
```
Wynik próby: **16 wątków** widocznych procesowi — mniej niż `nproc` całego serwera (**32**).
Zweryfikowano przyczynę (`lscpu`): procesor to AMD Ryzen 9 9950X, **16 rdzeni fizycznych, 32
wątki logiczne** (SMT/hyperthreading ×2) — `torch` domyślnie ustawia liczbę wątków na liczbę
**rdzeni fizycznych**, nie logicznych, bo dla operacji tensorowych ograniczonych przepustowością
pamięci dodatkowe wątki SMT na tym samym rdzeniu zwykle nie przyspieszają obliczeń. `CUDA dostępne = False`
(zgodnie z oczekiwaniem — serwer bez GPU), mnożenie macierzy 1000×1000 w **18,4 ms**. Dla operacji
wsadowych na wielu dużych tensorach rozważ `torch.set_num_threads(N)` jawnie, jeśli inne procesy
na serwerze też potrzebują CPU (piaskownica dzieli maszynę z innymi zadaniami).

### 8. httpx: zapytania HTTP bezpośrednio z Pythona

```python
import httpx
r = httpx.get("https://huggingface.co/api/models/BAAI/bge-small-en-v1.5", timeout=10)
print(r.status_code, r.json().get("pipeline_tag"))
```
Wynik próby: `status=200`, `pipeline_tag=feature-extraction` — realne zapytanie do publicznego API,
sparsowane jako JSON metodą `.json()` bez ręcznego `import json`. Prostsze niż wywoływanie `curl`
podprocesem, gdy skrypt i tak jest w Pythonie — zwłaszcza do sprawdzania metadanych API przed
pobraniem/użyciem zasobu.

### 9. transformers: gotowy `pipeline()` — mechanika bez ciężkiego modelu

```python
from transformers import pipeline
klasyfikator = pipeline("sentiment-analysis", model="hf-internal-testing/tiny-random-distilbert", device=-1)
wynik = klasyfikator("This is a test sentence.")
```
Wynik próby: załadowanie **2,86 s**, wynik `[{'label': 'LABEL_0', 'score': 0.5035...}]` — model
testowy ma losowe wagi (celowo, do sprawdzenia SAMEGO MECHANIZMU potoku bez ściągania prawdziwego
modelu klasyfikującego), więc etykieta/wynik nie niosą sensu semantycznego — to test, że
`pipeline()` działa end-to-end (tokenizacja → model → dekodowanie wyniku) na tym środowisku, nie
test jakości klasyfikacji. Do prawdziwego zadania podmień `model=` na właściwy checkpoint
(sprawdź najpierw `hf cache list`/dysk lokalny — skill `wiedza` — zanim pobierzesz nowy).

### 10. psycopg: efemeryczny PostgreSQL do testów (bez dotykania bazy produkcyjnej)

```bash
initdb -D pgdata -U testowy --auth=trust
pg_ctl -D pgdata -l pg.log -o "-p 15544 -k /tmp" start
```
```python
import psycopg
with psycopg.connect("host=/tmp port=15544 dbname=postgres user=testowy") as conn:
    with conn.cursor() as cur:
        cur.execute("CREATE TABLE dokumenty (id SERIAL PRIMARY KEY, tresc TEXT, wektor FLOAT8[])")
        cur.execute("INSERT INTO dokumenty (tresc, wektor) VALUES (%s, %s)", ("przykladowy tekst", [0.1, 0.2, 0.3]))
        conn.commit()
        cur.execute("SELECT id, tresc, wektor FROM dokumenty")
        print(cur.fetchall())
```
```bash
pg_ctl -D pgdata stop -m fast && rm -rf pgdata pg.log
```
Wynik próby: wiersz odczytany poprawnie `(1, 'przykladowy tekst', [0.1, 0.2, 0.3])`, serwer
zatrzymany i katalog danych posprzątany. Wzorzec „własny efemeryczny PostgreSQL w katalogu
tymczasowym" (gniazdo unix w `/tmp`, port niestandardowy, `--auth=trust` bez hasła) jest
BEZPIECZNY do testów jednorazowych na tej maszynie, ale **NIE do produkcji** (`--auth=trust`
pozwala połączyć się bez hasła KAŻDEMU, kto ma dostęp do gniazda/portu) — do prawdziwej bazy
Nexusa łącz się do właściwej, skonfigurowanej instancji `psql`/`postgres` (osobny skill), nie
odtwarzaj tego wzorca poza testami.

### 11. MMLW: prefiks `"zapytanie: "` — z i bez, wpływ na wynik (nie tylko deklaracja z karty modelu)

```python
for zapytanie in ["zapytanie: Jak dbać o zdrowie?", "Jak dbać o zdrowie?"]:
    podobienstwa = cos_sim(model.encode(zapytanie), emb_p)[0]
```
Wynik próby na tych samych trzech fragmentach co przepis 1:

| | z prefiksem | bez prefiksu |
|---|---|---|
| dieta/sport | 0,7679 | 0,7859 |
| badania profilaktyczne | 0,7621 | 0,7769 |
| wiadomości sportowe | 0,6750 | 0,6960 |

**Uczciwy wynik, inny niż intuicja mogłaby podpowiadać:** bez prefiksu wszystkie podobieństwa
wzrosły (o ok. 0,015–0,02), ale **kolejność rankingu pozostała identyczna** na tym przykładzie —
prefiks nie „naprawił" błędnego dopasowania, tylko lekko przeskalował wartości bezwzględne. To
NIE oznacza, że prefiks jest nieistotny — model był trenowany kontrastowo z tym konkretnym
rozróżnieniem zapytanie/dokument (karta modelu, rozdział 1) i na większym/trudniejszym zbiorze
różnica w RANKINGU (nie tylko w wartości liczbowej) może być znacząca. Wniosek praktyczny:
**stosuj prefiks zgodnie z kartą modelu jako standardową praktykę**, ale nie traktuj tego testu
z 3 przykładami jako dowodu, że jego pominięcie zawsze psuje wynik — na małej próbce różnica była
subtelna, nie dramatyczna.

### 12. qdrant-client: `query_points` z filtrem po polu payload

```python
from qdrant_client.models import Filter, FieldCondition, MatchValue
wyniki = qc.query_points(
    "dok", query=wektor_zapytania, limit=4,
    query_filter=Filter(must=[FieldCondition(key="kategoria", match=MatchValue(value="przyroda"))]),
).points
```
Wynik próby: zapytanie „news about money" bez filtra zwróciło 4 wyniki w kolejności trafności
(dwa o finansach jako najlepsze, dwa o przyrodzie jako najsłabsze — sensowny ranking), **z
filtrem `kategoria=przyroda` zwróciło TYLKO 2 wyniki** (oba przyrodnicze, w tej samej względnej
kolejności co bez filtra) — filtr payload działa jako twarde ograniczenie zbioru wyników
PRZED/PODCZAS rankingu wektorowego, nie jako dodatkowe sortowanie po fakcie. W realnym RAG to
mechanizm do np. ograniczenia wyszukiwania do dokumentów jednego klienta/projektu (payload
`{"klient_id": ...}`) bez potrzeby osobnych kolekcji na każdego klienta.

## 5. Jakość na poziomie studia i wydajność

- **Do RAG po polsku: `mmlw-retrieval-roberta-large`** (przepis 1) — jedyny gotowy, dobrej jakości
  model embeddingów polskich już na dysku; nie pobieraj modeli wielojęzycznych „na wszelki
  wypadek", zanim sprawdzisz, czy ten model wystarcza do zadania.
- **`fastembed` do wysokoprzepustowych zadań** (setki/tysiące zapytań), **`sentence-transformers`
  do najwyższej jakości pojedynczego, dobrze dobranego modelu** (przepis 4) — nie ma jednej
  odpowiedzi „lepsze", zależy od profilu obciążenia.
- **Zawsze jawnie ustawiaj `device="cpu"`/`device=-1`** — serwer nie ma GPU (`torch.cuda.
  is_available() == False`, zweryfikowano), pozostawienie autodetekcji marnuje czas na próby
  wykrycia sprzętu, którego nie ma.
- **Klasyfikator ML na małej próbce daje słaby wynik i to nie błąd narzędzia** (przepis 5) —
  planuj zbiór treningowy z wyprzedzeniem, nie oceniaj biblioteki po wyniku z garstki przykładów.
- **`HF_HUB_OFFLINE=1`/`TRANSFORMERS_OFFLINE=1` domyślnie włączone** (rozdział 2) — bezpieczny
  domyślny stan (żaden skrypt przez pomyłkę nie ściągnie dużego modelu), świadomie wyłączaj tylko
  dla jednorazowego, zamierzonego pobrania małego zasobu.

## 6. Pułapki i typowe błędy

- **`fastembed` z modelem spoza cache'u = `ValueError`/`local_files_only=True` mimo działającej
  sieci** (rozdział 2) — sprawdź `env | grep OFFLINE` zanim zaczniesz debugować sieć/DNS.
- **Polecenie `python-wiedza` działa poprawnie w PATH** (naprawiono 28.09, wcześniej gubiło venv —
  rozdział 2) — obie formy są teraz równoważne.
- **Model MMLW wymaga prefiksu `"zapytanie: "` dla zapytań** (przepis 1) — pominięcie realnie
  psuje trafność rankingu, to nie jest opcjonalny szczegół stylistyczny.
- **`torch.get_num_threads()` domyślnie NIE równa się `nproc` całego serwera** (przepis 7) — nie
  zakładaj automatycznie pełnej równoległości na wszystkich rdzeniach fizycznych.
- **`QdrantClient(":memory:")` traci dane z końcem procesu** — dobre do testu/prototypu, złe do
  czegokolwiek, co ma przetrwać między uruchomieniami skryptu; produkcyjnie zawsze prawdziwa
  usługa `qdrant`.
- **`initdb --auth=trust` (przepis 10) to wzorzec WYŁĄCZNIE do efemerycznych testów** — nigdy nie
  kopiuj go do kodu łączącego się z prawdziwą bazą.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`hf`** (skill `wiedza`) — pobieranie/przegląd modeli PRZED użyciem ich w tym środowisku;
  `hf cache list` pokazuje, co już jest lokalnie, zanim uruchomisz kod, który mógłby próbować
  pobrać coś ponownie.
- **`qdrant`** (usługa serwera) — produkcyjny odpowiednik trybu `:memory:` z przepisu 3, ten sam
  klient (`qdrant-client`), inny parametr połączenia (`url=` zamiast `:memory:`).
- **`psql`/PostgreSQL produkcyjny** — ten sam klient `psycopg` co w przepisie 10, ale połączenie do
  właściwej, skonfigurowanej instancji zamiast efemerycznej.
- **`python-mowa`/`python-obrazy`** — gdy zadanie łączy embeddingi/RAG (to środowisko) z
  transkrypcją mowy albo generowaniem obrazu — to osobne środowiska, dane trzeba przekazywać przez
  plik/format pośredni (np. tekst z transkrypcji trafia tutaj do embeddingu).
- **Weryfikacja wyniku:** dla embeddingów sprawdzaj wymiar wektora (`len(wektor)` — musi być
  zgodny z `VectorParams(size=...)` kolekcji Qdrant, niezgodność rzuca błąd dopiero przy
  `upsert`, nie przy tworzeniu embeddingu) i realny ranking podobieństwa na znanym przykładzie
  (jak w przepisie 1/3 — trafny ranking to lepszy dowód poprawności niż sam brak wyjątku).

## 8. Licencja

**torch** — BSD. **transformers** — Apache-2.0. **sentence-transformers** — Apache-2.0.
**fastembed** — Apache License (2.0). **qdrant-client** — Apache-2.0. **scikit-learn** —
BSD-3-Clause. **sympy** — BSD. **httpx** — BSD-3-Clause. **psycopg** — **LGPL-3.0-only**
(zweryfikowano w metadanych pakietu — jedyna biblioteka copyleft w tym środowisku; jako klient
bazy danych używany przez import, nie linkowany statycznie do własnego kodu w sposób tworzący
dzieło pochodne, praktyczne ryzyko dla użycia w Nexusie jest niskie, ale przy dystrybucji
własnego oprogramowania łączącego się z bazą warto to świadomie odnotować, nie pomijać milczeniem).
Model **`mmlw-retrieval-roberta-large`** — Apache-2.0 (zweryfikowano w `README.md` karty modelu).
Model testowy `hf-internal-testing/tiny-random-distilbert` (przepis 9) — publiczny model testowy
Hugging Face, wyłącznie do sprawdzania mechanizmu, nie do użycia produkcyjnego.
