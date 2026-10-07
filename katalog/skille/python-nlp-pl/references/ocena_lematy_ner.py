# Dokładność lematyzacji i NER spaCy vs Stanza na małym zbiorze wzorcowym (ręcznie opisanym).
import time, spacy, stanza
ZDANIA = [
 ("Dzieci poszły z psami do lasu.", {"Dzieci":"dziecko","poszły":"pójść","psami":"pies","lasu":"las"}),
 ("Najlepsi ludzie mieszkają w małych miastach.", {"Najlepsi":"dobry","ludzie":"człowiek","mieszkają":"mieszkać","małych":"mały","miastach":"miasto"}),
 ("Wzięliśmy ze sobą dwa koty i trzy myszy.", {"Wzięliśmy":"wziąć","koty":"kot","myszy":"mysz"}),
 ("Rzeki wylały po ulewnych deszczach w górach.", {"Rzeki":"rzeka","wylały":"wylać","ulewnych":"ulewny","deszczach":"deszcz","górach":"góra"}),
 ("Przyjaciele Anny przyjechali wczoraj samochodami.", {"Przyjaciele":"przyjaciel","Anny":"Anna","przyjechali":"przyjechać","samochodami":"samochód"}),
 ("Szliśmy przez puste ulice, które znaliśmy od dziecka.", {"Szliśmy":"iść","puste":"pusty","ulice":"ulica","znaliśmy":"znać","dziecka":"dziecko"}),
]
NER = [("Jan Kowalski pracuje w firmie Orlen w Płocku od 2019 roku.", {("Jan Kowalski","persName"),("Orlen","orgName"),("Płocku","placeName")}),
       ("Prezydent Warszawy spotkał się z przedstawicielami Uniwersytetu Jagiellońskiego.", {("Warszawy","placeName"),("Uniwersytetu Jagiellońskiego","orgName")}),
       ("Maria Skłodowska-Curie urodziła się w Warszawie.", {("Maria Skłodowska-Curie","persName"),("Warszawie","placeName")})]
t=time.time(); nlp=spacy.load("pl_core_news_lg"); ts=time.time()-t
t=time.time(); st=stanza.Pipeline("pl", processors="tokenize,mwt,pos,lemma,ner", download_method=None, verbose=False); tt=time.time()-t
def lem_spacy(z): return {x.text: x.lemma_ for x in nlp(z)}
def lem_stanza(z): return {t.text: t.words[0].lemma for s in st(z).sentences for t in s.tokens}
def lem_spacy_mala(z):
    z2 = z[0].lower() + z[1:]; return {(k[0].upper()+k[1:] if i==0 else k): v for i,(k,v) in enumerate((x.text, x.lemma_) for x in nlp(z2))}
for nazwa, f in (("spaCy", lem_spacy), ("spaCy, 1. litera mała", lem_spacy_mala), ("Stanza", lem_stanza)):
    ok=n=0; bledy=[]
    for z, wz in ZDANIA:
        l=f(z)
        for k,v in wz.items():
            n+=1
            if l.get(k)==v: ok+=1
            else: bledy.append(f"{k}→{l.get(k)} (wzorzec {v})")
    print(f"{nazwa}: lematy {ok}/{n} = {100*ok/n:.0f}%  błędy: {', '.join(bledy)}")
def ner_spacy(z): return {(e.text, e.label_) for e in nlp(z).ents}
def ner_stanza(z): return {(e.text, e.type) for e in st(z).ents}
for nazwa, f in (("spaCy", ner_spacy), ("Stanza", ner_stanza)):
    tp=fp=fn=0; dod=[]
    for z, wz in NER:
        w=f(z); tp+=len(w & wz); fp+=len(w - wz); fn+=len(wz - w); dod+= [f"{a}/{b}" for a,b in (w - wz)]
    print(f"{nazwa}: NER precyzja {tp/(tp+fp):.2f}, czułość {tp/(tp+fn):.2f}  nadmiarowe: {dod}")
print(f"ładowanie: spaCy {ts:.1f} s, Stanza {tt:.1f} s")
