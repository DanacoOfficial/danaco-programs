import stanza
nlp = stanza.Pipeline("pl", processors="tokenize")  # bez download_method=None (domyslne DOWNLOAD_RESOURCES)
print("OK")
