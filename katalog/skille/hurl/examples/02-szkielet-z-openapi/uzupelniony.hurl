# Szkielet wygenerowany z /danaco-nexus/danaco-programs/katalog/skille/hurl/examples/02-szkielet-z-openapi/openapi.yaml (API klientów Danaco 1.0.0). Uzupełnij reguły biznesowe i przypadki błędów.
# Zmienne: baza, token (+ parametry ścieżki). Uruchom: hurl --test --variables-file env plik.hurl

# Dodane ręcznie: logowanie (token), przechwycenie id, przypadki błędów z TODO.
POST {{baza}}/api/logowanie
{"email": "{{login}}", "haslo": "{{haslo}}"}
HTTP 200
[Captures]
token: jsonpath "$.token" redact

# GET /zdrowie
GET {{baza}}/zdrowie
HTTP 200
[Asserts]
header "Content-Type" startsWith "application/json"
jsonpath "$.status" isString

# GET /api/klienci
GET {{baza}}/api/klienci
Authorization: Bearer {{token}}
[Query]
strona: 1
rozmiar: 2
HTTP 200
[Asserts]
header "Content-Type" startsWith "application/json"
jsonpath "$.dane" isCollection
jsonpath "$.strona" isInteger
jsonpath "$.rozmiar" isInteger
jsonpath "$.razem" isInteger
jsonpath "$.dane" count <= 2

GET {{baza}}/api/klienci
HTTP 401

# POST /api/klienci
POST {{baza}}/api/klienci
Authorization: Bearer {{token}}
{
  "nazwa": "Hurtownia Zażółć sp. z o.o.",
  "email": "biuro@zazolc.pl"
}
HTTP 201
[Captures]
id: jsonpath "$.id"
[Asserts]
header "Content-Type" startsWith "application/json"
jsonpath "$.id" isString
jsonpath "$.nazwa" isString
jsonpath "$.email" isString
jsonpath "$.utworzono" isIsoDate

POST {{baza}}/api/klienci
Authorization: Bearer {{token}}
{"nazwa": "", "email": "zly"}
HTTP 422
[Asserts]
jsonpath "$.errors.nazwa" exists
jsonpath "$.errors.email" exists

# GET /api/klienci/{id}
GET {{baza}}/api/klienci/{{id}}
Authorization: Bearer {{token}}
HTTP 200
[Asserts]
header "Content-Type" startsWith "application/json"
jsonpath "$.id" isString
jsonpath "$.nazwa" isString
jsonpath "$.email" isString
jsonpath "$.utworzono" isIsoDate

# DELETE /api/klienci/{id}
DELETE {{baza}}/api/klienci/{{id}}
Authorization: Bearer {{token}}
HTTP 204

GET {{baza}}/api/klienci/{{id}}
Authorization: Bearer {{token}}
HTTP 404
