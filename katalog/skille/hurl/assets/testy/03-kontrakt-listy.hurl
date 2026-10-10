# skill: hurl
# danaco-id: danaco-id-1023
# program: hurl
# plik: assets/testy/03-kontrakt-listy.hurl
# Kontrakt listy ze stronicowaniem. Testy plików idą RÓWNOLEGLE i dzielą serwer – nie zakładaj,
# ile rekordów jest w bazie; sprawdzaj relacje (<= rozmiar), typy i własne dane.
POST {{baza}}/api/logowanie
{"email": "{{login}}", "haslo": "{{haslo}}"}
HTTP 200
[Captures]
token: jsonpath "$.token" redact

POST {{baza}}/api/klienci
Authorization: Bearer {{token}}
{"nazwa": "Lista A", "email": "a@lista.pl"}
HTTP 201

POST {{baza}}/api/klienci
Authorization: Bearer {{token}}
{"nazwa": "Lista B", "email": "b@lista.pl"}
HTTP 201

POST {{baza}}/api/klienci
Authorization: Bearer {{token}}
{"nazwa": "Lista C", "email": "c@lista.pl"}
HTTP 201

GET {{baza}}/api/klienci
Authorization: Bearer {{token}}
[Query]
strona: 1
rozmiar: 2
HTTP 200
[Asserts]
duration < 500
jsonpath "$.strona" == 1
jsonpath "$.rozmiar" == 2
jsonpath "$.dane" count <= 2
jsonpath "$.razem" >= 3
jsonpath "$.dane[0].id" isString
jsonpath "$.dane[0].utworzono" isIsoDate

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hurl` · danaco-id-1023 · plik `assets/testy/03-kontrakt-listy.hurl`
