# skill: python-nlp-pl
# danaco-id: danaco-id-0440
# program: python-nlp-pl
# plik: scripts/tematy-bertopic.py
import argparse
import os

import spacy
from bertopic import BERTopic
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer


def wczytaj_dokumenty(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return [wiersz.strip() for wiersz in plik if wiersz.strip()]


def main():
    parser = argparse.ArgumentParser(description="Grupowanie krótkich polskich tekstów w tematy (BERTopic, model MMLW)")
    parser.add_argument("plik", help="plik UTF-8, jeden dokument w wierszu")
    parser.add_argument("--min-temat", type=int, default=2, help="minimalna liczba dokumentów w temacie")
    argumenty = parser.parse_args()
    dokumenty = wczytaj_dokumenty(argumenty.plik)
    stop_slowa = list(spacy.load("pl_core_news_lg", disable=["ner", "parser", "lemmatizer"]).Defaults.stop_words)
    model = SentenceTransformer(os.environ["MMLW_MODEL"], device="cpu")
    osadzenia = model.encode(dokumenty)
    wektoryzator = CountVectorizer(stop_words=stop_slowa)
    temat = BERTopic(embedding_model=model, min_topic_size=argumenty.min_temat, vectorizer_model=wektoryzator)
    tematy, _ = temat.fit_transform(dokumenty, osadzenia)
    print("tematy:", tematy)
    print("dokumentów:", len(dokumenty))


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-nlp-pl` · danaco-id-0440 · plik `scripts/tematy-bertopic.py`
