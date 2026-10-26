# skill: odoo | danaco-id: danaco-id-1094 | program: odoo | plik: scripts/klucz-api.py
__doc__ = """Tworzy klucz API (typ rpc, ważny 1 dzień) dla użytkownika admin i wypisuje go w wierszu KLUCZ=.
Użycie: (umask 077; odoo shell -c odoo.conf -d BAZA --no-http < klucz-api.py 2>/dev/null | grep '^KLUCZ=' | cut -d= -f2 > api.key)
Bez env.cr.commit() klucz przepada. Na produkcji załóż osobnego użytkownika integracji z minimalnymi uprawnieniami.

Klucz ma nazwę "klucz-integracji" i po dobie Odoo go odrzuca, więc przy dłuższej pracy generuje się nowy.
Daje uprawnienia administratora przez XML-RPC i JSON-RPC, dlatego plik z kluczem powstaje przy umask 077.
"""
import datetime

klucz = env["res.users.apikeys"].with_user(env.ref("base.user_admin"))._generate(
    "rpc", "klucz-integracji", datetime.datetime.now() + datetime.timedelta(days=1))
env.cr.commit()
print("KLUCZ=" + klucz)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
