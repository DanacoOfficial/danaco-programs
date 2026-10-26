# skill: python-wiedza
# danaco-id: danaco-id-0046
# program: python-wiedza
# plik: scripts/ocena-wyszukiwania.py
"""Wzorzec oceny wyszukiwania semantycznego po polsku: własne dokumenty (dok) i pytania z numerem
właściwego dokumentu (pyt) -> trafienie@1 i MRR dla bge-m3, mmlw-roberta-large (z prefiksem i bez) oraz rerankera.
Podmień listy dok/pyt na 20-50 przykładów z materiału klienta. Uruchom: OMP_NUM_THREADS=8 nice -n 19 python-wiedza ocena-wyszukiwania.py (wczytuje bge-m3, MMLW i reranker: kilka minut, ok. 8 GB RAM)"""
import time, numpy as np, torch
from sentence_transformers import SentenceTransformer, CrossEncoder
torch.set_num_threads(8)
dok = [
 "Faktury wystawiamy w ciągu 7 dni od zakończenia usługi i wysyłamy je e-mailem w formacie PDF.",
 "Technik przyjeżdża na przegląd w ciągu 24 godzin od złożenia zamówienia w aplikacji.",
 "Reklamację można zgłosić przez formularz na stronie albo czat; odpowiadamy w ciągu 3 dni roboczych.",
 "Płatność kartą jest możliwa przy odbiorze, a przelew należy zrealizować w terminie 14 dni.",
 "Gwarancja na wymienione części wynosi 24 miesiące i obejmuje wady fabryczne.",
 "Biuro obsługi klienta pracuje od poniedziałku do piątku w godzinach 8–18.",
 "Przegląd klimatyzacji obejmuje czyszczenie filtrów, odgrzybianie i kontrolę szczelności.",
 "Zamówienie można anulować bez opłat do 12 godzin przed planowaną wizytą technika.",
 "Dane osobowe klientów przechowujemy przez 5 lat zgodnie z przepisami podatkowymi.",
 "Rabat 10 procent przysługuje stałym klientom po trzecim zamówieniu.",
 "W weekendy dyżuruje jeden technik, który obsługuje tylko awarie pilne.",
 "Aplikacja mobilna jest dostępna na telefony z Androidem i iOS.",
 "Faktury korygujące wystawiamy na wniosek klienta w ciągu 14 dni od zgłoszenia.",
 "Technik przyjeżdża na montaż nowego urządzenia w ciągu 5 dni roboczych.",
 "Gwarancja na samą usługę serwisową wynosi 6 miesięcy od daty wykonania.",
 "Za montaż nowego urządzenia płaci się przelewem z góry, przed wizytą.",
 "Infolinia awaryjna działa całą dobę, ale tylko dla klientów z abonamentem.",
 "Wersja aplikacji na komputery jest w przygotowaniu i będzie dostępna w przyszłym roku.",
]
pyt = [("po jakim czasie od wykonania prac przychodzi dokument księgowy", 0), ("ile czekam na przegląd po zamówieniu w aplikacji", 1), ("gdzie złożyć skargę na usługę", 2),
       ("do kiedy trzeba zapłacić przelewem", 3), ("jak długo są objęte ochroną wymienione podzespoły", 4), ("kiedy mogę zadzwonić do działu obsługi w dni robocze", 5),
       ("co robicie podczas serwisu klimatyzacji", 6), ("czy mogę odwołać wizytę i do kiedy", 7), ("jak długo trzymacie moje dane", 8),
       ("czy jest zniżka dla stałych klientów", 9), ("czy w niedzielę ktoś naprawi pilną usterkę", 10), ("na jakim telefonie działa aplikacja", 11)]
def ocen(nazwa, model, pref_q='', pref_d=''):
    t = time.time(); D = model.encode([pref_d + d for d in dok], normalize_embeddings=True); Q = model.encode([pref_q + q for q, _ in pyt], normalize_embeddings=True)
    S = Q @ D.T; rangi = [int((S[i] > S[i, j]).sum()) + 1 for i, (_, j) in enumerate(pyt)]
    print(f'{nazwa:38} trafienie@1 {sum(r == 1 for r in rangi)}/12  MRR {np.mean([1/r for r in rangi]):.2f}  czas {time.time()-t:.1f} s  rangi {rangi}', flush=True)
    return S
M = '/danaco-nexus/danaco-programs/models/tekst/'
t = time.time(); bge = SentenceTransformer(M + 'bge-m3', device='cpu'); print('bge-m3 wczytanie', round(time.time()-t, 1))
S = ocen('bge-m3', bge)
t = time.time(); mm = SentenceTransformer(M + 'mmlw-retrieval-roberta-large', device='cpu'); print('mmlw wczytanie', round(time.time()-t, 1))
ocen('mmlw-roberta-large bez prefiksu', mm)
ocen('mmlw-roberta-large z "zapytanie: "', mm, pref_q='zapytanie: ')
ce = CrossEncoder(M + 'bge-reranker-v2-m3', device='cpu')
t = time.time(); traf = 0
for i, (q, j) in enumerate(pyt):
    kand = np.argsort(-S[i])[:5]; sc = ce.predict([(q, dok[k]) for k in kand]); traf += kand[int(np.argmax(sc))] == j
print(f'bge-m3 top5 + reranker bge-v2-m3: trafienie@1 {traf}/12, czas {time.time()-t:.1f} s')

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-wiedza` · danaco-id-0046 · plik `scripts/ocena-wyszukiwania.py`
