import spacy
from collections import Counter
nlp = spacy.load("pl_core_news_lg", disable=["ner"])
tekst = open("tekst1.txt", encoding="utf-8").read()
doc = nlp(tekst)
lematy = [t.lemma_.lower() for t in doc if t.pos_ in ("NOUN","VERB","ADJ") and not t.is_stop]
for lemat, n in Counter(lematy).most_common(8):
    print(n, lemat)
