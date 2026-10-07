import hashlib
def szukaj(prefiks):
    i = 0
    while True:
        h = hashlib.sha256(str(i).encode()).hexdigest()
        if h.startswith(prefiks): return i
        i += 1
print(szukaj("0000000000"))
