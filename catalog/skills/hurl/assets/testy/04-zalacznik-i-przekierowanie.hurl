# skill: hurl
# danaco-id: danaco-id-1023
# program: hurl
# plik: assets/testy/04-zalacznik-i-przekierowanie.hurl
# Przesłanie pliku (multipart) z kontrolą sumy SHA-256 i jawna kontrola przekierowania.
POST {{baza}}/api/logowanie
{"email": "{{login}}", "haslo": "{{haslo}}"}
HTTP 200
[Captures]
token: jsonpath "$.token" redact

POST {{baza}}/api/zalaczniki
Authorization: Bearer {{token}}
[Multipart]
opis: Faktura PDF
plik: file,faktura.txt; text/plain
HTTP 201
[Asserts]
jsonpath "$.plik" == "faktura.txt"
jsonpath "$.bajty" == 35
jsonpath "$.sha256" == "{{sha_faktury}}"

GET {{baza}}/stara-sciezka
HTTP 301
[Asserts]
header "Location" == "/zdrowie"

GET {{baza}}/stara-sciezka
[Options]
location: true
HTTP 200
[Asserts]
jsonpath "$.status" == "ok"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hurl` · danaco-id-1023 · plik `assets/testy/04-zalacznik-i-przekierowanie.hurl`
