# skill: python-nlp-pl
# danaco-id: danaco-id-0440
# program: python-nlp-pl
# plik: scripts/ocena-lematow-i-encji.py
import time

import spacy
import stanza

ZDANIA = [
    ("Dzieci poszły z psami do lasu.", {"Dzieci": "dziecko", "poszły": "pójść", "psami": "pies", "lasu": "las"}),
    ("Najlepsi ludzie mieszkają w małych miastach.", {"Najlepsi": "dobry", "ludzie": "człowiek", "mieszkają": "mieszkać", "małych": "mały", "miastach": "miasto"}),
    ("Wzięliśmy ze sobą dwa koty i trzy myszy.", {"Wzięliśmy": "wziąć", "koty": "kot", "myszy": "mysz"}),
    ("Rzeki wylały po ulewnych deszczach w górach.", {"Rzeki": "rzeka", "wylały": "wylać", "ulewnych": "ulewny", "deszczach": "deszcz", "górach": "góra"}),
    ("Przyjaciele Anny przyjechali wczoraj samochodami.", {"Przyjaciele": "przyjaciel", "Anny": "Anna", "przyjechali": "przyjechać", "samochodami": "samochód"}),
    ("Szliśmy przez puste ulice, które znaliśmy od dziecka.", {"Szliśmy": "iść", "puste": "pusty", "ulice": "ulica", "znaliśmy": "znać", "dziecka": "dziecko"}),
]
ENCJE = [
    ("Jan Kowalski pracuje w firmie Orlen w Płocku od 2019 roku.", {("Jan Kowalski", "persName"), ("Orlen", "orgName"), ("Płocku", "placeName")}),
    ("Prezydent Warszawy spotkał się z przedstawicielami Uniwersytetu Jagiellońskiego.", {("Warszawy", "placeName"), ("Uniwersytetu Jagiellońskiego", "orgName")}),
    ("Maria Skłodowska-Curie urodziła się w Warszawie.", {("Maria Skłodowska-Curie", "persName"), ("Warszawie", "placeName")}),
]

start = time.time()
nlp = spacy.load("pl_core_news_lg")
czas_spacy = time.time() - start
start = time.time()
potok = stanza.Pipeline("pl", processors="tokenize,mwt,pos,lemma,ner", download_method=None, verbose=False)
czas_stanza = time.time() - start


def lematy_spacy(zdanie):
    return {token.text: token.lemma_ for token in nlp(zdanie)}


def lematy_stanza(zdanie):
    return {token.text: token.words[0].lemma for s in potok(zdanie).sentences for token in s.tokens}


def lematy_spacy_mala_litera(zdanie):
    wynik = {}
    for indeks, token in enumerate(nlp(zdanie[0].lower() + zdanie[1:])):
        klucz = token.text[0].upper() + token.text[1:] if indeks == 0 else token.text
        wynik[klucz] = token.lemma_
    return wynik


def encje_spacy(zdanie):
    return {(e.text, e.label_) for e in nlp(zdanie).ents}


def encje_stanza(zdanie):
    return {(e.text, e.type) for e in potok(zdanie).ents}


for nazwa, funkcja in (("spaCy", lematy_spacy), ("spaCy, 1. litera mała", lematy_spacy_mala_litera), ("Stanza", lematy_stanza)):
    trafne = liczba = 0
    bledy = []
    for zdanie, wzorzec in ZDANIA:
        wynik = funkcja(zdanie)
        for forma, lemat in wzorzec.items():
            liczba += 1
            if wynik.get(forma) == lemat:
                trafne += 1
            else:
                bledy.append(f"{forma}→{wynik.get(forma)} (wzorzec {lemat})")
    print(f"{nazwa}: lematy {trafne}/{liczba} = {100 * trafne / liczba:.0f}%  błędy: {', '.join(bledy)}")

for nazwa, funkcja in (("spaCy", encje_spacy), ("Stanza", encje_stanza)):
    tp = fp = fn = 0
    nadmiarowe = []
    for zdanie, wzorzec in ENCJE:
        wynik = funkcja(zdanie)
        tp += len(wynik & wzorzec)
        fp += len(wynik - wzorzec)
        fn += len(wzorzec - wynik)
        nadmiarowe += [f"{tekst}/{typ}" for tekst, typ in wynik - wzorzec]
    print(f"{nazwa}: encje precyzja {tp / (tp + fp):.2f}, czułość {tp / (tp + fn):.2f}  nadmiarowe: {nadmiarowe}")
print(f"ładowanie: spaCy {czas_spacy:.1f} s, Stanza {czas_stanza:.1f} s")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-nlp-pl` · danaco-id-0440 · plik `scripts/ocena-lematow-i-encji.py`
