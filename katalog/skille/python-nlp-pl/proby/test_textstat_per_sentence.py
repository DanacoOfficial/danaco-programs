import spacy, textstat
textstat.set_lang("pl")
nlp = spacy.load("pl_core_news_lg", disable=["ner"])  # bez "parser" - potrzebny do doc.sents
tekst = open("tekst1.txt", encoding="utf-8").read()
doc = nlp(tekst)
for i, sent in enumerate(doc.sents, 1):
    s = sent.text.strip()
    if not s: continue
    print(i, round(textstat.flesch_reading_ease(s), 1), s[:60])
