# skill: hurl
# danaco-id: danaco-id-1023
# program: hurl
# plik: assets/testy/02-klienci-crud.hurl
# Pełny cykl zasobu: utwórz → odczytaj (ETag, 304) → zmień → walidacja 422 → usuń → 404.
POST {{baza}}/api/logowanie
{"email": "{{login}}", "haslo": "{{haslo}}"}
HTTP 200
[Captures]
token: jsonpath "$.token" redact

POST {{baza}}/api/klienci
Authorization: Bearer {{token}}
{
  "nazwa": "  Hurtownia Zażółć sp. z o.o.  ",
  "email": "biuro@zazolc.pl",
  "nip": "5260250274"
}
HTTP 201
[Captures]
id: jsonpath "$.id"
adres: header "Location"
[Asserts]
header "Location" matches /^\/api\/klienci\/[0-9a-f]{8}$/
jsonpath "$.nazwa" == "Hurtownia Zażółć sp. z o.o."
jsonpath "$.utworzono" isIsoDate
jsonpath "$.id" isString

GET {{baza}}{{adres}}
Authorization: Bearer {{token}}
HTTP 200
[Captures]
etag: header "ETag"
[Asserts]
jsonpath "$.id" == "{{id}}"
jsonpath "$.nip" == "5260250274"
header "ETag" exists
header "Cache-Control" == "no-store"

GET {{baza}}{{adres}}
Authorization: Bearer {{token}}
If-None-Match: {{etag}}
HTTP 304

PUT {{baza}}/api/klienci/{{id}}
Authorization: Bearer {{token}}
{"nazwa": "Hurtownia Zażółć S.A.", "email": "biuro@zazolc.pl", "nip": "5260250274"}
HTTP 200
[Asserts]
jsonpath "$.nazwa" == "Hurtownia Zażółć S.A."

PUT {{baza}}/api/klienci/{{id}}
Authorization: Bearer {{token}}
{"nazwa": "", "email": "to-nie-email", "nip": "123"}
HTTP 422
[Asserts]
header "Content-Type" startsWith "application/problem+json"
jsonpath "$.errors.nazwa" == "wymagana"
jsonpath "$.errors.email" == "niepoprawny"
jsonpath "$.errors.nip" == "10 cyfr"
jsonpath "$.errors.*" count == 3

DELETE {{baza}}/api/klienci/{{id}}
Authorization: Bearer {{token}}
HTTP 204
[Asserts]
bytes count == 0

GET {{baza}}/api/klienci/{{id}}
Authorization: Bearer {{token}}
HTTP 404

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hurl` · danaco-id-1023 · plik `assets/testy/02-klienci-crud.hurl`
