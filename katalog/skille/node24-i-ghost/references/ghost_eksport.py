#!/usr/bin/env python3
"""Eksport całej treści Ghost (wpisy, strony, tagi, użytkownicy, ustawienia) do JSON przez Admin API – kopia
zapasowa bez interakcji (`ghost backup` w trybie --no-prompt kończy się błędem „Prompts have been disabled”).
Użycie: python3 ghost_eksport.py http://127.0.0.1:PORT plik_hasla wynik.json   (e-mail: GHOST_EMAIL)"""
import json, os, sys, urllib.request, http.cookiejar
baza, plik_hasla, wynik = sys.argv[1].rstrip('/'), sys.argv[2], sys.argv[3]
api = baza + '/ghost/api/admin'
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
H = {'Content-Type': 'application/json', 'Origin': baza, 'Accept-Version': 'v6.0'}
op.open(urllib.request.Request(api + '/session/', method='POST', headers=H, data=json.dumps(
    {'username': os.environ.get('GHOST_EMAIL', 'redakcja@example.com'), 'password': open(plik_hasla).read().strip()}).encode()))
d = json.loads(op.open(urllib.request.Request(api + '/db/', headers=H)).read())
json.dump(d, open(wynik, 'w', encoding='utf-8'), ensure_ascii=False)
dane = d['db'][0]['data']
print(f"Ghost {d['db'][0]['meta']['version']}: tabel {len(dane)}, wpisów {len(dane['posts'])}, tagów {len(dane['tags'])} → {wynik}")
