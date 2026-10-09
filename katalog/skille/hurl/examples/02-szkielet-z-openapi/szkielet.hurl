# Szkielet wygenerowany z /danaco-nexus/danaco-programs/katalog/skille/hurl/examples/02-szkielet-z-openapi/openapi.yaml (API klientów Danaco 1.0.0). Uzupełnij reguły biznesowe i przypadki błędów.
# Zmienne: baza, token (+ parametry ścieżki). Uruchom: hurl --test --variables-file env plik.hurl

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
# TODO: przypadki 401 (osobne wpisy z danymi, które je wywołują)

# POST /api/klienci
POST {{baza}}/api/klienci
Authorization: Bearer {{token}}
{
  "nazwa": "Hurtownia Zażółć sp. z o.o.",
  "email": "biuro@zazolc.pl"
}
HTTP 201
[Asserts]
header "Content-Type" startsWith "application/json"
jsonpath "$.id" isString
jsonpath "$.nazwa" isString
jsonpath "$.email" isString
jsonpath "$.utworzono" isIsoDate
# TODO: przypadki 422 (osobne wpisy z danymi, które je wywołują)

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
# TODO: przypadki 404 (osobne wpisy z danymi, które je wywołują)

# DELETE /api/klienci/{id}
DELETE {{baza}}/api/klienci/{{id}}
Authorization: Bearer {{token}}
HTTP 204
