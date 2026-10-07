import os
import stanza
# BEZ dir= - sam env STANZA_RESOURCES_DIR (sprawdzamy czy stanza go respektuje automatycznie)
try:
    nlp = stanza.Pipeline("pl", processors="tokenize", download_method=None)
    print("OK bez dir=")
except Exception as e:
    print("BLAD:", type(e).__name__, e)
