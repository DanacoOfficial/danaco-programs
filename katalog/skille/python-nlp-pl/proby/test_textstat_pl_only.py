import textstat
textstat.set_lang("pl")
tekst = open("tekst1.txt", encoding="utf-8").read()
print("flesch_reading_ease:", textstat.flesch_reading_ease(tekst))
print("lexicon_count:", textstat.lexicon_count(tekst))
print("sentence_count:", textstat.sentence_count(tekst))
print("syllable_count:", textstat.syllable_count(tekst))
print("gunning_fog:", textstat.gunning_fog(tekst))
