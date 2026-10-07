#!/usr/bin/env python3
"""Konfiguracja świeżej instancji Ghost i publikacja wpisów przez Admin API (sesja cookie), bez przeglądarki.
Użycie: python3 ghost_admin.py http://127.0.0.1:PORT wpisy.json [plik_hasla]
  wpisy.json: [{"title": "...", "html": "<p>...</p>", "tags": ["..."], "custom_excerpt": "...", "status": "published"}]
Przy pierwszym uruchomieniu zakłada właściciela (setup); hasło generuje losowo i zapisuje do pliku 0600 (nie wypisuje)."""
import json, os, secrets, sys, urllib.request, http.cookiejar

baza, plik_wpisow = sys.argv[1].rstrip('/'), sys.argv[2]
plik_hasla = sys.argv[3] if len(sys.argv) > 3 else 'ghost-haslo.txt'
EMAIL = os.environ.get('GHOST_EMAIL', 'redakcja@example.com')
api = baza + '/ghost/api/admin'
sloik = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(sloik))

def zadanie(metoda, sciezka, dane=None):
    r = urllib.request.Request(api + sciezka, method=metoda, data=None if dane is None else json.dumps(dane).encode(),
                               headers={'Content-Type': 'application/json', 'Origin': baza, 'Accept-Version': 'v6.0'})
    with op.open(r) as o:
        t = o.read()
        try:
            return json.loads(t)
        except ValueError:          # /session/ odpowiada zwykłym tekstem „Created”
            return {}

if not os.path.exists(plik_hasla):
    stan = zadanie('GET', '/authentication/setup/')['setup'][0]['status']
    if stan:
        sys.exit('Instancja już skonfigurowana, a brak pliku z hasłem.')
    haslo = secrets.token_urlsafe(18)
    with open(os.open(plik_hasla, os.O_WRONLY | os.O_CREAT, 0o600), 'w') as f:
        f.write(haslo)
    zadanie('POST', '/authentication/setup/', {'setup': [{'name': 'Redakcja', 'email': EMAIL, 'password': haslo,
                                                            'blogTitle': os.environ.get('GHOST_TYTUL', 'Blog')}]})
    print('właściciel założony:', EMAIL, '(hasło w', plik_hasla + ')')
haslo = open(plik_hasla).read().strip()
zadanie('POST', '/session/', {'username': EMAIL, 'password': haslo})
for w in json.load(open(plik_wpisow, encoding='utf-8')):
    w.setdefault('status', 'published')
    p = zadanie('POST', '/posts/?source=html', {'posts': [w]})['posts'][0]
    print(p['status'], p['url'])
