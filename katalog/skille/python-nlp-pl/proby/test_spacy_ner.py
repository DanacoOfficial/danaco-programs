import spacy
nlp = spacy.load("pl_core_news_lg")
print("piperines:", nlp.pipe_names)
doc = nlp("Danaco Nexus działa na serwerze ns341156 w Polsce. Marek Kowalski pracuje w firmie Danaco Group od 2020 roku.")
for ent in doc.ents:
    print(ent.text, ent.label_)
