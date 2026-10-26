#!/bin/bash
# skill: himalaya
# danaco-id: danaco-id-0279
# program: himalaya
# plik: scripts/konto-proba.sh
# Konto próbne himalaya: Maildir z dwiema wiadomościami (jedna z załącznikiem PDF) i plik konta
# konto.toml z wysyłką SMTP na wskazany port (np. Mailpit). Użycie: konto-proba.sh [PORT_SMTP]
set -euo pipefail
port="${1:-1025}"
mkdir -p md/INBOX/cur md/INBOX/new md/INBOX/tmp
python3 - <<'PY'
from email.message import EmailMessage
m = EmailMessage()
m["From"] = "Jan Kowalski <jan@example.com>"
m["To"] = "biuro@example.com"
m["Subject"] = "Zamówienie 1024"
m["Date"] = "Sat, 10 Oct 2026 10:00:00 +0200"
m["Message-ID"] = "<1@example.com>"
m.set_content("Proszę o fakturę za zamówienie 1024.")
open("md/INBOX/cur/1.eml", "wb").write(bytes(m))
m = EmailMessage()
m["From"] = "Księgowość <ksiegowosc@example.com>"
m["To"] = "biuro@example.com"
m["Subject"] = "Faktura FV/1/2026"
m["Date"] = "Sat, 10 Oct 2026 11:00:00 +0200"
m["Message-ID"] = "<2@example.com>"
m.set_content("W załączeniu faktura.")
m.add_attachment(b"%PDF-1.4 proba", maintype="application", subtype="pdf", filename="faktura.pdf")
open("md/INBOX/cur/2.eml", "wb").write(bytes(m))
PY
cat > konto.toml <<KONF
[accounts.biuro]
default = true
email = "biuro@example.com"
display-name = "Biuro Danaco"

[accounts.biuro.maildir]
root = "$PWD/md"

[accounts.biuro.smtp]
server = "smtp://127.0.0.1:$port"
KONF
echo "konto-proba: md/INBOX (2 wiadomości), konto.toml (SMTP 127.0.0.1:$port)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `himalaya` · danaco-id-0279 · plik `scripts/konto-proba.sh`
