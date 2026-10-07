import sys, unicodedata
def n(s): return ' '.join(s.split())
r, h = n(open(sys.argv[1]).read()), n(open(sys.argv[2]).read())
d = list(range(len(h)+1))
for i in range(1, len(r)+1):
    p, d[0] = d[0], i
    for j in range(1, len(h)+1): p, d[j] = d[j], min(d[j]+1, d[j-1]+1, p + (r[i-1] != h[j-1]))
pl = set('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ'); bp = sum(1 for c in r if c in pl); ok = sum(1 for c in h if c in pl)
print(f'CER {100*d[-1]/len(r):.1f}%  polskie znaki we wzorcu {bp}, w wyniku {ok}')
