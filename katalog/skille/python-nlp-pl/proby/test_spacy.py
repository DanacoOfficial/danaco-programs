import time, spacy
t0=time.time()
nlp = spacy.load("pl_core_news_lg")
print("load", time.time()-t0)
doc = nlp(open("tekst1.txt", encoding="utf-8").read())
for tok in list(doc)[:15]:
    print(tok.text, tok.lemma_, tok.pos_, tok.dep_, tok.head.text)
print("---encji---")
for ent in doc.ents:
    print(ent.text, ent.label_)
