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
