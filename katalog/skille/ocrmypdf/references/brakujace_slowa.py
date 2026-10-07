# Błąd słów niezależny od kolejności czytania: odsetek słów wzorca nieodnalezionych w OCR (multizbiory).
import sys
from collections import Counter
w=Counter(open(sys.argv[1]).read().split()); o=Counter(open(sys.argv[2]).read().split())
brak=sum((w-o).values()); print("brakujące słowa: %d/%d (%.1f%%), np. %s" % (brak, sum(w.values()), 100*brak/sum(w.values()), list((w-o).elements())[:6]))
