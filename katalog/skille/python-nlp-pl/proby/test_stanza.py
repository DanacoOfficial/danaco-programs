import time, os
print("STANZA_RESOURCES_DIR=", os.environ.get("STANZA_RESOURCES_DIR"))
import stanza
t0=time.time()
nlp = stanza.Pipeline("pl", processors="tokenize,pos,lemma,depparse", download_method=None,
                       dir=os.environ.get("STANZA_RESOURCES_DIR"))
print("load", time.time()-t0)
doc = nlp("Agent Nexusa automatyzuje tworzenie treści na strony internetowe.")
for sent in doc.sentences:
    for w in sent.words:
        print(w.id, w.text, w.lemma, w.upos, w.deprel, w.head)
