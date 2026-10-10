#!/usr/bin/env python3
# skill: slowa-kluczowe · danaco-id: danaco-id-1105 · program: slowa-kluczowe · plik: scripts/frazy_wsadowo.py
"""Frazy kluczowe dla wielu plików naraz (model ładowany raz) z łączeniem form odmiany.

Uruchamiaj przez scripts/frazy-wsadowo.sh (Python środowiska nlp-pl, model MMLW z nakładki):
  frazy-wsadowo.sh teksty/*.txt [-n 8] [--mmr 0.4] [--ngram 1-3] [--tsv wynik.tsv]
Różnice wobec `slowa-kluczowe`: (1) model i spaCy ładują się raz dla całego wsadu, (2) kandydaci mogą
zawierać przyimek między rzeczownikami ("ekspres do kawy", "filtr do wody"), (3) frazy o tym samym
lemacie są łączone ("młynek żarnowy" / "młynkiem żarnowym") - zostaje forma z najwyższym wynikiem;
lemat (klucz grupy) trafia do --tsv. Domyślnie bez MMR; wątki torch: zmienna WATKI (domyślnie 4).
"""
import argparse, os, sys, time

PRZYIMKI = {"do", "z", "ze", "na", "dla", "bez", "od", "w", "we", "pod", "przed", "po"}


def kandydaci(doc, lo, hi):
    wynik = {}
    for zd in doc.sents:
        t = list(zd)
        for i in range(len(t)):
            for dl in range(lo, hi + 1):
                okno = t[i:i + dl]
                if len(okno) < dl or okno[0].is_stop or okno[-1].pos_ not in ("NOUN", "PROPN", "ADJ"):
                    continue
                ok = all(x.pos_ in ("NOUN", "PROPN", "ADJ") or
                         (0 < j < dl - 1 and x.lower_ in PRZYIMKI and okno[j - 1].pos_ in ("NOUN", "PROPN"))
                         for j, x in enumerate(okno))
                if not ok or not any(x.pos_ in ("NOUN", "PROPN") for x in okno):
                    continue
                forma = " ".join(x.text.lower() for x in okno)
                lemat = " ".join(x.lemma_.lower() for x in okno)
                wynik.setdefault(forma, lemat)
    return wynik


def main():
    a = argparse.ArgumentParser()
    a.add_argument("pliki", nargs="+"); a.add_argument("-n", type=int, default=8)
    a.add_argument("--mmr", type=float, default=0.0, help="0 = bez MMR (różnorodność daje łączenie lematów)"); a.add_argument("--ngram", default="1-3")
    a.add_argument("--tsv")
    o = a.parse_args()
    lo, hi = (int(x) for x in o.ngram.split("-"))
    t0 = time.time()
    import spacy, torch
    torch.set_num_threads(int(os.environ.get("WATKI", "4")))       # serwer współdzielony: bez limitu ok. 9 rdzeni
    from keybert import KeyBERT
    from sentence_transformers import SentenceTransformer
    nlp = spacy.load("pl_core_news_lg", disable=["ner"])
    kb = KeyBERT(model=SentenceTransformer(os.environ["MMLW_MODEL"], device="cpu"))
    print(f"# modele załadowane w {time.time() - t0:.1f} s", file=sys.stderr)
    wiersze = []
    for p in o.pliki:
        t1 = time.time()
        tekst = open(p, encoding="utf-8").read()
        kand = kandydaci(nlp(tekst), lo, hi)
        kw = kb.extract_keywords(tekst, candidates=sorted(kand), keyphrase_ngram_range=(lo, hi),
                                 use_mmr=o.mmr > 0, diversity=o.mmr, top_n=o.n * 5,
                                 stop_words=None)   # domyślne angielskie stop-słowa usuwają "do" i niszczą "ekspres do kawy"
        najlepsze = {}
        for fraza, wynik in kw:                       # jedna fraza na lemat, najwyższy wynik
            lem = kand.get(fraza, fraza)
            if lem not in najlepsze or wynik > najlepsze[lem][0]:
                najlepsze[lem] = (wynik, fraza)
        top = sorted(najlepsze.items(), key=lambda x: -x[1][0])[:o.n]
        print(f"== {p} ({time.time() - t1:.1f} s)")
        for lem, (wynik, fraza) in top:
            print(f"{wynik:.3f}\t{fraza}")
            wiersze.append((p, f"{wynik:.3f}", lem, fraza))
    if o.tsv:
        with open(o.tsv, "w", encoding="utf-8") as f:
            f.write("plik\twynik\tlemat\tforma\n")
            f.writelines("\t".join(w) + "\n" for w in wiersze)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `slowa-kluczowe` · danaco-id-1105 · plik `scripts/frazy_wsadowo.py`
