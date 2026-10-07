# Konwersja CSV (kolumny: grupa,tytul,login,haslo,url,notatki; UTF-8) do XML KeePass 2 dla
# `keepassxc-cli import`. Uzycie: python3 csv2xml.py dane.csv wynik.xml  (albo /dev/stdout w potoku).
# Sprawdzone 01.10.2026: 5 wpisow, polskie znaki i cudzyslowy zachowane.
import csv, sys, uuid, base64
from xml.sax.saxutils import escape as e
grupy = {}
for w in csv.DictReader(open(sys.argv[1], encoding='utf-8')):
    grupy.setdefault(w['grupa'], []).append(w)
def u(): return base64.b64encode(uuid.uuid4().bytes).decode()
def pole(k, v, chron=False):
    a = ' ProtectInMemory="True"' if chron else ''
    return f'<String><Key>{k}</Key><Value{a}>{e(v)}</Value></String>'
out = ['<?xml version="1.0" encoding="utf-8" standalone="yes"?>', '<KeePassFile><Meta><Generator>csv2xml</Generator></Meta><Root>',
       f'<Group><UUID>{u()}</UUID><Name>Hasła</Name>']
for g, wpisy in grupy.items():
    out.append(f'<Group><UUID>{u()}</UUID><Name>{e(g)}</Name>')
    for w in wpisy:
        out.append(f'<Entry><UUID>{u()}</UUID>' + pole('Title', w['tytul']) + pole('UserName', w['login']) +
                   pole('Password', w['haslo'], True) + pole('URL', w['url']) + pole('Notes', w['notatki']) + '</Entry>')
    out.append('</Group>')
out.append('</Group></Root></KeePassFile>')
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out))
