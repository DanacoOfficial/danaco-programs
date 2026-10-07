import textstat
tekst = open("tekst1.txt", encoding="utf-8").read()
print("lang default:", textstat.flesch_reading_ease(tekst))
try:
    textstat.set_lang("pl")
    print("po set_lang pl:")
    print("flesch_reading_ease:", textstat.flesch_reading_ease(tekst))
    print("lexicon_count:", textstat.lexicon_count(tekst))
    print("sentence_count:", textstat.sentence_count(tekst))
    print("syllable_count:", textstat.syllable_count(tekst))
except Exception as e:
    print("BLAD set_lang pl:", e)
