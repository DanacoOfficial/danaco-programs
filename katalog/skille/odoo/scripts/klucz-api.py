# skill: odoo
# danaco-id: danaco-id-1094
# program: odoo
# plik: scripts/klucz-api.py
# Tworzy klucz API (typ rpc, ważny 1 dzień) dla użytkownika admin i wypisuje go w wierszu KLUCZ=.
# Użycie: odoo shell -c odoo.conf -d BAZA --no-http < klucz-api.py 2>/dev/null | grep '^KLUCZ=' | cut -d= -f2 > api.key  (umask 077 przed zapisem)
# Bez env.cr.commit() klucz przepada. Klucz ma datę ważności; do produkcji ustaw osobnego użytkownika integracji z minimalnymi uprawnieniami.
import datetime

klucz = env["res.users.apikeys"].with_user(env.ref("base.user_admin"))._generate(
    "rpc", "klucz-integracji", datetime.datetime.now() + datetime.timedelta(days=1))
env.cr.commit()
print("KLUCZ=" + klucz)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `odoo` · danaco-id-1094 · plik `scripts/klucz-api.py`
